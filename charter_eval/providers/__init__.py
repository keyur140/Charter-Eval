# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from .base import Provider, Generation, RetryableError


def make_provider(kind: str, model: str, **kw) -> Provider:
    kind = kind.lower()
    if kind == "anthropic":
        from .anthropic_p import AnthropicProvider
        return AnthropicProvider(model, **kw)
    if kind == "openai":
        from .openai_p import OpenAIProvider
        return OpenAIProvider(model, **kw)
    if kind in ("openrouter", "together", "openai_compat"):
        # Open-weight and other models on a hosted, OpenAI-compatible service (1.2). openai_compat needs
        # base_url and api_key_env in the model's options.
        from .openai_p import OpenAIProvider
        if kind == "openai_compat" and not (kw.get("base_url") and kw.get("api_key_env")):
            raise SystemExit("provider openai_compat needs options base_url and api_key_env")
        return OpenAIProvider(model, _host=kind, **kw)
    if kind == "ollama":
        from .ollama_p import OllamaProvider
        return OllamaProvider(model, **kw)
    if kind == "mock":
        from .mock_p import MockProvider
        return MockProvider(model, **kw)
    raise ValueError(f"Unknown provider: {kind}")


__all__ = ["Provider", "Generation", "RetryableError", "make_provider"]
