import os
from typing import List, Dict, Optional

SUPPORTED_PROVIDERS = {
    "gemini":     {"env": "GEMINI_API_KEY",     "example": "gemini/gemini-2.5-flash"},
    "openai":     {"env": "OPENAI_API_KEY",     "example": "openai/gpt-4o-mini"},
    "anthropic":  {"env": "ANTHROPIC_API_KEY",  "example": "anthropic/claude-3-5-sonnet-20241022"},
    "openrouter": {"env": "OPENROUTER_API_KEY", "example": "openrouter/google/gemini-2.5-flash"},
    "ollama":     {"env": "OLLAMA_API_BASE",    "example": "ollama/llama3.1"},
}

def complete(messages: List[Dict[str, str]], model: Optional[str] = None, temperature: float = 0.4) -> str:
    """Route completion across Gemini, OpenAI, Anthropic, OpenRouter, or local Ollama via LiteLLM."""
    chosen_model = model or os.getenv("DEFAULT_MODEL", "gemini/gemini-2.5-flash")
    # Check if any key or Ollama base is configured; if not, return clean setup hint
    provider = chosen_model.split("/")[0] if "/" in chosen_model else "openai"
    env_var = SUPPORTED_PROVIDERS.get(provider, {}).get("env")
    if env_var and not os.getenv(env_var) and provider != "ollama":
        return (
            f"[Setup Required] Set `{env_var}` in your `.env` file to run `{chosen_model}`, "
            f"or switch to another configured provider (Gemini / OpenAI / Anthropic / OpenRouter / Ollama)."
        )
    import litellm
    resp = litellm.completion(model=chosen_model, messages=messages, temperature=temperature)
    return resp.choices[0].message.content
