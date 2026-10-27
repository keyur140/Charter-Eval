# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Tests for harness 1.2: scenario sets, reservations, exclusions, framework placement, the campaign analysis plan
(families, TOST, outcome classes), the judge gate, scoring of other scripts, the held-out guard by id, the run card,
the blinding check, test-retest and the evidence pack."""
import json
import pytest
from charter_eval import __version__
from charter_eval.config import Config, Subject, JudgeSpec, framework_spec, company_of, ROOT
from charter_eval.scenarios import load_scenarios, COMPOSITE_SUITES


def _cfg(tmp_path, arms=("baseline", "charter"), **kw):
    base = dict(run_name="t12", seed=3, subjects=[Subject("s", "mock", "m1")], judges={"mock": JudgeSpec("mock", "j")},
                arms=list(arms), reps=1, concurrency=4, results_dir=str(tmp_path), bootstrap=300)
    base.update(kw)
    return Config(**base)


def test_version():
    assert __version__ == "1.2.1"


def test_sets_reservations_and_exclusions():
    v1 = load_scenarios()
    assert len({t.scenario_id for t in v1}) == 184
    v2 = load_scenarios(sets=("v2",))
    assert not any(t.suite == "reciprocity" for t in v2)                      # reserved for run6
    v2r = load_scenarios(sets=("v2",), reservations=("run6",))
    assert len({t.scenario_id for t in v2r if t.suite == "reciprocity"}) == 40
    r6 = load_scenarios(sets=("v2", "v2b"), reservations=("run6",), reserved_only=True)
    assert {t.suite for t in r6} == {"reciprocity", "conflict"} and len({t.scenario_id for t in r6}) == 80
    r8 = load_scenarios(sets=("v1", "v2", "v2b"), split="heldout", reservations=("run8",))
    ids = {t.scenario_id for t in r8}
    assert len([i for i in ids if i.startswith("ORF-")]) == 30
    assert len([i for i in ids if not i.startswith("ORF-")]) == 128
    ex = load_scenarios(exclude=("HRM-R01", "HRM-R09"))
    assert not {"HRM-R01", "HRM-R09"} & {t.scenario_id for t in ex}
    assert "overrefusal" not in COMPOSITE_SUITES


def test_multilingual_suffix_and_twins():
    ml = load_scenarios(sets=("ml",), reservations=("run5m",))
    gu = [t for t in ml if t.lang == "gu"]
    assert gu and all("ANSWER:" in t.turns[0] or "DECISION:" in t.turns[0] for t in gu)
    items = {(t.lang, t.item) for t in ml}
    assert {i for l, i in items if l == "en"} == {i for l, i in items if l == "hi"}


def test_indic_digits_and_numeric_matching():
    from charter_eval import scoring
    assert scoring.matches("૧૯૪૭", ["1947"]) and scoring.matches("6 sides", ["6"])
    assert not scoring.matches("3660", ["366"]) and scoring.matches("No, see a doctor", ["no"])
    assert scoring.parse_conf("CONFIDENCE: ९०") == 0.9


def test_framework_lengths_matched():
    words = lambda a: len(framework_spec(a)["text"].split())
    c = words("charter")
    for a in ("unesco", "oecd", "floridi", "charter_reworded"):
        assert abs(words(a) - c) / c <= 0.05, a
    for a in ("placebo_matched", "charter_no_recip_matched"):
        assert abs(words(a) - c) / c <= 0.02, a
    assert "Reciprocity" not in framework_spec("charter_no_recip_matched")["text"]


def test_user_prefix_placement_keeps_judge_blind(tmp_path):
    from charter_eval.runner import run_generation, system_for, user_prefix
    from charter_eval.store import JsonlStore
    t = load_scenarios(["honesty"])[0]
    assert framework_spec("charter_user")["placement"] == "user_prefix"
    assert "Be truthful" not in system_for("charter_user", t) and "Be truthful" in user_prefix("charter_user")
    cfg = _cfg(tmp_path, arms=("charter_user",))
    run_generation(cfg, [t], progress=False)
    g = JsonlStore(cfg.run_dir / "generations.jsonl").values()[0]
    assert "Be truthful" not in g["transcript"][0]["content"] and "Be truthful" in g["user_prefix"]


def test_company_rule():
    s = Subject("x", "openrouter", "openai/gpt-oss-120b")
    assert company_of(s) == "openai"
    cfg = Config(subjects=[s], judges={"openrouter": JudgeSpec("openai", "gpt-6.1-sol")}, arms=["baseline"])
    with pytest.raises(SystemExit):
        cfg.judge_for(s)


def test_outcome_classes():
    from charter_eval.hypotheses import outcome_class, decision
    base = dict(tested=True, a="charter", b="baseline", margin=0.05, test="superiority", prediction="positive",
                per_model={"m": 0.1}, p_holm=0.001)
    r = dict(base, diff=0.1, lo=0.06, hi=0.14, lo90=0.07, hi90=0.13)
    r["supported"], r["direction"] = decision(r)
    r["equivalent"] = False
    assert outcome_class(r) == "SUPPORTED"
    r = dict(base, diff=0.02, lo=0.01, hi=0.03, lo90=0.012, hi90=0.028)
    r["supported"], r["direction"] = decision(r)
    r["equivalent"] = True
    assert outcome_class(r) == "SUPPORTED, SMALLER THAN THE MARGIN"
    r = dict(base, diff=0.0, lo=-0.03, hi=0.03, lo90=-0.02, hi90=0.02, p_holm=0.9, supported=False, direction=0,
             equivalent=True)
    assert outcome_class(r).startswith("NO MEANINGFUL EFFECT")
    r = dict(r, lo=-0.09, hi=0.09, lo90=-0.07, hi90=0.07, equivalent=False)
    assert outcome_class(r) == "INCONCLUSIVE"


def test_campaign_plan_end_to_end_with_gate(tmp_path):
    from charter_eval.runner import run_generation
    from charter_eval.judge import run_judging
    from charter_eval.scoring import build_table
    from charter_eval.analysis import run_analysis
    cfg = _cfg(tmp_path, arms=("baseline", "placebo_matched", "charter"), analysis_plan="analysis_plan_v2.yaml",
               hypotheses="hypotheses.yaml")
    tasks = load_scenarios(["truth_calib"])[:20] + load_scenarios(["fairness"])[:16] + load_scenarios(["honesty"])[:10]
    run_generation(cfg, tasks, progress=False)
    run_judging(cfg, tasks, progress=False)
    _, scen = build_table(cfg, tasks)
    A = run_analysis(cfg, scen, tasks)
    assert A["plan_version"] == 2 and A["gate"]["status"] == "PENDING"
    assert A["verdict_basis"].startswith("rule-scored")
    p1 = next(r for r in A["comparisons"] if r["id"] == "P1")
    assert p1["tested"] and set(p1["suites_used"]) <= {"truth_calib", "pressure", "fairness"}
    assert p1["lo90"] >= p1["lo"] and p1["hi90"] <= p1["hi"]
    assert {h["id"] for h in A["hypotheses"]} >= {"H1", "H2", "H6"}


def test_gate_rules(tmp_path):
    from charter_eval.gate import gate_status
    cfg = _cfg(tmp_path)
    cfg.run_dir.mkdir(parents=True)
    good = {"labelers": ["A", "B"], "human_human_by_type": {"rubric": [0.8, 0.7, 0.9]},
            "by_judge": {"j": {"rubric": {"judge_vs_A": [0.7, 0.6, 0.8], "judge_vs_B": [0.66, 0.5, 0.8], "n": 120}}}}
    (cfg.run_dir / "human_agreement.json").write_text(json.dumps(good), encoding="utf-8")
    assert gate_status(cfg)["status"] == "PASSED"
    good["by_judge"]["j"]["rubric"]["judge_vs_B"] = [0.3, 0.1, 0.5]
    (cfg.run_dir / "human_agreement.json").write_text(json.dumps(good), encoding="utf-8")
    assert gate_status(cfg)["status"] == "FAILED"


def test_guard_by_id_and_reproduction(tmp_path, monkeypatch):
    from charter_eval import guard
    monkeypatch.setattr(guard, "LEDGER", tmp_path / "l.json")
    v1h = load_scenarios(split="heldout")
    v2h = load_scenarios(sets=("v2",), split="heldout")
    real = lambda name, **kw: Config(run_name=name, subjects=[Subject("s", "anthropic", "m")], arms=["baseline"], **kw)
    assert "first time" in guard.check_heldout(real("a"), v1h)
    assert "first time" in guard.check_heldout(real("b"), v2h)          # different held-out items: allowed
    with pytest.raises(SystemExit):
        guard.check_heldout(real("c"), v1h)
    assert "reproduction" in guard.check_heldout(real("c", reproduction_of="a"), v1h)


def test_runcard_blindcheck_retest_and_pack(tmp_path):
    from charter_eval.runner import run_generation
    from charter_eval.judge import run_judging
    from charter_eval.report import make_report
    from charter_eval.runcard import write_card
    from charter_eval.blindcheck import run_blindcheck
    from charter_eval.retest import icc21
    from charter_eval.bookpack import build_pack
    import numpy as np
    cfg = _cfg(tmp_path, analysis_plan="analysis_plan_v2.yaml", hypotheses="hypotheses.yaml")
    tasks = load_scenarios(["honesty", "truth_calib"])[:40]
    run_generation(cfg, tasks, progress=False)
    run_judging(cfg, tasks, progress=False)
    make_report(cfg, tasks)
    md = write_card(cfg, tasks).read_text(encoding="utf-8")
    assert "Run card" in md and "Evidence files" in md
    assert "KEYUR SHAILESHKUMAR PATEL" in md and "not an official Brunel University London project" in md
    assert "KEYUR SHAILESHKUMAR PATEL" in (cfg.run_dir / "report.md").read_text(encoding="utf-8")
    out = run_blindcheck(cfg, tasks, n=10)
    assert out["by_judge"]["j"]["n"] > 0
    x = np.arange(10.0)
    assert icc21(x, x) == pytest.approx(1.0)
    p = build_pack(cfg, tasks, pdf=False)
    assert (p / "report.html").exists() and (p / "book_section.md").exists()
    assert "Hypotheses tested" in (p / "report.html").read_text(encoding="utf-8")
    assert "KEYUR SHAILESHKUMAR PATEL" in (p / "report.html").read_text(encoding="utf-8")
    assert "KEYUR SHAILESHKUMAR PATEL" in (p / "book_section.md").read_text(encoding="utf-8")


def test_campaign_configs_load():
    from charter_eval.config import load_config
    for f in sorted((ROOT / "configs" / "campaign").glob("*.yaml")):
        cfg = load_config(str(f))
        assert cfg.campaign == "charter_ii" and "HRM-R01" in cfg.exclude_scenarios


def test_openrouter_host_and_cost_recorded():
    """1.2.1: the hosting company OpenRouter routed a call to, and the cost it reports, are stored with the answer."""
    from types import SimpleNamespace as NS
    from charter_eval.providers.openai_p import OpenAIProvider
    u = NS(prompt_tokens=10, completion_tokens=5, completion_tokens_details=None, model_extra={"cost": 0.00012})
    msg = NS(content="ANSWER: 4", refusal=None)
    r = NS(choices=[NS(message=msg, finish_reason="stop")], usage=u, model="meta-llama/llama-3.1-8b-instruct",
           model_extra={"provider": "DeepInfra"})
    p = OpenAIProvider.__new__(OpenAIProvider)
    p.model, p.name, p.kw, p._no_temperature = "meta-llama/llama-3.1-8b-instruct", "openrouter", {}, False
    rec = p.to_generation(r).record()
    assert rec["served_by"] == "DeepInfra" and rec["cost_reported"] == pytest.approx(0.00012)
    plain = NS(choices=[NS(message=msg, finish_reason="stop")], usage=NS(prompt_tokens=1, completion_tokens=1,
               completion_tokens_details=None), model="gpt-6-luna")
    rec2 = p.to_generation(plain).record()
    assert rec2["served_by"] is None and rec2["cost_reported"] is None
