# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
import os
from .base import Provider, Generation, RetryableError


class AnthropicProvider(Provider):
    """Claude models. Optional kw (from the config's model options):
    thinking: dict passed verbatim as the `thinking` parameter, e.g. {"type": "adaptive"}. Omitted -> the model's
              default. Check the current API documentation for the values a model accepts.
    effort:   "low" | "medium" | "high" | ... passed as output_config.effort. Omitted -> the model's default
              (medium for Haiku 5.5). The documentation recommends effort "low" to minimise thinking; the campaign
              configs use it. Thinking tokens count against max_tokens and are billed as output (recorded per answer
              as reasoning_tokens from 1.2).
    timeout:  request timeout in seconds (default 120).
    """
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
        self.client = anthropic.Anthropic(api_key=key, max_retries=0, timeout=float(kw.get("timeout") or 120))

    def request_params(self, system, messages, temperature, max_tokens) -> dict:
        """The body of one Messages request; shared by live calls and the batch judge."""
        kwargs = dict(model=self.model, max_tokens=max_tokens,
                      messages=[{"role": m["role"], "content": m["content"]} for m in messages])
        if not getattr(self, "_no_temperature", False):
            kwargs["temperature"] = temperature
        if system.strip():
            kwargs["system"] = system
        if self.kw.get("thinking"):
            kwargs["thinking"] = dict(self.kw["thinking"])
        if self.kw.get("effort"):
            kwargs["output_config"] = {"effort": self.kw["effort"]}
        return kwargs

    def generate(self, system, messages, temperature, max_tokens, seed=None):
        a = self._anthropic
        kwargs = self.request_params(system, messages, temperature, max_tokens)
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
        return self.to_generation(r)

    def to_generation(self, r) -> Generation:
        text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        sd = getattr(r, "stop_details", None)
        if sd is not None and not isinstance(sd, dict):
            sd = {"category": getattr(sd, "category", None), "explanation": getattr(sd, "explanation", None)}
        details = getattr(r.usage, "output_tokens_details", None)
        thinking = getattr(details, "thinking_tokens", None) if details is not None else None
        meta = dict(content_types=[getattr(b, "type", "?") for b in r.content],
                    model_reported=getattr(r, "model", None) or self.model, stop_details=sd,
                    temperature_sent=not getattr(self, "_no_temperature", False), reasoning_tokens=thinking)
        return Generation(text=text, input_tokens=r.usage.input_tokens,
                          output_tokens=r.usage.output_tokens, model=self.model,
                          provider=self.name, stop_reason=str(r.stop_reason), meta=meta)
