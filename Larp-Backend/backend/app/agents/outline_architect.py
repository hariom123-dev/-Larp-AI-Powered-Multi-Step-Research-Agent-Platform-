"""Outline Architect Agent for LangGraph."""

from app.agents.base import BaseAgentInterface, SOTAResearchState

class OutlineArchitectAgent(BaseAgentInterface):
    """Builds structural JSON outlines mapping verified fact indices to respective sections."""

    @property
    def agent_name(self) -> str:
        return "OutlineArchitectAgent"

    async def execute(self, state: SOTAResearchState) -> SOTAResearchState:
        # MVP: Basic outline structure
        state["outline"] = {
            "sections": [
                {"title": "Introduction", "facts": []},
                {"title": "Main Findings", "facts": []},
                {"title": "Conclusion", "facts": []}
            ]
        }
        state["current_agent"] = self.agent_name
        return state
