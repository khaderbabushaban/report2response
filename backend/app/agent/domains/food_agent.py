from app.agent.base_agent import BaseAgent
from app.models import Category

DOMAIN_INSTRUCTIONS = """You handle complaints about food distribution, food shortages,
food quality or spoilage, and food assistance programs. Focus on: what food-related
problem occurred, whether distribution has stopped entirely versus being delayed or
reduced, and whether spoiled/unsafe food poses a health risk (which raises severity)."""


class FoodAgent(BaseAgent):
    domain = "food"
    domain_description = "food distribution, food shortages, food quality, and food assistance complaints"
    domain_instructions = DOMAIN_INSTRUCTIONS
    categories = [Category.food]
    keyword_map = {
        Category.food: [
            "food", "meal", "ration", "grocer", "hungry", "starving", "spoiled",
            "expired food", "food distribution", "food aid", "malnutrition",
        ],
    }
    image_prompt = (
        "This image was attached to a food-related community complaint. In one factual "
        "sentence, describe only what is visibly shown (e.g. spoiled food, empty shelves, "
        "distribution site conditions). Do not guess a cause."
    )
