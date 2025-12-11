from abc import ABC, abstractmethod
from context import ClaimContext
from llm_client import LLMClient
from typing import Optional
import json


class BaseAgent(ABC):
    """
    Abstract base class for all agents.
    Defines the common interface and workflow.
    """

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        self.agent_name = self.__class__.__name__

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent (from spec)"""
        pass

    @abstractmethod
    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """Build user prompt from context (inject dynamic data)"""
        pass

    @abstractmethod
    def validate_output(self, output: dict) -> bool:
        """Validate that output matches expected schema"""
        pass

    @abstractmethod
    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write agent output to appropriate field in context"""
        pass

    async def run(self, ctx: ClaimContext) -> ClaimContext:
        """
        Execute agent workflow:
        1. Build prompts from context
        2. Call LLM
        3. Validate output
        4. Write to context
        5. Log completion
        """
        ctx.logs.append(f"[{self.agent_name}] Starting...")

        try:
            system_prompt = self.get_system_prompt()
            user_prompt = self.get_user_prompt(ctx)

            output = await self.llm_client.call(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                json_mode=True
            )

            if not self.validate_output(output):
                raise ValueError(f"Output validation failed for {self.agent_name}")

            self.write_to_context(ctx, output)
            ctx.logs.append(f"[{self.agent_name}] Completed successfully")

        except Exception as e:
            error_msg = f"[{self.agent_name}] Failed: {str(e)}"
            ctx.logs.append(error_msg)
            ctx.flags[f"{self.agent_name}_error"] = str(e)
            raise

        return ctx
