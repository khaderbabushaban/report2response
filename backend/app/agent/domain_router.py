"""
Domain router.

The first step the Orchestrator takes: figure out which domain a complaint
belongs to, constrained to the domains that actually have a registered agent
(see domains/__init__.py). This is deliberately a *cheap, coarse* pass - the
deep structured analysis (category within the domain, severity, etc.) is the
specialized agent's job, not this module's.

Returns None when the domain can't be confidently determined, which the
Orchestrator treats as "no suitable specialized agent" and routes to human
review rather than guessing.
"""
import json
import re
from typing import NamedTuple, Optional

from app.agent.domains import SUPPORTED_DOMAINS, AGENT_REGISTRY
from app.config import settings

ROUTER_SYSTEM_PROMPT = """You are the routing component of a community complaint system.
Read the complaint and decide which single domain it belongs to.

Return ONLY a JSON object (no markdown, no preamble):
{{
  "domain": one of {domains} or "unknown" if none clearly fits,
  "confidence": float between 0 and 1
}}
"""


class DomainDecision(NamedTuple):
    domain: Optional[str]
    confidence: float


def _llm_route(description: str) -> DomainDecision:
    from anthropic import Anthropic

    client = Anthropic(api_key=settings.llm_api_key)
    system_prompt = ROUTER_SYSTEM_PROMPT.format(domains=json.dumps(SUPPORTED_DOMAINS))
    response = client.messages.create(
        model=settings.llm_model,
        max_tokens=100,
        system=system_prompt,
        messages=[{"role": "user", "content": f"Complaint:\n\"\"\"\n{description}\n\"\"\""}],
    )
    text_blocks = [b.text for b in response.content if b.type == "text"]
    raw = "".join(text_blocks).strip()
    raw = re.sub(r"^```(json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    parsed = json.loads(raw)

    domain = parsed.get("domain")
    if domain not in SUPPORTED_DOMAINS:  # covers "unknown" and any hallucinated domain name
        domain = None
    confidence = float(parsed.get("confidence", 0.0))
    return DomainDecision(domain=domain, confidence=confidence)


def _rule_based_route(description: str) -> DomainDecision:
    """Scores each domain by keyword hits across the agents it owns. Ties or a
    zero-score complaint route to no domain (-> human review) rather than guessing."""
    text = description.lower()
    scores: dict = {}
    for domain, agent in AGENT_REGISTRY.items():
        hits = 0
        for keywords in agent.keyword_map.values():
            hits += sum(1 for kw in keywords if kw in text)
        if hits:
            scores[domain] = hits

    if not scores:
        return DomainDecision(domain=None, confidence=0.0)

    best_domain = max(scores, key=lambda d: scores[d])
    best_score = scores[best_domain]
    contenders = [d for d, s in scores.items() if s == best_score]
    if len(contenders) > 1:
        # Genuinely ambiguous between two domains - don't guess.
        return DomainDecision(domain=None, confidence=0.4)

    confidence = min(0.55 + 0.12 * best_score, 0.85)  # rule-based routing never reaches "high confidence"
    return DomainDecision(domain=best_domain, confidence=round(confidence, 2))


def determine_domain(description: str) -> DomainDecision:
    if settings.llm_api_key:
        try:
            return _llm_route(description)
        except Exception:
            return _rule_based_route(description)
    return _rule_based_route(description)
