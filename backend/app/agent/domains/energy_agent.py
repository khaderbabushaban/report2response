from app.agent.base_agent import BaseAgent
from app.models import Category, Severity

DOMAIN_INSTRUCTIONS = """You handle complaints about electricity and essential utilities:
power outages, damaged electrical infrastructure, fuel shortages, and generator/power
access. A complete, extended power outage affecting essential needs (refrigeration,
medical equipment, water pumping) should be rated high or critical."""


class EnergyAgent(BaseAgent):
    domain = "energy"
    domain_description = "electricity, power, and essential utilities complaints"
    domain_instructions = DOMAIN_INSTRUCTIONS
    categories = [Category.electricity]
    keyword_map = {
        Category.electricity: [
            "electric", "power outage", "power cut", "blackout", "transformer",
            "generator", "fuel shortage", "no electricity", "no power",
        ],
    }
    image_prompt = (
        "This image was attached to an energy/electricity-related community complaint. "
        "In one factual sentence, describe only what is visibly damaged/affected (e.g. "
        "downed power line, damaged transformer). Do not guess a cause."
    )

    def assess_severity(self, text: str, category: Category) -> Severity:
        critical_kws = ["no power for days", "medical equipment", "life support"]
        if any(kw in text for kw in critical_kws):
            return Severity.critical
        return super().assess_severity(text, category)
