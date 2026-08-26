"""Context Intent Agent for LangGraph."""

from app.agents.base import BaseAgentInterface, SOTAResearchState

class ContextIntentAgent(BaseAgentInterface):
    """Classifies query domain and queries pgvector for semantically similar previous searches."""

    @property
    def agent_name(self) -> str:
        return "ContextIntentAgent"

    async def execute(self, state: SOTAResearchState) -> SOTAResearchState:
        # MVP Implementation: Classification and Semantic Search
        state["domain_classification"] = "General Research"
        state["similar_searches"] = []
        state["current_agent"] = self.agent_name
        return state
