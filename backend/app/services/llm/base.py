from abc import ABC, abstractmethod
from typing import AsyncIterator


class LLMService(ABC):

    @abstractmethod
    async def complete(self, system: str, user: str) -> str:
        pass

    @abstractmethod
    async def stream(self, system: str, user: str) -> AsyncIterator[str]:
        pass

    @abstractmethod
    async def stream_with_history(
        self,
        system:   str,
        messages: list[dict],
    ) -> AsyncIterator[str]:
        """Stream a response given full message history."""
        pass