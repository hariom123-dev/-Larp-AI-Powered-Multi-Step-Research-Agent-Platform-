"""Base LangGraph agent state and abstract interface definitions.

All concrete LangGraph agents inherit from ``BaseAgentInterface`` and operate
on the shared ``BaseAgentState`` dictionary passed between graph nodes.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, TypedDict
from uuid import UUID


class SOTAResearchState(TypedDict, total=False):
    """Shared StateGraph dictionary passed across all 10 LangGraph nodes."""

    # ── Core Context ──
    job_id: UUID
    user_id: UUID
    query: str
    depth: str
    is_delta_followup: bool

    # ── Context Intent & Planning ──
    domain_classification: Optional[str]
    similar_searches: Optional[List[Dict[str, Any]]]
    plan: Optional[Dict[str, Any]]

    # ── Retrieval & Scraper ──
    raw_sources: Optional[List[Dict[str, Any]]]
    extracted_images: Optional[List[str]]

    # ── Data Analysis ──
    charts: Optional[List[str]]

    # ── Fact Checking & Gap Evaluation ──
    verified_facts: Optional[List[Dict[str, Any]]]
    has_information_gaps: bool

    # ── Drafting & Outlining ──
    outline: Optional[Dict[str, Any]]
    draft_sections: Optional[List[Dict[str, Any]]]

    # ── Auditing & Final Report ──
    citations: Optional[List[Dict[str, Any]]]
    final_report: Optional[Dict[str, Any]]
    blockchain_tx_id: Optional[str]

    # ── Orchestration State ──
    current_step: int
    current_agent: str
    status: str
    error: Optional[str]


class BaseAgentInterface(ABC):
    """Abstract Base Class interface for all LangGraph agents."""

    @property
    @abstractmethod
    def agent_name(self) -> str:
        """Return the unique name of the agent (e.g. 'PlannerAgent')."""
        pass

    @abstractmethod
    async def execute(self, state: SOTAResearchState) -> SOTAResearchState:
        """Execute the agent node logic on the state dictionary.

        Args:
            state: Current LangGraph SOTAResearchState dictionary.

        Returns:
            Updated LangGraph SOTAResearchState dictionary.
        """
        pass
