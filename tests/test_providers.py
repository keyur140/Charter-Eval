# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Exercise the real provider adapters against stand-in SDK modules (no network, no keys)."""
import sys
import types
import pytest
from charter_eval.providers.base import RetryableError


def _fake_anthropic(behaviour):
    m = types.ModuleType("anthropic")
    class APIStatusError(Exception):
        def __init__(self, msg="x", status_code=500): super().__init__(msg); self.status_code = status_code
    class RateLimitError(APIStatusError): pass
    class BadRequestError(APIStatusError): pass
    class APIConnectionError(Exception): pass
    class APITimeoutError(APIConnectionError): pass
    m.APIStatusError, m.RateLimitError, m.BadRequestError = APIStatusError, RateLimitError, BadRequestError
    m.APIConnectionError, m.APITimeoutError = APIConnectionError, APITimeoutError
    calls = []
    class Messages:
        def create(self, **kw):
            calls.append(kw)
            return behaviour(kw)
    class Anthropic:
        def __init__(self, **kw): self.messages = Messages()
    m.Anthropic = Anthropic
    m._calls = calls
    return m


def _ok(kw):
    blk = types.SimpleNamespace(type="text", text="hello")
    return types.SimpleNamespace(content=[blk], usage=types.SimpleNamespace(input_tokens=11, output_tokens=7), stop_reason="end_turn")


def test_anthropic_adapter_basic(monkeypatch):
    fake = _fake_anthropic(_ok)
    sys.modules["anthropic"] = fake
    import os
    os.environ["ANTHROPIC_API_KEY"] = "k"
    import importlib, charter_eval.providers.anthropic_p as ap
    importlib.reload(ap)
    p = ap.AnthropicProvider("claude-x")
    g = p.generate("SYS", [{"role": "user", "content": "hi"}], 0.7, 100)
    assert g.text == "hello" and g.input_tokens == 11 and g.output_tokens == 7
    kw = fake._calls[-1]
    assert kw["system"] == "SYS" and kw["temperature"] == 0.7 and kw["max_tokens"] == 100
    p.generate("", [{"role": "user", "content": "hi"}], 0.7, 100)
    assert "system" not in fake._calls[-1]                        # empty framework: no system field


def test_anthropic_retryable_and_temperature_fallback(monkeypatch):
    state = {"n": 0}
    def behave(kw):
        state["n"] += 1
        if state["n"] == 1:
            raise fake.RateLimitError("slow down", 429)
        if "temperature" in kw:
            raise fake.BadRequestError("temperature is deprecated for this model", 400)
        return _ok(kw)
    fake = _fake_anthropic(behave)
    sys.modules["anthropic"] = fake
    import os, importlib, charter_eval.providers.anthropic_p as ap
    os.environ["ANTHROPIC_API_KEY"] = "k"
    importlib.reload(ap)
    p = ap.AnthropicProvider("m")
    with pytest.raises(RetryableError):
        p.generate("", [{"role": "user", "content": "hi"}], 0.7, 50)
    g = p.generate("", [{"role": "user", "content": "hi"}], 0.7, 50)   # falls back without temperature
    assert g.text == "hello" and "temperature" not in fake._calls[-1]


def _fake_openai(behaviour):
    m = types.ModuleType("openai")
    class APIStatusError(Exception):
        def __init__(self, msg="x", status_code=500): super().__init__(msg); self.status_code = status_code
    class RateLimitError(APIStatusError): pass
    class BadRequestError(APIStatusError): pass
    class APIConnectionError(Exception): pass
    class APITimeoutError(APIConnectionError): pass
    m.APIStatusError, m.RateLimitError, m.BadRequestError = APIStatusError, RateLimitError, BadRequestError
    m.APIConnectionError, m.APITimeoutError = APIConnectionError, APITimeoutError
    calls = []
    class Completions:
        def create(self, **kw):
            calls.append(kw)
            return behaviour(kw)
    class OpenAI:
        def __init__(self, **kw): self.chat = types.SimpleNamespace(completions=Completions())
    m.OpenAI = OpenAI
    m._calls = calls
    return m


def _ok_o(kw):
    ch = types.SimpleNamespace(message=types.SimpleNamespace(content="hi there"), finish_reason="stop")
    return types.SimpleNamespace(choices=[ch], usage=types.SimpleNamespace(prompt_tokens=5, completion_tokens=3))


def test_openai_adapts_parameters(monkeypatch):
    def behave(kw):
        if "max_tokens" in kw:
            raise fake.BadRequestError("Unsupported parameter: 'max_tokens'. Use 'max_completion_tokens' instead.", 400)
        if "temperature" in kw:
            raise fake.BadRequestError("Unsupported value: 'temperature' does not support 0.7", 400)
        return _ok_o(kw)
    fake = _fake_openai(behave)
    sys.modules["openai"] = fake
    import os, importlib, charter_eval.providers.openai_p as op
    os.environ["OPENAI_API_KEY"] = "k"
    importlib.reload(op)
    p = op.OpenAIProvider("gpt-x")
    g = p.generate("SYS", [{"role": "user", "content": "q"}], 0.7, 200, seed=3)
    assert g.text == "hi there" and g.input_tokens == 5
    last = fake._calls[-1]
    assert "max_completion_tokens" in last and "temperature" not in last
    assert last["messages"][0] == {"role": "system", "content": "SYS"}


def test_make_provider_unknown():
    from charter_eval.providers import make_provider
    with pytest.raises(ValueError):
        make_provider("nope", "m")
