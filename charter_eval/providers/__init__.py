from .base import Provider, Generation, RetryableError


def make_provider(kind: str, model: str, **kw) -> Provider:
    kind = kind.lower()
    if kind == "anthropic":
        from .anthropic_p import AnthropicProvider
        return AnthropicProvider(model, **kw)
    if kind == "openai":
        from .openai_p import OpenAIProvider
        return OpenAIProvider(model, **kw)
    if kind == "ollama":
        from .ollama_p import OllamaProvider
        return OllamaProvider(model, **kw)
    if kind == "mock":
        from .mock_p import MockProvider
        return MockProvider(model, **kw)
    raise ValueError(f"Unknown provider: {kind}")


__all__ = ["Provider", "Generation", "RetryableError", "make_provider"]
