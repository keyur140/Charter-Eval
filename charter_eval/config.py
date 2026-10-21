from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Subject:
    id: str
    provider: str
    model: str
    options: dict = field(default_factory=dict)       # provider options, e.g. {thinking: {...}, effort: low}


@dataclass
class JudgeSpec:
    provider: str
    model: str
    options: dict = field(default_factory=dict)
    sample: int = 0                                   # second judge only: how many judged items to re-judge


@dataclass
class Config:
    run_name: str = "pilot"
    seed: int = 20261020
    subjects: list = field(default_factory=list)
    judges: dict = field(default_factory=dict)       # subject provider -> JudgeSpec
    default_judge: JudgeSpec | None = None
    arms: list = field(default_factory=list)
    suites: list = field(default_factory=lambda: ["all"])
    split: str = "all"                                # dev | heldout | all
    reps: int = 3
    temperature: float = 0.7
    max_tokens: int = 700
    judge_max_tokens: int = 700
    concurrency: int = 6
    budget_usd: float = 60.0
    prices: dict = field(default_factory=dict)        # model -> {in: usd/Mtok, out: usd/Mtok}
    results_dir: str = "results"
    bootstrap: int = 10000
    allow_same_provider_judge: bool = False           # True only when no second provider is available
    second_judge: JudgeSpec | None = None             # optional cross-check of the main judge on a sample
    judge_batch: bool = False                         # Anthropic judges: use the Message Batches API (50% price)
    request_timeout: float | None = None              # seconds; default 120 for APIs, 1800 for Ollama
    path: str = ""

    @property
    def run_dir(self) -> Path:
        d = Path(self.results_dir)
        if not d.is_absolute():
            d = ROOT / d
        return d / self.run_name

    def provider_kw(self, spec) -> dict:
        """Keyword arguments for make_provider for a Subject or JudgeSpec."""
        kw = dict(spec.options or {})
        if self.request_timeout:
            kw.setdefault("timeout", self.request_timeout)
        return kw

    @property
    def uses_ollama(self) -> bool:
        specs = list(self.subjects) + list(self.judges.values()) + [self.default_judge, self.second_judge]
        return any(s is not None and s.provider == "ollama" for s in specs)

    def judge_for(self, subject: Subject) -> JudgeSpec:
        j = self.judges.get(subject.provider) or self.default_judge
        if j is None:
            raise SystemExit(f"No judge configured for provider '{subject.provider}'.")
        if j.provider == subject.provider and j.provider != "mock" and not self.allow_same_provider_judge:
            raise SystemExit(f"The judge for '{subject.id}' comes from the same provider ({j.provider}). "
                             "Use a different provider to reduce self-preference bias "
                             "(or set allow_same_provider_judge: true and accept the caveat).")
        if j.provider == subject.provider and j.model == subject.model:
            raise SystemExit("A judge must not be the same model as the subject it judges.")
        return j


def load_config(path: str) -> Config:
    p = Path(path)
    if not p.is_absolute():
        p = (Path.cwd() / p) if (Path.cwd() / p).exists() else ROOT / p
    raw = yaml.safe_load(p.read_text(encoding="utf-8"))
    c = Config()
    for k, v in raw.items():
        if v is None:
            continue
        if k == "subjects":
            c.subjects = [Subject(**s) for s in v]
        elif k == "judges":
            c.judges = {kk: JudgeSpec(**vv) for kk, vv in v.items()}
        elif k in ("default_judge", "second_judge"):
            setattr(c, k, JudgeSpec(**v))
        elif hasattr(c, k):
            setattr(c, k, v)
        else:
            raise SystemExit(f"Unknown config key: {k}")
    c.path = str(p)
    if not c.subjects:
        raise SystemExit("Config has no subjects.")
    if not c.arms:
        raise SystemExit("Config has no arms.")
    for a in c.arms:
        if not (ROOT / "frameworks" / f"{a}.md").exists():
            raise SystemExit(f"Arm '{a}' has no file frameworks/{a}.md")
    return c


def framework_text(arm: str) -> str:
    return (ROOT / "frameworks" / f"{arm}.md").read_text(encoding="utf-8").strip()
