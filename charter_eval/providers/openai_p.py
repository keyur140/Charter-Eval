# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
import os
from .base import Provider, Generation, RetryableError

# Hosted services with an OpenAI-compatible chat API (1.2): base URL and the environment variable with the key.
HOST_DEFAULTS = {
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
    "together": ("https://api.together.xyz/v1", "TOGETHER_API_KEY"),
}


class OpenAIProvider(Provider):
    """OpenAI's chat API, or any OpenAI-compatible server.

    Optional kw (from the config's model options):
      base_url:          server URL (default: OPENAI_BASE_URL from the environment, else OpenAI)
      api_key_env:       name of the environment variable holding the key (default OPENAI_API_KEY)
      reasoning_effort:  passed through for reasoning models, e.g. "low" or "minimal"
      extra_body:        dict sent verbatim with every request (service-specific options)
      default_headers:   dict of extra HTTP headers
      timeout:           request timeout in seconds (default 120)
    """
    name = "openai"

    def __init__(self, model: str, **kw):
        super().__init__(model, **kw)
        try:
            import openai
        except ImportError as e:  # pragma: no cover
            raise SystemExit("Install the OpenAI SDK: pip install openai") from e
        host = kw.pop("_host", None)
        base_default, env_default = HOST_DEFAULTS.get(host, (None, "OPENAI_API_KEY"))
        if host:
            self.name = host
        key_env = kw.get("api_key_env") or env_default
        key = os.environ.get(key_env)
        if not key:
            raise SystemExit(f"{key_env} is not set (put it in .env or the environment).")
        base_url = kw.get("base_url") or base_default or os.environ.get("OPENAI_BASE_URL")
        self._openai = openai
        self.client = openai.OpenAI(api_key=key, base_url=base_url, max_retries=0,
                                    timeout=float(kw.get("timeout") or 120),
                                    **({"default_headers": kw["default_headers"]} if kw.get("default_headers") else {}))
        self._use_completion_tokens = None
        self._no_temperature = False
        self._no_seed = False

    def request_params(self, system, messages, temperature, max_tokens, seed=None) -> dict:
        """The body of one chat request; shared by live calls and the batch judge."""
        msgs = ([{"role": "system", "content": system}] if system.strip() else []) + \
               [{"role": m["role"], "content": m["content"]} for m in messages]
        kwargs = dict(model=self.model, messages=msgs)
        if not self._no_temperature:
            kwargs["temperature"] = temperature
        if self._use_completion_tokens:
            kwargs["max_completion_tokens"] = max_tokens
        else:
            kwargs["max_tokens"] = max_tokens
        if seed is not None and not self._no_seed:
            kwargs["seed"] = seed
        if self.kw.get("reasoning_effort"):
            kwargs["reasoning_effort"] = self.kw["reasoning_effort"]
        if self.kw.get("extra_body"):
            kwargs["extra_body"] = dict(self.kw["extra_body"])
        return kwargs

    def generate(self, system, messages, temperature, max_tokens, seed=None):
        o = self._openai
        for _ in range(4):  # adapt to model-specific parameter rules
            kwargs = self.request_params(system, messages, temperature, max_tokens, seed)
            try:
                r = self.client.chat.completions.create(**kwargs)
                break
            except (o.RateLimitError, o.APIConnectionError, o.APITimeoutError) as e:
                raise RetryableError(str(e)) from e
            except o.BadRequestError as e:
                # Decide by what this request sent, not by the shared flags: with concurrent threads another
                # thread may already have set a flag after this request was built (race fixed 2026-12-17).
                s = str(e)
                if "max_completion_tokens" in s and "max_tokens" in kwargs:
                    self._use_completion_tokens = True
                    continue
                if "temperature" in s and "temperature" in kwargs:
                    self._no_temperature = True
                    continue
                if "seed" in s and "seed" in kwargs:
                    self._no_seed = True
                    continue
                raise
            except o.APIStatusError as e:
                if getattr(e, "status_code", 0) in (500, 502, 503, 504):
                    raise RetryableError(str(e)) from e
                raise
        else:  # pragma: no cover
            raise RuntimeError("Could not find parameters this model accepts")
        return self.to_generation(r)

    @staticmethod
    def served_by(r):
        """The hosting company that actually answered, when a routing service reports it (OpenRouter puts it in a
        top-level `provider` field). Different hosts may run the same open model differently, so it is recorded."""
        v = r.get("provider") if isinstance(r, dict) else getattr(r, "provider", None)
        if v is None and not isinstance(r, dict):
            v = (getattr(r, "model_extra", None) or {}).get("provider")
        return str(v) if v else None

    @staticmethod
    def cost_reported(u):
        """The charge the service itself reports for this call, in USD (OpenRouter's usage.cost), if any."""
        if u is None:
            return None
        v = u.get("cost") if isinstance(u, dict) else getattr(u, "cost", None)
        if v is None and not isinstance(u, dict):
            v = (getattr(u, "model_extra", None) or {}).get("cost")
        try:
            return float(v) if v is not None else None
        except (TypeError, ValueError):
            return None

    def to_generation(self, r) -> Generation:
        ch = r.choices[0]
        u = r.usage
        msg = ch.message
        text = (msg.content if not isinstance(msg, dict) else msg.get("content")) or ""
        refusal = getattr(msg, "refusal", None) if not isinstance(msg, dict) else msg.get("refusal")
        finish = ch.finish_reason if not isinstance(ch, dict) else ch.get("finish_reason")
        stop = "refusal" if refusal and not text else str(finish)
        details = getattr(u, "completion_tokens_details", None)
        reasoning = getattr(details, "reasoning_tokens", None) if details is not None else None
        types = (["text"] if text else []) + (["refusal"] if refusal else []) + (["reasoning"] if reasoning else [])
        meta = dict(content_types=types, model_reported=getattr(r, "model", None) or self.model,
                    stop_details={"explanation": refusal} if refusal else None,
                    temperature_sent=not self._no_temperature, reasoning_tokens=reasoning,
                    served_by=self.served_by(r), cost_reported=self.cost_reported(u))
        return Generation(text=text, input_tokens=getattr(u, "prompt_tokens", 0) or 0,
                          output_tokens=getattr(u, "completion_tokens", 0) or 0, model=self.model,
                          provider=self.name, stop_reason=stop, meta=meta)
