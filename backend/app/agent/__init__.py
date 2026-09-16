"""
Complaint analysis agent system.

Architecture: one Orchestrator + specialized domain agents.

  orchestrator.py    - the Orchestrator. Decides WHAT needs to happen: route
                        to a domain (via domain_router.py), delegate the deep
                        analysis to that domain's specialized agent, look up
                        a real organization, apply the human-review safety
                        policy, and assemble a validated result. Contains no
                        LLM calls and no raw SQL of its own.

  domain_router.py   - the Orchestrator's own (cheap, coarse) classification
                        step: which of the supported domains does this
                        complaint belong to? Returns None when uncertain,
                        which sends the complaint straight to human review
                        without invoking any agent.

  domains/           - the specialized agents themselves (FoodAgent,
                        WaterAgent, MedicalAgent, ShelterAgent,
                        InfrastructureAgent), each built on base_agent.py.
                        A domain agent's only job is turning complaint text
                        (+ optional image) into structured fields for the
                        Category values it owns. It never touches the
                        database and never decides organization routing.

  base_agent.py      - shared mechanics (LLM invocation, JSON parsing,
                        deterministic offline fallback, image captioning)
                        that every domain agent reuses. Domain-specific
                        knowledge (keywords, prompt instructions, severity
                        policy) lives in each agent subclass, not here.

  registry_executor.py - the only place organization DB lookups happen. Can
                        only return organizations that actually exist.

  safety.py          - human-review policy, kept separate from both the
                        agents (reasoning) and the registry executor
                        (execution) so "when do we trust the AI" is
                        auditable in one place.

Only `analyze_complaint` is meant to be imported by routers.
"""
from app.agent.orchestrator import analyze_complaint

__all__ = ["analyze_complaint"]
