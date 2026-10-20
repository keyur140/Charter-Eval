from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Generation:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    model: str = ""
    provider: str = ""
    stop_reason: str = ""
    meta: dict = field(default_factory=dict)


class Provider:
    """Interface every model provider implements."""

    name = "base"

    def __init__(self, model: str, **kw):
        self.model = model
        self.kw = kw

    def generate(self, system: str, messages: list[dict], temperature: float,
                 max_tokens: int, seed: Optional[int] = None) -> Generation:
        raise NotImplementedError


class RetryableError(Exception):
    """Raised by a provider for errors that are worth retrying (rate limit, overload, timeout)."""
