from app.services.llm.base import LLMService
from app.services.llm.groq_service import GroqService
from app.services.llm.ollama_service import OllamaService


def get_llm_service() -> LLMService:
    """Online LLM — used for lesson generation and chat."""
    return GroqService()


def get_grader_service() -> LLMService:
    """Local LLM — used for assignment grading via Ollama."""
    return OllamaService()