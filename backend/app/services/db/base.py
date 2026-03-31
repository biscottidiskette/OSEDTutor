from abc import ABC, abstractmethod
from typing import Any

class DatabaseService(ABC):
    """
    Abstract database interface. Swap implementations without
    touching any controller.
    """

    @abstractmethod
    async def connect(self) -> None:
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        pass

    @abstractmethod
    async def execute(self, query: str, params: tuple = ()) -> Any:
        pass

    @abstractmethod
    async def fetchone(self, query: str, params: tuple = ()) -> dict | None:
        pass

    @abstractmethod
    async def fetchall(self, query: str, params: tuple = ()) -> list[dict]:
        pass