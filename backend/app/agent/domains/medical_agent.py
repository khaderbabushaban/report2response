from app.agent.base_agent import BaseAgent
from app.models import Category, Severity

DOMAIN_INSTRUCTIONS = """You handle complaints about medical emergencies, lack of medical
supplies or medicine, access to healthcare, injuries, and health-service problems. Health
and safety complaints carry inherent urgency: never rate a genuine medical complaint as
"low" severity, since even a small number of people at medical risk warrants a prompt
response."""


class MedicalAgent(BaseAgent):
    domain = "medical"
    domain_description = "medical emergencies, healthcare access, and medicine/supply shortages"
    domain_instructions = DOMAIN_INSTRUCTIONS
    categories = [Category.health]
    keyword_map = {
        Category.health: [
            "medical", "injur", "sick", "ambulance", "urgent medical", "health",
            "medicine", "clinic", "doctor", "illness", "disease",
        ],
    }
    image_prompt = (
        "This image was attached to a medical/health-related community complaint. In one "
        "factual sentence, describe only what is visibly shown. Do not diagnose or guess "
        "a medical condition - describe only visible facts (e.g. crowded clinic, visible injury)."
    )

    def assess_severity(self, text: str, category: Category) -> Severity:
        critical_kws = ["life-threatening", "dying", "unconscious", "severe bleeding", "urgent medical"]
        if any(kw in text for kw in critical_kws):
            return Severity.critical
        # Domain policy: a genuine medical complaint is never "low" severity.
        severity = super().assess_severity(text, category)
        return Severity.medium if severity == Severity.medium else severity
