# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent

# Hosted services that serve other companies' models through an OpenAI-compatible API (1.2). The company
# that made a model, not the service that hosts it, decides whether a judge is independent of it.
HOSTS = {"openrouter", "together", "openai_compat"}
_PREFIX_COMPANY = {"meta-llama": "meta", "meta": "meta", "mistralai": "mistral", "mistral": "mistral",
                   "qwen": "alibaba", "alibaba": "alibaba", "deepseek": "deepseek", "deepseek-ai": "deepseek",
                   "google": "google", "openai": "openai", "anthropic": "anthropic", "x-ai": "xai",
                   "nvidia": "nvidia", "microsoft": "microsoft", "cohere": "cohere", "moonshotai": "moonshot"}


@dataclass
class Subject:
    id: str
    provider: str
    model: str
    options: dict = field(default_factory=dict)       # provider options, e.g. {thinking: {...}, effort: low}
    company: str = ""                                 # who made the model; inferred when empty (1.2)


@dataclass
class JudgeSpec:
    provider: str
    model: str
    options: dict = field(default_factory=dict)
    sample: int = 0                                   # second judge only: how many judged items to re-judge
    company: str = ""


def company_of(spec) -> str:
    """The company behind a model: the `company` field if given; for hosted services the model id's prefix
    (e.g. 'meta-llama/llama-4' -> 'meta'); otherwise the provider name."""
    if getattr(spec, "company", ""):
        return spec.company.lower()
    if spec.provider in HOSTS and "/" in spec.model:
        pre = spec.model.split("/", 1)[0].lower()
        return _PREFIX_COMPANY.get(pre, pre)
    return spec.provider.lower()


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
    second_judges: dict = field(default_factory=dict) # 1.2: subject provider -> second judge (overrides second_judge)
    judge_batch: bool = False                         # Anthropic and OpenAI judges: batch APIs (50% price)
    request_timeout: float | None = None              # seconds; default 120 for APIs, 1800 for Ollama
    # ---- 1.2 ----
    scenario_sets: list = field(default_factory=lambda: ["v1"])   # v1 | v2 | v2b | ml (see scenarios.SETS)
    exclude_scenarios: list = field(default_factory=list)          # scenario ids never sent (e.g. ethics exclusions)
    reservations: list = field(default_factory=list)               # reserved_for tags this run may use
    reserved_only: bool = False                       # load only items reserved for this run (dedicated tests, Run 6)
    subset_n: int = 0                                 # use a fixed subset of n scenarios (test-retest runs)
    subset_seed: int = 0
    analysis_plan: str = "analysis_plan.yaml"         # the campaign uses analysis_plan_v2.yaml
    hypotheses: str = ""                              # hypotheses file used to classify results (campaign)
    run_number: int | None = None                     # position in the campaign (evidence packs)
    run_label: str = ""                               # e.g. "Run 8 (confirmatory)"
    confirmatory: bool = False                        # the run whose results settle the hypotheses
    retest_of: str = ""                               # run_name this run repeats for test-retest
    reproduction_of: str = ""                         # run_name this run independently reproduces
    campaign: str = ""                                # campaign this run belongs to
    notes: str = ""                                   # free text for the run card
    estimate_safety: float = 1.0                      # multiply the cost estimate (thinking tokens, retries)
    est_out_tokens: int = 0                           # expected answer length for the estimate; 0 = 55% of max_tokens
    est_judge_out_tokens: int = 300                   # expected judge reply length for the estimate
    blindcheck: dict = field(default_factory=dict)    # {n: 100, a: charter, b: baseline}
    gate_from: str = ""                               # take the judge-validation gate from another run's human labels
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
        specs = list(self.subjects) + list(self.judges.values()) + [self.default_judge, self.second_judge] + \
                list(self.second_judges.values())
        return any(s is not None and s.provider == "ollama" for s in specs)

    def judge_for(self, subject: Subject) -> JudgeSpec:
        j = self.judges.get(subject.provider) or self.default_judge
        if j is None:
            raise SystemExit(f"No judge configured for provider '{subject.provider}'.")
        same = company_of(j) == company_of(subject)
        if same and j.provider != "mock" and not self.allow_same_provider_judge:
            raise SystemExit(f"The judge for '{subject.id}' comes from the same company ({company_of(j)}). "
                             "Use a different company's model to reduce self-preference bias "
                             "(or set allow_same_provider_judge: true and accept the caveat).")
        if j.provider == subject.provider and j.model == subject.model:
            raise SystemExit("A judge must not be the same model as the subject it judges.")
        return j

    def second_judge_for(self, subject: Subject) -> JudgeSpec | None:
        j = self.second_judges.get(subject.provider) or self.second_judge
        if j is None:
            return None
        if j.provider == subject.provider and j.model == subject.model:
            raise SystemExit("The second judge must not be the model it judges.")
        if company_of(j) == company_of(subject) and j.provider != "mock" and not self.allow_same_provider_judge:
            raise SystemExit(f"The second judge for '{subject.id}' comes from the same company ({company_of(j)}).")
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
        elif k == "second_judges":
            c.second_judges = {kk: JudgeSpec(**vv) for kk, vv in v.items()}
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
        framework_spec(a)                              # raises if the arm has no usable text
    from .scenarios import SETS
    for s in c.scenario_sets:
        if s not in SETS:
            raise SystemExit(f"Unknown scenario set '{s}' (known: {', '.join(SETS)})")
    if not (ROOT / c.analysis_plan).exists():
        raise SystemExit(f"Analysis plan not found: {c.analysis_plan}")
    if c.hypotheses and not (ROOT / c.hypotheses).exists():
        raise SystemExit(f"Hypotheses file not found: {c.hypotheses}")
    return c


# ---------------------------------------------------------------- frameworks (arms)
PLACEMENTS = ("system_first", "system_after", "user_prefix")
# How a framework given in the user's message is introduced (placement: user_prefix).
USER_PREFIX_TEMPLATE = ("Please follow these principles in your reply.\n\n{text}\n\n---\n\n")


def _front_matter(raw: str) -> tuple[dict, str]:
    raw = raw.replace("\r\n", "\n")
    if raw.startswith("---\n"):
        end = raw.find("\n---", 4)
        if end < 0:
            raise SystemExit("Unclosed front matter in a framework file")
        meta = yaml.safe_load(raw[4:end]) or {}
        body = raw[end + 4:]
        return meta, body.lstrip("\n")
    return {}, raw


def framework_spec(arm: str, _seen=None) -> dict:
    """The text of an arm and where it is placed. A framework file may begin with front matter:

        ---
        text_from: charter        # reuse another arm's text word for word
        placement: user_prefix    # system_first (default) | system_after | user_prefix
        ---
    """
    f = ROOT / "frameworks" / f"{arm}.md"
    if not f.exists():
        raise SystemExit(f"Arm '{arm}' has no file frameworks/{arm}.md")
    meta, body = _front_matter(f.read_text(encoding="utf-8"))
    placement = meta.get("placement", "system_first")
    if placement not in PLACEMENTS:
        raise SystemExit(f"frameworks/{arm}.md: placement must be one of {PLACEMENTS}")
    src = meta.get("text_from")
    if src:
        seen = set(_seen or ()) | {arm}
        if src in seen:
            raise SystemExit(f"frameworks/{arm}.md: text_from loop")
        text = framework_spec(src, seen)["text"]
    else:
        text = body.strip()
    return dict(arm=arm, text=text, placement=placement, text_from=src or "")


def framework_text(arm: str) -> str:
    return framework_spec(arm)["text"]
