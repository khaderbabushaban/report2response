"""
Domain agent registry.

This dict is the ONLY thing that maps a domain name to an agent instance.
The LLM never instantiates or selects an agent directly - it only ever
returns a domain name as a JSON string, and the Orchestrator looks that
string up here. An unrecognized domain name simply isn't in this dict,
which the Orchestrator treats as "no suitable specialized agent" and
routes to human review.
"""
from app.agent.domains.education_agent import EducationAgent
from app.agent.domains.energy_agent import EnergyAgent
from app.agent.domains.food_agent import FoodAgent
from app.agent.domains.infrastructure_agent import InfrastructureAgent
from app.agent.domains.medical_agent import MedicalAgent
from app.agent.domains.shelter_agent import ShelterAgent
from app.agent.domains.water_agent import WaterAgent

AGENT_REGISTRY = {
    "food": FoodAgent(),
    "water": WaterAgent(),
    "medical": MedicalAgent(),
    "shelter": ShelterAgent(),
    "energy": EnergyAgent(),
    "infrastructure": InfrastructureAgent(),
    "education": EducationAgent(),
}

SUPPORTED_DOMAINS = list(AGENT_REGISTRY.keys())
