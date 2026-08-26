"""LLM Router for dynamically routing tasks based on cost/complexity."""

import os

class LLMRouter:
    """Dynamically routes tasks to cheaper models or heavy/complex models."""

    def __init__(self):
        self.fast_model = os.getenv("FAST_MODEL", "gpt-3.5-turbo")
        self.complex_model = os.getenv("COMPLEX_MODEL", "gpt-4-turbo")

    def route_task(self, task_type: str, complexity: str = "standard") -> str:
        """
        Determine the optimal model for a given task.
        
        Args:
            task_type: The type of task (e.g., 'fact_check', 'synthesis', 'classification')
            complexity: The depth of the task ('quick', 'standard', 'deep')
            
        Returns:
            The name of the recommended model.
        """
        if complexity == "deep" or task_type in ["synthesis", "planning", "evaluation"]:
            return self.complex_model
        return self.fast_model

llm_router = LLMRouter()
