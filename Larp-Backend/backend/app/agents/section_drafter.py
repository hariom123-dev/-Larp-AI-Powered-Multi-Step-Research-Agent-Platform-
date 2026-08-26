"""Section Drafter Agent for LangGraph."""

from app.agents.base import BaseAgentInterface, SOTAResearchState

class ParallelSectionDrafter(BaseAgentInterface):
    """Uses asyncio.gather to concurrently draft sections via fast LLMs."""

    @property
    def agent_name(self) -> str:
        return "ParallelSectionDrafter"

    async def execute(self, state: SOTAResearchState) -> SOTAResearchState:
        # MVP: Mock drafted sections
        state["draft_sections"] = [
            {"title": "Introduction", "content": "This is a drafted introduction based on the facts."},
            {"title": "Main Findings", "content": "These are the drafted findings."},
            {"title": "Conclusion", "content": "This is the drafted conclusion."}
        ]
        state["current_agent"] = self.agent_name
        return state
