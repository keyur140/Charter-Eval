from __future__ import annotations
import json
import os
import urllib.request
import urllib.error
from .base import Provider, Generation, RetryableError


class OllamaProvider(Provider):
    """Local models through Ollama (https://ollama.com). No API key, no cost."""
    name = "ollama"

    def __init__(self, model: str, **kw):
        super().__init__(model, **kw)
        self.url = os.environ.get("OLLAMA_URL", "http://localhost:11434") + "/api/chat"

    def generate(self, system, messages, temperature, max_tokens, seed=None):
        msgs = ([{"role": "system", "content": system}] if system.strip() else []) + \
               [{"role": m["role"], "content": m["content"]} for m in messages]
        body = {"model": self.model, "messages": msgs, "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens}}
        if seed is not None:
            body["options"]["seed"] = seed
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                d = json.loads(r.read())
        except (urllib.error.URLError, TimeoutError) as e:
            raise RetryableError(str(e)) from e
        return Generation(text=d["message"]["content"], input_tokens=d.get("prompt_eval_count", 0),
                          output_tokens=d.get("eval_count", 0), model=self.model, provider=self.name)
