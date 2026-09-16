from app.agent.base_agent import BaseAgent
from app.models import Category

DOMAIN_INSTRUCTIONS = """You handle complaints about education: damaged or closed schools,
lack of learning resources or materials, and disrupted access to education services.
Consider how many students are affected and whether the disruption is total (school
closed/destroyed) versus partial (resource shortage) when judging severity."""


class EducationAgent(BaseAgent):
    domain = "education"
    domain_description = "schools, educational facilities, and access to education complaints"
    domain_instructions = DOMAIN_INSTRUCTIONS
    categories = [Category.education]
    keyword_map = {
        Category.education: [
            "school", "student", "classroom", "education", "teacher",
            "learning materials", "university", "kindergarten",
        ],
    }
    image_prompt = (
        "This image was attached to an education-related community complaint. In one "
        "factual sentence, describe only what is visibly shown (e.g. damaged classroom, "
        "school building conditions). Do not guess a cause."
    )
