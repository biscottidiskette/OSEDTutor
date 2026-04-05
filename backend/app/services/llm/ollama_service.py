import os
import httpx
import json
from typing import AsyncIterator
from app.services.llm.base import LLMService


class OllamaService(LLMService):

    def __init__(self):
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model    = os.getenv("OLLAMA_MODEL", "phi3.5")
        # CPU inference is slow — use a generous timeout
        # Override with OLLAMA_TIMEOUT env var if needed
        self.timeout  = float(os.getenv("OLLAMA_TIMEOUT", "300"))

    async def complete(self, system: str, user: str) -> str:
        payload = {
            "model":  self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"]

    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        payload = {
            "model":  self.model,
            "stream": True,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.strip():
                        chunk = json.loads(line)
                        token = chunk.get("message", {}).get("content", "")
                        if token:
                            yield token

    async def stream_with_history(
        self,
        system:   str,
        messages: list[dict],
    ) -> AsyncIterator[str]:
        payload = {
            "model":    self.model,
            "stream":   True,
            "messages": [{"role": "system", "content": system}] + messages,
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.strip():
                        chunk = json.loads(line)
                        token = chunk.get("message", {}).get("content", "")
                        if token:
                            yield token