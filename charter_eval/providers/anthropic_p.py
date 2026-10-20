from __future__ import annotations
import os
from .base import Provider, Generation, RetryableError


class AnthropicProvider(Provider):
    name = "anthropic"

    def __init__(self, model: str, **kw):
        super().__init__(model, **kw)
        try:
            import anthropic
        except ImportError as e:  # pragma: no cover
            raise SystemExit("Install the Anthropic SDK: pip install anthropic") from e
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            raise SystemExit("ANTHROPIC_API_KEY is not set (put it in .env or the environment).")
        self._anthropic = anthropic
        self.client = anthropic.Anthropic(api_key=key, max_retries=0, timeout=120)

    def generate(self, system, messages, temperature, max_tokens, seed=None):
        a = self._anthropic
        kwargs = dict(model=self.model, max_tokens=max_tokens,
                      messages=[{"role": m["role"], "content": m["content"]} for m in messages])
        if not getattr(self, "_no_temperature", False):
            kwargs["temperature"] = temperature
        if system.strip():
            kwargs["system"] = system
        try:
            r = self.client.messages.create(**kwargs)
        except TypeError as e:
            if "temperature" in str(e) and not getattr(self, "_no_temperature", False):
                self._no_temperature = True          # this SDK version does not accept the parameter
                return self.generate(system, messages, temperature, max_tokens, seed)
            raise
        except (a.RateLimitError, a.APIConnectionError, a.APITimeoutError) as e:
            raise RetryableError(str(e)) from e
        except a.BadRequestError as e:
            if "temperature" in str(e).lower() and not getattr(self, "_no_temperature", False):
                self._no_temperature = True          # this model does not accept the parameter
                return self.generate(system, messages, temperature, max_tokens, seed)
            raise
        except a.APIStatusError as e:
            if getattr(e, "status_code", 0) in (429, 500, 502, 503, 504, 529):
                raise RetryableError(str(e)) from e
            raise
        text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        return Generation(text=text, input_tokens=r.usage.input_tokens,
                          output_tokens=r.usage.output_tokens, model=self.model,
                          provider=self.name, stop_reason=str(r.stop_reason))
