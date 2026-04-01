import os
from typing import AsyncIterator
from groq import AsyncGroq
from app.services.llm.base import LLMService


class GroqService(LLMService):

    def __init__(self):
        self.client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))
        self.model  = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    async def complete(self, system: str, user: str) -> str:
        response = await self.client.chat.completions.create(
            model    = self.model,
            messages = [
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
            max_tokens = 4096,
        )
        return response.choices[0].message.content

    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        response = await self.client.chat.completions.create(
            model    = self.model,
            messages = [
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
            max_tokens = 4096,
            stream     = True,
        )
        async for chunk in response:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    async def stream_with_history(
        self,
        system:   str,
        messages: list[dict],
    ) -> AsyncIterator[str]:
        response = await self.client.chat.completions.create(
            model    = self.model,
            messages = [{"role": "system", "content": system}] + messages,
            max_tokens = 2048,
            stream     = True,
        )
        async for chunk in response:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta