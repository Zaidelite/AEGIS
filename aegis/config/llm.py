"""Single point of LLM instantiation for AEGIS via LiteLLM / CrewAI."""

import os
from typing import Optional
from crewai import LLM


def get_llm(model_name: Optional[str] = None) -> LLM:
    """
    Get configured LLM instance.
    Defaults to MODEL_NAME env var or 'ollama/qwen2.5:7b'.
    """
    selected_model = model_name or os.getenv("MODEL_NAME", "ollama/qwen2.5:7b")

    if selected_model.startswith("ollama/"):
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        return LLM(
            model=selected_model,
            base_url=base_url,
            temperature=0.2,
        )

    api_key = (
        os.getenv("GEMINI_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
        or os.getenv("OPENAI_API_KEY")
        or os.getenv("ANTHROPIC_API_KEY")
    )

    return LLM(
        model=selected_model,
        api_key=api_key,
        temperature=0.2,
    )

