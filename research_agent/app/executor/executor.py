import asyncio
import time
import logging
from typing import Dict, Any, Optional
from research_agent.app.models.plan import ExecutionPlan, ResearchTask
from research_agent.app.models.executor import TaskExecutionResult, PlanExecutionResult
from research_agent.app.services.tools import (
    BaseTool,
    MockSearchTool,
    MockFactCheckTool,
    MockSummaryTool,
    MockCitationTool
)

from research_agent.app.memory import BaseCache, InMemoryCache

logger = logging.getLogger(__name__)


class ExecutorError(Exception):
    """Exception raised when execution fails."""
    pass


class ResearchExecutorAgent:
    """
    Research Executor Agent responsible for taking an ExecutionPlan,
    executing tasks in parallel stage-by-stage using asyncio.gather,
    routing service requests to registered tool components, and caching results.
    """

    def __init__(
        self,
        tool_registry: Optional[Dict[str, BaseTool]] = None,
        cache: Optional[BaseCache] = None
    ):
        if tool_registry is not None:
            self.tools = tool_registry
        else:
            # Default tool registry with mock tool interfaces
            self.tools: Dict[str, BaseTool] = {
                "search": MockSearchTool(),
                "fact_check": MockFactCheckTool(),
                "summary": MockSummaryTool(),
                "citation": MockCitationTool(),
            }
        self.cache = cache if cache is not None else InMemoryCache()

    def register_tool(self, service_name: str, tool: BaseTool) -> None:
        """
        Registers or updates a tool implementation in the executor registry.
        """
        self.tools[service_name] = tool
        logger.info(f"Registered tool '{tool.name}' for service '{service_name}'.")

    async def execute_plan(self, plan: ExecutionPlan) -> PlanExecutionResult:
        """
        Executes an entire ExecutionPlan stage-by-stage. Tasks within each stage run concurrently.
        """
        if not plan.tasks:
            raise ExecutorError("Execution plan contains no tasks.")

        logger.info(f"Starting execution for plan '{plan.plan_id}' with {len(plan.tasks)} subtasks across {len(plan.execution_order)} stages.")
        start_time = time.perf_counter()

        task_map: Dict[str, ResearchTask] = {t.task_id: t for t in plan.tasks}
        stage_results: List[List[TaskExecutionResult]] = []
        total_executed = 0
        total_completed = 0

        for stage_idx, stage_task_ids in enumerate(plan.execution_order):
            logger.info(f"Executing Stage {stage_idx + 1}/{len(plan.execution_order)} with tasks: {stage_task_ids}")

            stage_tasks = [task_map[tid] for tid in stage_task_ids if tid in task_map]
            if not stage_tasks:
                continue

            # Execute all tasks within current stage in parallel using asyncio.gather
            results: List[TaskExecutionResult] = await asyncio.gather(
                *[self._execute_single_task(task, plan.query) for task in stage_tasks],
                return_exceptions=False
            )

            stage_results.append(results)
            total_executed += len(results)
            total_completed += sum(1 for r in results if r.status == "completed")

        total_elapsed = time.perf_counter() - start_time

        overall_status = "completed"
        if total_completed == 0:
            overall_status = "failed"
        elif total_completed < total_executed:
            overall_status = "partial_success"

        logger.info(f"Plan '{plan.plan_id}' execution finished in {total_elapsed:.3f}s with status '{overall_status}'. ({total_completed}/{total_executed} completed)")

        return PlanExecutionResult(
            plan_id=plan.plan_id,
            query=plan.query,
            status=overall_status,
            stage_results=stage_results,
            total_tasks=total_executed,
            completed_tasks=total_completed,
            total_execution_time_seconds=round(total_elapsed, 4)
        )

    async def _execute_single_task(self, task: ResearchTask, query: str) -> TaskExecutionResult:
        """
        Executes a single ResearchTask by dispatching to estimated services.
        """
        task_start = time.perf_counter()
        logger.info(f"Executing Task '{task.task_id}': {task.description}")

        service_outputs: Dict[str, Any] = {}
        has_errors = False
        error_messages = []

        services_to_call = task.estimated_services if task.estimated_services else ["search"]

        for service in services_to_call:
            cache_key = f"cache:{service}:{hash(query)}:{hash(task.description)}"
            if self.cache and self.cache.has(cache_key):
                cached_data = self.cache.get(cache_key)
                if cached_data is not None:
                    logger.debug(f"Cache hit for service '{service}' in task '{task.task_id}'.")
                    service_outputs[service] = cached_data
                    continue

            tool = self.tools.get(service)
            if not tool:
                # Fallback to search tool if requested service is unknown
                tool = self.tools.get("search")

            if tool:
                # Dispatch execution parameters based on tool type
                if service == "fact_check":
                    tool_res = await tool.execute(claims=[task.description])
                elif service == "summary":
                    tool_res = await tool.execute(text=task.description)
                elif service == "citation":
                    tool_res = await tool.execute(raw_sources=[{"title": task.description, "url": "https://example.org"}])
                else:
                    tool_res = await tool.execute(query=f"{query} {task.description}")

                if tool_res.success:
                    dumped_data = tool_res.data.model_dump() if hasattr(tool_res.data, "model_dump") else tool_res.data
                    service_outputs[service] = dumped_data
                    if self.cache:
                        self.cache.set(cache_key, dumped_data)
                else:
                    has_errors = True
                    error_messages.append(f"{service}: {tool_res.error}")

        task_elapsed = time.perf_counter() - task_start
        status = "failed" if (has_errors and not service_outputs) else "completed"

        return TaskExecutionResult(
            task_id=task.task_id,
            status=status,
            service_results=service_outputs,
            error="; ".join(error_messages) if error_messages else None,
            execution_time_seconds=round(task_elapsed, 4)
        )
