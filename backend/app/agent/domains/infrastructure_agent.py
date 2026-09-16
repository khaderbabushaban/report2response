from app.agent.base_agent import BaseAgent
from app.models import Category

DOMAIN_INSTRUCTIONS = """You handle complaints about public infrastructure: roads, bridges,
damaged public buildings, and telecommunications/internet outages. Consider whether the
disruption blocks essential access (e.g. a blocked road preventing emergency vehicle
access) when judging severity. Electricity and power outages are handled by a separate
Energy agent, not you."""


class InfrastructureAgent(BaseAgent):
    domain = "infrastructure"
    domain_description = "roads, public buildings, and telecommunications infrastructure complaints"
    domain_instructions = DOMAIN_INSTRUCTIONS
    categories = [Category.roads, Category.telecommunications]
    keyword_map = {
        Category.roads: ["road", "debris", "blocked", "pothole", "traffic", "bridge", "building damage"],
        Category.telecommunications: ["internet", "network", "phone line", "connectivity", "telecom"],
    }
    image_prompt = (
        "This image was attached to an infrastructure-related community complaint. In one "
        "factual sentence, describe only what is visibly damaged/affected (e.g. blocked "
        "road, downed power line). Do not guess a cause."
    )
