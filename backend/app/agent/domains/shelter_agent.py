from app.agent.base_agent import BaseAgent
from app.models import Category

DOMAIN_INSTRUCTIONS = """You handle complaints about shelter and housing: damaged or unsafe
homes, displacement-related accommodation needs, overcrowded shelters, and housing
assistance. Consider how many people are without adequate shelter and whether the
structure poses a safety risk (e.g. structural damage) when judging severity."""


class ShelterAgent(BaseAgent):
    domain = "shelter"
    domain_description = "shelter, housing, and displacement-related accommodation complaints"
    domain_instructions = DOMAIN_INSTRUCTIONS
    categories = [Category.shelter]
    keyword_map = {
        Category.shelter: [
            "shelter", "overcrowd", "housing", "camp", "displaced", "homeless",
            "damaged home", "unsafe building", "collapsed roof",
        ],
    }
    image_prompt = (
        "This image was attached to a shelter/housing-related community complaint. In one "
        "factual sentence, describe only what is visibly shown (e.g. structural damage, "
        "overcrowding, unsafe conditions). Do not guess a cause."
    )
