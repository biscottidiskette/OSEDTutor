from app.services.llm.base import LLMService
from app.services.llm.groq_service import GroqService


def get_llm_service() -> LLMService:
    # Swap this return to change LLM backend (Ollama, OpenAI, etc.)
    return GroqService()