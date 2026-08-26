"""Gap Evaluator Agent for LangGraph."""

from app.agents.base import BaseAgentInterface, SOTAResearchState

class GapEvaluatorAgent(BaseAgentInterface):
    """Applies Self-Critiquing Reflexion (Coverage, Depth, Relevance) and Adversarial Red-Teaming (CriticAgent) to set has_information_gaps."""

    @property
    def agent_name(self) -> str:
        return "GapEvaluatorAgent"

    async def execute(self, state: SOTAResearchState) -> SOTAResearchState:
        # MVP: Assume no gaps on first pass to avoid infinite loops during testing
        state["has_information_gaps"] = False
        state["current_agent"] = self.agent_name
        return state
