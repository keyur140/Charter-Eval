# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
import json
import os
import urllib.request
import urllib.error
from .base import Provider, Generation, RetryableError


class OllamaProvider(Provider):
    """Local models through Ollama (https://ollama.com). No API key, no cost.

    Local models are slow and usually serve one request at a time, so the runner forces concurrency 1
    for Ollama and the request timeout defaults to 30 minutes (config: request_timeout, in seconds).
    """
    name = "ollama"

    def __init__(self, model: str, **kw):
        super().__init__(model, **kw)
        self.base = os.environ.get("OLLAMA_URL", "http://localhost:11434").rstrip("/")
        self.url = self.base + "/api/chat"
        self.timeout = float(kw.get("timeout") or 1800)
        self._checked = False

    def _check(self):
        """Fail early with a useful message instead of retrying a server that is not there."""
        if self._checked:
            return
        try:
            with urllib.request.urlopen(self.base + "/api/tags", timeout=10) as r:
                tags = json.loads(r.read())
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise SystemExit(f"Cannot reach Ollama at {self.base} ({e}). Start it with `ollama serve`, "
                             "or set OLLAMA_URL in .env.") from e
        names = {m.get("name", "") for m in tags.get("models", [])}
        if self.model not in names and f"{self.model}:latest" not in names:
            raise SystemExit(f"Ollama has no model '{self.model}'. Run `ollama pull {self.model}` "
                             f"(installed: {', '.join(sorted(names)) or 'none'}).")
        self._checked = True

    def generate(self, system, messages, temperature, max_tokens, seed=None):
        self._check()
        msgs = ([{"role": "system", "content": system}] if system.strip() else []) + \
               [{"role": m["role"], "content": m["content"]} for m in messages]
        body = {"model": self.model, "messages": msgs, "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens}}
        if seed is not None:
            body["options"]["seed"] = seed
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                d = json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code >= 500:
                raise RetryableError(f"Ollama HTTP {e.code}") from e
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            raise RetryableError(str(e)) from e
        msg = d.get("message") or {}
        text = msg.get("content") or ""
        types = (["thinking"] if msg.get("thinking") else []) + (["text"] if text else [])
        return Generation(text=text, input_tokens=d.get("prompt_eval_count", 0),
                          output_tokens=d.get("eval_count", 0), model=self.model, provider=self.name,
                          stop_reason=str(d.get("done_reason") or ("stop" if d.get("done") else "")),
                          meta=dict(content_types=types, model_reported=d.get("model") or self.model))
