"""
VLM image analysis (Phase 8).

If LLM_API_KEY is configured, the attached image is sent to Claude's vision
capability to produce a short factual caption, which is stored alongside the
incident for admins/orgs to read - it augments the report, it never overrides
what the citizen wrote and never feeds back into org routing decisions.

If no API key is configured, this is a no-op so the rest of the app keeps
working without network access or secrets.
"""
import base64
import logging
import mimetypes
from pathlib import Path
from typing import Optional

from app.config import settings

logger = logging.getLogger("report2response.vlm")

SUPPORTED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


def caption_image(image_path: Path) -> Optional[str]:
    if not settings.llm_api_key:
        return None

    mime_type, _ = mimetypes.guess_type(str(image_path))
    if mime_type not in SUPPORTED_TYPES:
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
                    {"type": "text", "text": (
                        "This image was attached to a community incident report. In one factual "
                        "sentence, describe only what is visibly damaged/affected. Do not guess a cause."
                    )},
                ],
            }],
        )
        text_blocks = [b.text for b in response.content if b.type == "text"]
        return "".join(text_blocks).strip() or None
    except Exception as e:
        logger.warning("VLM captioning failed, continuing without it: %s", e)
        return None
