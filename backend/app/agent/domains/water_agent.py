from app.agent.base_agent import BaseAgent
from app.models import Category, Severity

DOMAIN_INSTRUCTIONS = """You handle complaints about water shortages, contaminated or
unsafe drinking water, water distribution problems, and sanitation issues tied to water
(e.g. sewage contaminating a water source). Contaminated drinking water is a health
hazard and should generally be rated high or critical severity, even if only a few
households are affected."""


class WaterAgent(BaseAgent):
    domain = "water"
    domain_description = "water supply, water quality, and water-related sanitation complaints"
    domain_instructions = DOMAIN_INSTRUCTIONS
    categories = [Category.water, Category.sanitation]
    keyword_map = {
        Category.water: ["water", "pipe", "leak", "no water", "flood", "drinking water"],
        Category.sanitation: ["sewage", "garbage", "waste", "sanitation", "trash", "contaminat"],
    }

    def assess_severity(self, text: str, category: Category) -> Severity:
        contamination_kws = ["contaminat", "unsafe to drink", "sewage in", "polluted water"]
        if any(kw in text for kw in contamination_kws):
            return Severity.critical
        return super().assess_severity(text, category)
