# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
import threading


class Budget:
    """Tracks estimated spend from reported token usage and stops a run at the cap."""

    def __init__(self, prices: dict, cap_usd: float, already: float = 0.0):
        self.prices = prices
        self.cap = cap_usd
        self.spent = already
        self.unknown = set()
        self._lock = threading.Lock()

    def cost(self, model: str, n_in: int, n_out: int) -> float:
        p = self.prices.get(model)
        if not p:
            self.unknown.add(model)
            return 0.0
        return (n_in * p["in"] + n_out * p["out"]) / 1e6

    def add(self, model, n_in, n_out) -> float:
        c = self.cost(model, n_in, n_out)
        with self._lock:
            self.spent += c
        return c

    @property
    def exhausted(self) -> bool:
        return self.cap > 0 and self.spent >= self.cap


def approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)
