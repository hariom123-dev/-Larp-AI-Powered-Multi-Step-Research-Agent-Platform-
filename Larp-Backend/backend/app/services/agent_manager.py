"""AgentManager orchestrating 10-Stage Cyclic Autonomous Research Graph.

Integrates x402 Algorand Testnet USDC payments via AlgorandX402PaymentService.
"""

import time
import json
from typing import Optional
from uuid import UUID

from langgraph.graph import StateGraph, END

from app.agents.base import SOTAResearchState
from app.agents.context_intent import ContextIntentAgent
from app.agents.real_agents import RealPlannerAgent, RealSearchAgent, RealFactCheckerAgent
from app.agents.scraper_reranker import ScraperRerankerAgent
from app.agents.data_analyst import DataAnalystAgent
from app.agents.gap_evaluator import GapEvaluatorAgent
from app.agents.outline_architect import OutlineArchitectAgent
from app.agents.section_drafter import ParallelSectionDrafter
from app.agents.master_auditor import MasterAuditorNotaryAgent

from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.repositories.agent_execution_log_repository import AgentExecutionLogRepository
from app.repositories.research_job_repository import ResearchJobRepository
from app.repositories.research_report_repository import ResearchReportRepository
from app.repositories.research_source_repository import ResearchSourceRepository
from app.services.algorand_x402 import AlgorandX402PaymentService

logger = get_logger("agent_manager")


class AgentManager:
    """Orchestrator coordinating 10-Stage Cyclic Autonomous Research Graph."""

    def __init__(
        self,
        job_repo: Optional[ResearchJobRepository] = None,
        report_repo: Optional[ResearchReportRepository] = None,
        source_repo: Optional[ResearchSourceRepository] = None,
        agent_log_repo: Optional[AgentExecutionLogRepository] = None,
    ) -> None:
        self.job_repo = job_repo
        self.report_repo = report_repo
        self.source_repo = source_repo
        self.agent_log_repo = agent_log_repo

        # Initialize the 10 agents
        self.context_intent_agent = ContextIntentAgent()
        self.planner_agent = RealPlannerAgent()
        self.search_agent = RealSearchAgent()
        self.scraper_agent = ScraperRerankerAgent()
        self.data_analyst_agent = DataAnalystAgent()
        self.fact_checker_agent = RealFactCheckerAgent()
        self.gap_evaluator_agent = GapEvaluatorAgent()
        self.outline_agent = OutlineArchitectAgent()
        self.drafter_agent = ParallelSectionDrafter()
        self.auditor_agent = MasterAuditorNotaryAgent()
        
        self.payment_svc = AlgorandX402PaymentService()
        self.graph = self._build_research_graph()

    def _build_research_graph(self):
        workflow = StateGraph(SOTAResearchState)
        
        workflow.add_node("ContextIntentAgent", self._wrap_node(self.context_intent_agent))
        workflow.add_node("PlannerAgent", self._wrap_node(self.planner_agent))
        workflow.add_node("SearchAgent", self._wrap_node(self.search_agent))
        workflow.add_node("ScraperRerankerAgent", self._wrap_node(self.scraper_agent))
        workflow.add_node("DataAnalystAgent", self._wrap_node(self.data_analyst_agent))
        workflow.add_node("FactCheckerAgent", self._wrap_node(self.fact_checker_agent))
        workflow.add_node("GapEvaluatorAgent", self._wrap_node(self.gap_evaluator_agent))
        workflow.add_node("OutlineArchitectAgent", self._wrap_node(self.outline_agent))
        workflow.add_node("ParallelSectionDrafter", self._wrap_node(self.drafter_agent))
        workflow.add_node("MasterAuditorNotaryAgent", self._wrap_node(self.auditor_agent))

        workflow.set_entry_point("ContextIntentAgent")
        workflow.add_edge("ContextIntentAgent", "PlannerAgent")
        workflow.add_edge("PlannerAgent", "SearchAgent")
        workflow.add_edge("SearchAgent", "ScraperRerankerAgent")
        workflow.add_edge("ScraperRerankerAgent", "DataAnalystAgent")
        workflow.add_edge("DataAnalystAgent", "FactCheckerAgent")
        workflow.add_edge("FactCheckerAgent", "GapEvaluatorAgent")

        # Reflection loop
        def gap_condition(state: SOTAResearchState) -> str:
            return "SearchAgent" if state.get("has_information_gaps") else "OutlineArchitectAgent"
            
        workflow.add_conditional_edges(
            "GapEvaluatorAgent",
            gap_condition,
            {
                "SearchAgent": "SearchAgent",
                "OutlineArchitectAgent": "OutlineArchitectAgent"
            }
        )

        workflow.add_edge("OutlineArchitectAgent", "ParallelSectionDrafter")
        workflow.add_edge("ParallelSectionDrafter", "MasterAuditorNotaryAgent")
        workflow.add_edge("MasterAuditorNotaryAgent", END)
        
        return workflow.compile()

    def _wrap_node(self, agent):
        """Wraps node execution with _warm_cache_for_tasks for Speculative Pre-fetching and handles payments."""
        async def node_wrapper(state: SOTAResearchState) -> SOTAResearchState:
            start_time = time.perf_counter()
            agent_name = agent.agent_name
            
            # Speculative Pre-fetching setup (mock)
            self._warm_cache_for_tasks(state)
            
            logger.info(f"Executing node {agent_name}...")
            
            # Broadcast state transition to UI and Redis
            await self._update_job_progress(
                job_id=state.get("job_id"),
                status="running",
                agent_name=agent_name,
                percentage=min(state.get("current_step", 0) * 10, 95),
                start_time=start_time
            )
            
            # Process Payment
            try:
                receipt = await self.payment_svc.pay_for_step(agent_name, 0.001)
                logger.info(f"[x402] {agent_name} payment: {receipt.tx_hash}")
            except Exception as e:
                logger.warning(f"Payment failed for {agent_name}: {e}")

            # Execute actual agent
            new_state = await agent.execute(state)
            new_state["current_step"] = new_state.get("current_step", 0) + 1
            
            elapsed_ms = int((time.perf_counter() - start_time) * 1000)
            await self._log_step(
                job_id=state.get("job_id"),
                agent_name=agent_name,
                step_number=new_state["current_step"],
                status="completed",
                execution_time_ms=elapsed_ms,
                cost_usd=0.001
            )
            return new_state
            
        return node_wrapper

    def _warm_cache_for_tasks(self, state: SOTAResearchState):
        """Mock speculative pre-fetching caching mechanism for node execution."""
        pass

    async def run_pipeline(
        self, job_id: UUID, user_id: UUID, query: str, depth: str = "standard", is_delta_followup: bool = False
    ):
        """Execute multi-agent 10-stage LangGraph pipeline."""
        start_time = time.perf_counter()
        logger.info(f"Starting 10-Stage Cyclic Graph for Job {job_id}")

        initial_state: SOTAResearchState = {
            "job_id": job_id,
            "user_id": user_id,
            "query": query,
            "depth": depth,
            "is_delta_followup": is_delta_followup,
            "current_step": 0,
            "status": "pending"
        }

        try:
            # Execute LangGraph Compiled Graph
            final_state = await self.graph.ainvoke(initial_state)
            
            elapsed_ms = int((time.perf_counter() - start_time) * 1000)
            
            # Persist Final Report
            report = final_state.get("final_report", {})
            if self.report_repo and report:
                try:
                    await self.report_repo.create(
                        {
                            "job_id": job_id,
                            "user_id": user_id,
                            "title": report.get("title", "Research Report"),
                            "summary": report.get("summary", ""),
                            "content_markdown": report.get("content_markdown", ""),
                            "key_findings": report.get("key_findings", []),
                            "word_count": report.get("word_count", 0),
                            "blockchain_tx_id": final_state.get("blockchain_tx_id"),
                            "is_notarized": bool(final_state.get("blockchain_tx_id")),
                        }
                    )
                except Exception as e:
                    logger.error(f"Failed to persist report: {e}")

            # Notify Success
            await self._update_job_progress(
                job_id, "completed", "MasterAuditorNotaryAgent", 100.0, start_time, elapsed_ms=elapsed_ms,
                report_data=report, sources_data=final_state.get("raw_sources", [])
            )
            return report

        except Exception as exc:
            elapsed_ms = int((time.perf_counter() - start_time) * 1000)
            error_message = f"{exc.__class__.__name__}: {str(exc)}"
            
            logger.error(f"AgentManager: Pipeline failed: {error_message}")
            await self._update_job_progress(
                job_id, "failed", "AgentManager", 0.0, start_time,
                error_message=error_message, elapsed_ms=elapsed_ms,
            )
            raise AppException(
                message=f"Research graph execution failed: {str(exc)}",
                error_code="PIPELINE_EXECUTION_FAILED",
            ) from exc

    async def _log_step(
        self,
        job_id: UUID,
        agent_name: str,
        step_number: int,
        status: str,
        execution_time_ms: int,
        cost_usd: float = 0.0,
        error_message: Optional[str] = None,
    ) -> None:
        """Record AgentExecutionLog entries."""
        if self.agent_log_repo:
            try:
                await self.agent_log_repo.create(
                    {
                        "job_id": job_id,
                        "agent_name": agent_name,
                        "step_number": step_number,
                        "status": status,
                        "execution_time_ms": execution_time_ms,
                        "cost_usd": cost_usd,
                        "error_message": error_message,
                    }
                )
            except Exception:
                pass

    async def _update_job_progress(
        self,
        job_id: UUID,
        status: str,
        agent_name: str,
        percentage: float,
        start_time: float,
        error_message: Optional[str] = None,
        elapsed_ms: Optional[int] = None,
        report_data: Optional[dict] = None,
        sources_data: Optional[list] = None,
    ) -> None:
        """Update job progress and broadcast over WebSockets & Redis PubSub."""
        if elapsed_ms is None:
            elapsed_ms = int((time.perf_counter() - start_time) * 1000)

        if self.job_repo:
            try:
                update_fields = {
                    "status": status,
                    "current_agent": agent_name,
                    "progress_percentage": percentage,
                    "execution_time_ms": elapsed_ms,
                }
                if error_message:
                    update_fields["error_message"] = error_message
                await self.job_repo.update(job_id, update_fields)
            except Exception:
                pass

        try:
            from app.core.websocket import manager
            from app.redis import get_redis
            
            event_payload = {
                "event": "job_progress_updated",
                "job_id": str(job_id),
                "status": status,
                "current_agent": agent_name,
                "progress_percentage": percentage,
                "execution_time_ms": elapsed_ms,
                "error_message": error_message,
            }
            if report_data:
                event_payload["report"] = report_data
            if sources_data:
                event_payload["sources"] = sources_data
            await manager.broadcast_to_job(job_id, event_payload)

            redis = await get_redis()
            await redis.publish(f"research:{job_id}", json.dumps(event_payload))
        except Exception:
            pass
