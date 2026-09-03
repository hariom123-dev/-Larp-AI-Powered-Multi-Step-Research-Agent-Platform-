import logging
from typing import Optional, Callable, Dict, Any
from research_agent.app.models.plan import ExecutionPlan
from research_agent.app.models.report import ResearchReport
from research_agent.app.planner import PlannerAgent
from research_agent.app.executor import ResearchExecutorAgent
from research_agent.app.agents import ResultAggregatorAgent
from research_agent.app.report import ReportGeneratorAgent
from research_agent.app.services.llm_base import BaseLLMProvider
from research_agent.app.services.llm_adapters import get_llm_provider                     
from research_agent.app.payment import PaymentAgent

logger = logging.getLogger(__name__)


class LarpAgent:
    """
    Unified high-level SDK interface for Larp AI Agent Core.
    Designed for seamless single-line integration into backend API servers (FastAPI/Django/Celery).
    
    Usage:
        from research_agent import LarpAgent
        
        agent = LarpAgent(wallet_balance=100.0, on_event=my_callback)
        report = await agent.run("Compare solar vs wind energy")
    """

    def __init__(
        self,
        llm_provider: Optional[BaseLLMProvider] = None,
        wallet_balance: float = 100.0,
        on_event: Optional[Callable[[str, Dict[str, Any]], None]] = None
    ):
        self.llm_provider = llm_provider or get_llm_provider()
        self.payment_agent = PaymentAgent(wallet_balance=wallet_balance)
        self.on_event = on_event

        self.planner = PlannerAgent(llm_provider=self.llm_provider)
        self.executor = ResearchExecutorAgent(on_event=self.on_event)
        self.aggregator = ResultAggregatorAgent()
        self.report_generator = ReportGeneratorAgent()

    def _emit(self, event_type: str, payload: Dict[str, Any]) -> None:
        """
        Invokes on_event callback safely if registered.
        """
        if self.on_event:
            try:
                self.on_event(event_type, payload)
            except Exception as e:
                logger.warning(f"Error in on_event callback for event '{event_type}': {e}")

    async def run(
        self,
        query: str,
        format_type: str = "FULL",
        max_depth: int = 1
    ) -> ResearchReport:
        """
        Runs an end-to-end research workflow: Planning -> Parallel Execution -> Aggregation -> Cited Report Generation.

        Args:
            query: The research topic or question.
            format_type: 'FULL' for comprehensive report, 'EXECUTIVE' for briefing.
            max_depth: Depth level for execution (1=standard, 2+=recursive deep-dive).

        Returns:
            ResearchReport containing title, confidence score, and markdown content.
        """
        clean_query = query.strip()
        if not clean_query:
            raise ValueError("Research query cannot be empty.")

        logger.info(f"LarpAgent starting research workflow for query: '{clean_query[:60]}...'")
        self._emit("start", {"query": clean_query, "format_type": format_type})

        # 1. Planning Stage
        self._emit("planning_start", {"query": clean_query})
        plan = await self.planner.create_plan(clean_query)
        self._emit("plan_created", {
            "plan_id": plan.plan_id,
            "tasks_count": len(plan.tasks),
            "stages_count": len(plan.execution_order)
        })

        # 2. Execution Stage
        self._emit("execution_start", {"plan_id": plan.plan_id})
        exec_result = await self.executor.execute_plan(plan, max_depth=max_depth)
        self._emit("execution_complete", {
            "status": exec_result.status,
            "completed_tasks": exec_result.completed_tasks,
            "execution_time_seconds": exec_result.total_execution_time_seconds
        })

        # 3. Aggregation Stage
        self._emit("aggregation_start", {"plan_id": plan.plan_id})
        aggregated = self.aggregator.aggregate_results(exec_result)
        self._emit("aggregation_complete", {
            "total_sources": aggregated.total_sources_count,
            "confidence_score": aggregated.average_confidence_score
        })

        # 4. Report Generation Stage
        self._emit("report_start", {"query": clean_query})
        report = self.report_generator.generate_report(aggregated, format_type=format_type)
        self._emit("report_ready", {
            "report_id": report.report_id,
            "title": report.title,
            "markdown_content": report.markdown_content
        })

        logger.info(f"LarpAgent completed research workflow successfully for report {report.report_id}.")
        return report
