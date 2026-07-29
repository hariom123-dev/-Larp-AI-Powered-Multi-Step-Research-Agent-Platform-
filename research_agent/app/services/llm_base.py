from abc import ABC, abstractmethod
from typing import Type, TypeVar, Any, Optional
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class BaseLLMProvider(ABC):
    """
    Abstract interface for LLM providers (OpenAI, Gemini, Anthropic, Mock).
    Ensures clean architecture and decouples core business logic from specific cloud LLM vendors.
    """

    @abstractmethod
    async def generate_text(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generates text output from the provider for a given prompt.
        """
        pass

    @abstractmethod
    async def generate_structured(
        self, prompt: str, schema: Type[T], system_prompt: Optional[str] = None
    ) -> T:
        """
        Generates structured response matching a given Pydantic schema.
        """
        pass


class MockLLMProvider(BaseLLMProvider):
    """
    Offline/Fallback LLM provider for local testing and initial development phases.
    Operates with zero external network overhead and zero memory footprint.
    """

    def __init__(self, mock_response: Optional[Any] = None):
        self.mock_response = mock_response

    async def generate_text(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        if isinstance(self.mock_response, str):
            return self.mock_response
        return f"Mock response for prompt: {prompt[:50]}..."

    async def generate_structured(
        self, prompt: str, schema: Type[T], system_prompt: Optional[str] = None
    ) -> T:
        if isinstance(self.mock_response, schema):
            return self.mock_response
        elif isinstance(self.mock_response, dict):
            return schema.model_validate(self.mock_response)
        
        # Default minimal valid fallback if no mock_response was set
        raise NotImplementedError("MockLLMProvider requires a pre-set mock_response for structured output testing.")
