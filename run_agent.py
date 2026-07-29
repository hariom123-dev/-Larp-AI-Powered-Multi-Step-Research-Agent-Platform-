import sys
import os
import asyncio
import logging

# Ensure UTF-8 output encoding for Windows terminal compatibility
sys.stdout.reconfigure(encoding='utf-8')

from research_agent.app.planner import PlannerAgent
from research_agent.app.executor import ResearchExecutorAgent
from research_agent.app.agents import ResultAggregatorAgent
from research_agent.app.report import ReportGeneratorAgent

# Suppress verbose debug logs for clean terminal output
logging.basicConfig(level=logging.WARNING)


async def run_research(query: str, format_type: str = "FULL"):
    print("\n============================================================")
    print(" ResearchFlow AI Orchestrator")
    print("============================================================")
    print(f"Research Query: \"{query}\"\n")

    print("[1/4] Generating Execution Plan (Planner Agent)...")
    planner = PlannerAgent()
    plan = await planner.create_plan(query)
    print(f"      Created plan '{plan.plan_id}' with {len(plan.tasks)} subtasks across {len(plan.execution_order)} stages.")

    print("[2/4] Executing Research Tasks (Executor Agent)...")
    executor = ResearchExecutorAgent()
    exec_result = await executor.execute_plan(plan)
    print(f"      Execution completed in {exec_result.total_execution_time_seconds}s.")

    print("[3/4] Aggregating Findings (Result Aggregator)...")
    aggregator = ResultAggregatorAgent()
    aggregated = aggregator.aggregate_results(exec_result)
    print(f"      Aggregated {aggregated.total_sources_count} sources (Confidence: {aggregated.average_confidence_score * 100:.1f}%).")

    print("[4/4] Generating Markdown Report (Report Generator)...")
    generator = ReportGeneratorAgent()
    report = generator.generate_report(aggregated, format_type=format_type)
    print("============================================================\n")
    print(report.markdown_content)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_query = " ".join(sys.argv[1:])
    else:
        user_query = "Compare electric vehicles vs hydrogen fuel cell vehicles"

    asyncio.run(run_research(user_query))
