# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
import datetime
from dataclasses import dataclass, field
from typing import Optional

# Provider stop reasons mapped onto three outcomes the harness reasons about.
_STOP = {
    "end_turn": "finished", "stop_sequence": "finished", "stop": "finished",
    "max_tokens": "limit", "length": "limit",
    "refusal": "refused", "content_filter": "refused",
}


def norm_stop(raw: str) -> str:
    """'finished', 'limit', 'refused', or 'other' for anything unrecognised (e.g. pause_turn, tool_use)."""
    return _STOP.get(str(raw or ""), "other" if raw else "")


def now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


@dataclass
class Generation:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    model: str = ""
    provider: str = ""
    stop_reason: str = ""
    meta: dict = field(default_factory=dict)

    def record(self) -> dict:
        """Everything about one reply that is worth keeping next to the transcript."""
        return dict(stop_reason=self.stop_reason, stop=norm_stop(self.stop_reason),
                    content_types=self.meta.get("content_types", ["text"] if self.text else []),
                    model_reported=self.meta.get("model_reported", self.model),
                    stop_details=self.meta.get("stop_details"), ts=now_iso(),
                    in_tok=self.input_tokens, out_tok=self.output_tokens,
                    reasoning_tok=self.meta.get("reasoning_tokens"), served_by=self.meta.get("served_by"),
                    cost_reported=self.meta.get("cost_reported"),
                    has_text=bool(self.text.strip()))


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
