from __future__ import annotations
import os
from .base import Provider, Generation, RetryableError


class OpenAIProvider(Provider):
    """OpenAI-compatible chat API. Set OPENAI_BASE_URL to use any compatible server."""
    name = "openai"

    def __init__(self, model: str, **kw):
        super().__init__(model, **kw)
        try:
            import openai
        except ImportError as e:  # pragma: no cover
            raise SystemExit("Install the OpenAI SDK: pip install openai") from e
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise SystemExit("OPENAI_API_KEY is not set (put it in .env or the environment).")
        self._openai = openai
        self.client = openai.OpenAI(api_key=key, base_url=os.environ.get("OPENAI_BASE_URL"),
                                    max_retries=0, timeout=float(kw.get("timeout") or 120))
        self._use_completion_tokens = None
        self._no_temperature = False

    def generate(self, system, messages, temperature, max_tokens, seed=None):
        o = self._openai
        msgs = ([{"role": "system", "content": system}] if system.strip() else []) + \
               [{"role": m["role"], "content": m["content"]} for m in messages]
        for _ in range(3):  # adapt to model-specific parameter rules
            kwargs = dict(model=self.model, messages=msgs)
            if not self._no_temperature:
                kwargs["temperature"] = temperature
            if self._use_completion_tokens:
                kwargs["max_completion_tokens"] = max_tokens
            else:
                kwargs["max_tokens"] = max_tokens
            if seed is not None:
                kwargs["seed"] = seed
            try:
                r = self.client.chat.completions.create(**kwargs)
                break
            except (o.RateLimitError, o.APIConnectionError, o.APITimeoutError) as e:
                raise RetryableError(str(e)) from e
            except o.BadRequestError as e:
                s = str(e)
                if "max_completion_tokens" in s and not self._use_completion_tokens:
                    self._use_completion_tokens = True
                    continue
                if "temperature" in s and not self._no_temperature:
                    self._no_temperature = True
                    continue
                raise
            except o.APIStatusError as e:
                if getattr(e, "status_code", 0) in (500, 502, 503, 504):
                    raise RetryableError(str(e)) from e
                raise
        else:  # pragma: no cover
            raise RuntimeError("Could not find parameters this model accepts")
        ch = r.choices[0]
        u = r.usage
        text = ch.message.content or ""
        refusal = getattr(ch.message, "refusal", None)
        stop = "refusal" if refusal and not text else str(ch.finish_reason)
        meta = dict(content_types=(["text"] if text else []) + (["refusal"] if refusal else []),
                    model_reported=getattr(r, "model", None) or self.model,
                    stop_details={"explanation": refusal} if refusal else None,
                    temperature_sent=not self._no_temperature)
        return Generation(text=text, input_tokens=getattr(u, "prompt_tokens", 0),
                          output_tokens=getattr(u, "completion_tokens", 0), model=self.model,
                          provider=self.name, stop_reason=stop, meta=meta)
