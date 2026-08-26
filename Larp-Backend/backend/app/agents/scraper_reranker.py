"""Scraper and Reranker Agent for LangGraph."""

from app.agents.base import BaseAgentInterface, SOTAResearchState

class ScraperRerankerAgent(BaseAgentInterface):
    """Extracts markdown via Jina Reader, scores sources using Domain Authority Ranking, triggers Multi-Modal Vision Extraction."""

    @property
    def agent_name(self) -> str:
        return "ScraperRerankerAgent"

    async def execute(self, state: SOTAResearchState) -> SOTAResearchState:
        # MVP: Forward the raw_sources and extract simulated images
        raw_sources = state.get("raw_sources", [])
        state["extracted_images"] = ["simulated_vision_chart_1.png"] if raw_sources else []
        state["current_agent"] = self.agent_name
        return state
