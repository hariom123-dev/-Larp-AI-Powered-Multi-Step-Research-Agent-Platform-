import logging
from typing import List, Dict, Set
from research_agent.app.models.executor import PlanExecutionResult, TaskExecutionResult
from research_agent.app.models.aggregator import AggregatedResearchData
from research_agent.app.models.tools import (
    SearchResultItem,
    FactCheckItem,
    CitationItem
)

logger = logging.getLogger(__name__)


class AggregatorError(Exception):
    """Exception raised when aggregation fails."""
    pass


class ResultAggregatorAgent:
    """
    Result Aggregator Agent responsible for merging, deduplicating,
    and normalizing structured findings from multi-stage task executions.
    """

    def aggregate_results(self, exec_result: PlanExecutionResult) -> AggregatedResearchData:
        """
        Merges task results from PlanExecutionResult into a unified AggregatedResearchData payload.
        """
        if not exec_result.stage_results:
            raise AggregatorError("Cannot aggregate empty execution results.")

        logger.info(f"Aggregating results for plan '{exec_result.plan_id}' ('{exec_result.query}')")

        seen_urls: Set[str] = set()
        seen_claims: Set[str] = set()
        seen_takeaways: Set[str] = set()
        seen_citations: Set[str] = set()

        search_results: List[SearchResultItem] = []
        verified_claims: List[FactCheckItem] = []
        takeaways: List[str] = []
        citations: List[CitationItem] = []

        # Traversal over stages and tasks
        for stage in exec_result.stage_results:
            for task_res in stage:
                if task_res.status != "completed" and not task_res.service_results:
                    continue

                for service_name, payload in task_res.service_results.items():
                    if not isinstance(payload, dict):
                        continue

                    # 1. Process Search Results
                    if service_name == "search" and "results" in payload:
                        for item in payload.get("results", []):
                            url = item.get("url", "")
                            if url and url not in seen_urls:
                                seen_urls.add(url)
                                search_results.append(SearchResultItem(**item))

                    # 2. Process Fact Check Claims
                    elif service_name == "fact_check" and "claims" in payload:
                        for claim_obj in payload.get("claims", []):
                            c_text = claim_obj.get("claim", "")
                            if c_text and c_text not in seen_claims:
                                seen_claims.add(c_text)
                                verified_claims.append(FactCheckItem(**claim_obj))

                    # 3. Process Summaries & Takeaways
                    elif service_name == "summary":
                        summary_txt = payload.get("summary", "")
                        if summary_txt and summary_txt not in seen_takeaways:
                            seen_takeaways.add(summary_txt)
                            takeaways.append(summary_txt)

                        for kw in payload.get("key_takeaways", []):
                            if kw and kw not in seen_takeaways:
                                seen_takeaways.add(kw)
                                takeaways.append(kw)

                    # 4. Process Citations
                    elif service_name == "citation" and "citations" in payload:
                        for cite_obj in payload.get("citations", []):
                            c_url = cite_obj.get("url", "") or cite_obj.get("title", "")
                            if c_url and c_url not in seen_citations:
                                seen_citations.add(c_url)
                                citations.append(CitationItem(**cite_obj))

        # Calculate average confidence across verified claims
        if verified_claims:
            avg_confidence = sum(c.confidence_score for c in verified_claims) / len(verified_claims)
        else:
            avg_confidence = 1.0

        aggregated = AggregatedResearchData(
            plan_id=exec_result.plan_id,
            query=exec_result.query,
            synthesized_takeaways=takeaways,
            all_search_results=search_results,
            all_verified_claims=verified_claims,
            all_citations=citations,
            total_sources_count=len(search_results) + len(citations),
            average_confidence_score=round(avg_confidence, 3)
        )

        logger.info(f"Aggregation complete: {len(search_results)} search items, {len(verified_claims)} claims, {len(citations)} citations.")
        return aggregated
