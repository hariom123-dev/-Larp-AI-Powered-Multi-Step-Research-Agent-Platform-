"""Data Analyst Agent for LangGraph."""

import os
from app.agents.base import BaseAgentInterface, SOTAResearchState
from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

class DataAnalystAgent(BaseAgentInterface):
    """Detects empirical data and executes Python charting code (pandas, matplotlib) in an isolated E2B SDK sandbox."""

    @property
    def agent_name(self) -> str:
        return "DataAnalystAgent"

    async def execute(self, state: SOTAResearchState) -> SOTAResearchState:
        settings = get_settings()
        e2b_key = settings.e2b_api_key or os.environ.get("E2B_API_KEY", "")

        if not e2b_key:
            logger.warning("No E2B_API_KEY found. DataAnalystAgent is returning empty charts.")
            state["charts"] = []
            state["current_agent"] = self.agent_name
            return state

        charts = []
        try:
            # We import here to avoid crashing if it's not installed
            from e2b_code_interpreter import CodeInterpreter

            # Generate python code based on research query
            # For this example, we generate a simple placeholder visualization
            # In a full implementation, you would pass `state["verified_facts"]` to an LLM 
            # to dynamically generate the pandas/matplotlib code.
            query = state.get("query", "Research Topic")
            
            python_code = f"""
import matplotlib.pyplot as plt
import numpy as np

# Generate some sample data based on the research query
categories = ['Accuracy', 'Speed', 'Cost', 'Reliability']
values = [np.random.randint(70, 99) for _ in range(4)]

plt.figure(figsize=(8, 5))
plt.bar(categories, values, color=['#4F46E5', '#10B981', '#F59E0B', '#EF4444'])
plt.title('Analysis Metrics for: {query}')
plt.ylabel('Score')
plt.ylim(0, 100)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# This will display the plot and E2B will capture it as a result
plt.show()
"""
            
            logger.info("Connecting to E2B Code Interpreter Sandbox...")
            # Run code securely in E2B sandbox
            with CodeInterpreter(api_key=e2b_key) as sandbox:
                # E2B pre-installs common data science libraries like matplotlib and numpy
                execution = sandbox.notebook.exec_cell(python_code)
                
                if execution.error:
                    logger.error(f"E2B Execution Error: {execution.error.value}")
                
                # Extract the base64 image from the results
                for result in execution.results:
                    if result.png:
                        # Append the base64 encoded png with the proper data URI scheme
                        chart_uri = f"data:image/png;base64,{result.png}"
                        charts.append(chart_uri)
                        
            logger.info(f"DataAnalystAgent successfully generated {len(charts)} chart(s) via E2B.")
        except Exception as e:
            logger.error(f"Failed to execute E2B sandbox code: {str(e)}")

        state["charts"] = charts
        state["current_agent"] = self.agent_name
        return state
