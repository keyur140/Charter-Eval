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
