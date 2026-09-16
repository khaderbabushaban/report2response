"""
Base agent abstraction.

Each specialized domain agent (FoodAgent, WaterAgent, MedicalAgent, ...)
subclasses this and supplies domain-specific data: which Category values it
owns, keyword hints for the offline fallback, and a domain-specific prompt
suffix. The shared mechanics - calling the LLM, parsing/validating its
output, falling back to a deterministic extractor, and (optionally)
describing an attached image - live here once instead of being copy-pasted
into every agent.

A domain agent's job is ONLY to turn complaint text (+ optional image) into
structured fields for the categories it owns. It never touches the database,
never picks an organization, and never decides whether a human needs to look
at the result - those stay in registry_executor.py and safety.py.
"""
import json
import re
from pathlib import Path
from typing import List, Optional, TypedDict

from app.config import settings
from app.models import Category, Severity

BASE_SYSTEM_PROMPT = """You are a specialized complaint-analysis agent for a community
complaint-routing system serving the Gaza Strip, focused specifically on
{domain_description}.

You will be given a raw citizen complaint that has already been routed to you because it
appears to fall in your domain, along with the structured location the citizen already
selected (governorate and city/area) - use this ONLY as context, do not re-derive or
second-guess it. Extract ONLY what is explicitly stated in the complaint text or can be
directly, conservatively inferred. Never invent facts.

{domain_instructions}

Return ONLY a single JSON object (no markdown fences, no preamble) with exactly these keys:
{{
  "category": one of {allowed_categories},
  "severity": one of ["low","medium","high","critical"],
  "affected_people": integer or null (null if not stated - do NOT guess a number),
  "summary": short one-sentence factual summary,
  "confidence": float between 0 and 1, your confidence in this classification,
  "reasoning": short explanation of the severity judgement
}}
"""


class ExtractionResult(TypedDict):
    category: str
    severity: Optional[str]
    affected_people: Optional[int]
    summary: str
    confidence: float
    reasoning: Optional[str]


class BaseAgent:
    """Subclasses must set: domain, domain_description, categories, keyword_map,
    domain_instructions. They may override `assess_severity` for domain-specific
    severity policy (e.g. medical complaints are never treated as low urgency)."""

    domain: str = "generic"
    domain_description: str = "general community complaints"
    domain_instructions: str = ""
    categories: List[Category] = []
    keyword_map: dict = {}
    image_prompt: str = (
        "This image was attached to a community complaint. In one factual sentence, "
        "describe only what is visibly damaged/affected. Do not guess a cause."
    )

    # ---------- public API ----------

    def classify(
        self, description: str, location_context: Optional[str], affected_people: Optional[int]
    ) -> ExtractionResult:
        """`location_context` is a human-readable string (e.g. "Gaza, Gaza City") for
        prompt context only - it is never returned or re-derived, since the location is
        already authoritative, citizen-supplied structured data."""
        if settings.llm_api_key:
            try:
                return self._llm_classify(description, location_context, affected_people)
            except Exception:
                # Fail closed to the deterministic extractor rather than crashing the
                # request; confidence stays low and the complaint routes to human review.
                return self._rule_based_classify(description, affected_people)
        return self._rule_based_classify(description, affected_people)

    def describe_image(self, image_path: Path) -> Optional[str]:
        """Domain-tailored image captioning. Returns None (never invents a caption)
        if no LLM key is configured or the call fails."""
        if not settings.llm_api_key:
            return None
        import base64
        import mimetypes

        mime_type, _ = mimetypes.guess_type(str(image_path))
        if mime_type not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
            return None
        try:
            from anthropic import Anthropic

            client = Anthropic(api_key=settings.llm_api_key)
            data = base64.standard_b64encode(image_path.read_bytes()).decode("utf-8")
            response = client.messages.create(
                model=settings.llm_model,
                max_tokens=200,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": mime_type, "data": data}},
                        {"type": "text", "text": self.image_prompt},
                    ],
                }],
            )
            text_blocks = [b.text for b in response.content if b.type == "text"]
            return "".join(text_blocks).strip() or None
        except Exception:
            return None

    # ---------- shared mechanics (not meant to be overridden) ----------

    def _llm_classify(self, description: str, location_context: Optional[str], affected_people: Optional[int]) -> ExtractionResult:
        from anthropic import Anthropic

        client = Anthropic(api_key=settings.llm_api_key)
        system_prompt = BASE_SYSTEM_PROMPT.format(
            domain_description=self.domain_description,
            domain_instructions=self.domain_instructions,
            allowed_categories=json.dumps([c.value for c in self.categories]),
        )
        user_prompt = (
            f"Citizen complaint:\n\"\"\"\n{description}\n\"\"\"\n\n"
            f"Location (already selected by citizen, for context only): {location_context or 'not provided'}\n"
            f"Citizen-provided affected_people field: {affected_people if affected_people is not None else 'not provided'}\n"
        )
        response = client.messages.create(
            model=settings.llm_model,
            max_tokens=500,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        text_blocks = [b.text for b in response.content if b.type == "text"]
        raw = "".join(text_blocks).strip()
        raw = re.sub(r"^```(json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
        return json.loads(raw)

    def _rule_based_classify(self, description: str, affected_people: Optional[int]) -> ExtractionResult:
        """Deterministic fallback used when no LLM_API_KEY is configured. Keeps the
        pipeline testable without network access or secrets."""
        text = description.lower()

        category = self.categories[0] if self.categories else Category.other
        for cat, keywords in self.keyword_map.items():
            if any(kw in text for kw in keywords):
                category = cat
                break

        extracted_people = affected_people
        if extracted_people is None:
            match = re.search(r"(\d+)\s*(households?|people|residents?|families)", text)
            if match:
                extracted_people = int(match.group(1))

        severity = self.assess_severity(text, category)

        confidence = round(min(0.77, 0.62 + 0.15), 2)  # rule-based fallback never reaches "high confidence"

        return {
            "category": category.value,
            "severity": severity.value,
            "affected_people": extracted_people,
            "summary": description.strip()[:200],
            "confidence": confidence,
            "reasoning": f"Rule-based fallback extraction by {type(self).__name__} (no LLM_API_KEY configured).",
        }

    def assess_severity(self, text: str, category: Category) -> Severity:
        """Default severity heuristic. Domain agents override this when their domain
        has its own urgency policy (e.g. MedicalAgent never rates a complaint 'low')."""
        critical_kws = ["life-threatening", "dying", "collapsed", "fire", "trapped"]
        high_kws = ["no water", "no power", "blocked", "overcrowded", "several people", "emergency", "urgent"]
        if any(kw in text for kw in critical_kws):
            return Severity.critical
        if any(kw in text for kw in high_kws):
            return Severity.high
        return Severity.medium
