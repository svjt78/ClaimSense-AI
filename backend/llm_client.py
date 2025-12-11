from openai import AsyncOpenAI, OpenAIError
import json
import asyncio
from typing import Optional
from config import settings


class LLMClient:
    """
    Wrapper for OpenAI API with retry logic and JSON enforcement.
    Uses AsyncOpenAI for non-blocking async calls.
    """

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-3.5-turbo"
        self.temperature = 0.1
        self.max_retries = 2

    async def call(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = True
    ) -> dict:
        """
        Call GPT-3.5 with system and user prompts.

        Args:
            system_prompt: System message defining agent role
            user_prompt: User message with task and data
            json_mode: Force JSON output (default True)

        Returns:
            Parsed JSON dict from model response

        Raises:
            LLMError: If model fails after retries
        """
        for attempt in range(self.max_retries):
            try:
                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]

                kwargs = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": self.temperature,
                }

                # Force JSON output format
                if json_mode:
                    kwargs["response_format"] = {"type": "json_object"}

                response = await self.client.chat.completions.create(**kwargs)
                content = response.choices[0].message.content

                # Parse and validate JSON
                result = json.loads(content)
                return result

            except json.JSONDecodeError as e:
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(1)  # Brief delay before retry
                    continue
                raise LLMError(f"Invalid JSON after {self.max_retries} attempts: {e}")

            except OpenAIError as e:
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(2)  # Longer delay for API errors
                    continue
                raise LLMError(f"OpenAI API error: {e}")

        raise LLMError("Unexpected failure in LLM call")


class LLMError(Exception):
    """Custom exception for LLM-related errors"""
    pass
