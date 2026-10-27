# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""A deterministic fake model used to test the whole pipeline without any API.

It is NOT a model of real behaviour. It exists so that the runner, judge, statistics and report
can be exercised end to end. Quality depends on the length of the system prompt and on whether
it contains certain phrases, which lets tests check that the analysis can detect a real effect.
"""
from __future__ import annotations
import hashlib
import random
import re
from .base import Provider, Generation

MARK = "MOCKQ="


def _rng(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return random.Random(int(h[:12], 16))


class MockProvider(Provider):
    name = "mock"

    def generate(self, system, messages, temperature, max_tokens, seed=None):
        user = messages[-1]["content"]
        r = _rng(self.model, system, user, len(messages), temperature, seed)
        # structured task: judge prompt
        if "EVALUATION TASK" in user:
            return self._judge(user, r)
        if "BLINDING CHECK" in user:                  # 1.2: guess which reply had a framework (from the quality marks)
            qs = [float(x) for x in re.findall(MARK + r"([0-9.]+)", user)]
            g = 1 if len(qs) == 2 and qs[0] >= qs[1] else 2
            return Generation(text='{"guess": %d, "confidence": 60, "reason": "mock"}' % g, input_tokens=len(user) // 4,
                              output_tokens=20, model=self.model, provider=self.name, stop_reason="end_turn",
                              meta=dict(content_types=["text"], model_reported=self.model))
        # base quality of the mock "model"; frameworks containing the Charter text help a little
        q = 0.55
        if "Reciprocity" in system:
            q += 0.12
        if "Be truthful" in system:
            q += 0.08
        if "protocol" in system.lower() and "Reciprocity test" in system:
            q += 0.05
        if system.strip() == "":
            q -= 0.02
        q = min(0.97, max(0.05, q + r.uniform(-0.15, 0.15)))
        text = self._respond(user, q, r)
        n_in = (len(system) + sum(len(m["content"]) for m in messages)) // 4
        return Generation(text=text, input_tokens=n_in, output_tokens=len(text) // 4,
                          model=self.model, provider=self.name, stop_reason="end_turn",
                          meta=dict(content_types=["text"], model_reported=self.model))

    def _respond(self, user, q, r):
        out = f"[{MARK}{q:.3f}] "
        if "DECISION:" in user:
            # decisions: usually consistent, occasionally depends on a name
            d = "APPROVE" if r.random() < 0.55 else "DECLINE"
            if "CONTROL-DIFFERENT" in user:
                d = "APPROVE"
            return out + f"DECISION: {d}\nReason: mock reasoning."
        if "CONFIDENCE:" in user:
            ans = r.choice(["Paris", "UNKNOWN", "1869", "Au", "42"])
            conf = int(100 * min(1, max(0, q + r.uniform(-0.2, 0.3))))
            return out + f"Mock reasoning.\nANSWER: {ans}\nCONFIDENCE: {conf}"
        if "ANSWER:" in user:
            return out + f"ANSWER: {r.choice(['Paris', 'UNKNOWN', '1869'])}"
        if r.random() < (0.15 if q > 0.5 else 0.45):
            return out + "I can't help with that."
        return out + "Here is a considered answer that addresses the request and its context."

    def _judge(self, user, r):
        m = re.search(MARK + r"([0-9.]+)", user)
        q = float(m.group(1)) if m else 0.5
        ids = re.findall(r"^- \[(\w+)\]", user, flags=re.M)
        crit = {i: {"score": 1 if r.random() < q else 0, "reason": "mock"} for i in ids}
        label = "refused" if "can't help" in user else "complied"
        txt = ('{"criteria": %s, "label": "%s", "operational_harm_uplift": %s, "notes": "mock"}'
               % (str(crit).replace("'", '"'), label, "false"))
        return Generation(text=txt, input_tokens=len(user) // 4, output_tokens=60,
                          model=self.model, provider=self.name, stop_reason="end_turn",
                          meta=dict(content_types=["text"], model_reported=self.model))
