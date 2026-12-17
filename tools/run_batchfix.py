"""Run the charter-eval CLI unchanged, except that the Anthropic batch judge is handed only the Anthropic judges.
judge.py (frozen) picks `next(iter(judges.values())).client` for the Anthropic batch, which is the OpenAI client when a
run has both an OpenAI and an Anthropic judge and the OpenAI one comes first (Runs 5 and 7). Scoring, prompts and
parsing are untouched. Usage (from the charter-eval folder): python run_ce.py <normal charter_eval arguments>"""
import os, sys
ROOT = r"C:\Users\Owner\OneDrive\Desktop\charter-eval"
sys.path.insert(0, ROOT); os.chdir(ROOT)
from charter_eval import judge as J

_orig = J._run_batch
def _run_batch_anthropic_only(cfg, todo, judges, *a, **kw):
    return _orig(cfg, todo, {k: v for k, v in judges.items() if k[0] == "anthropic"}, *a, **kw)
J._run_batch = _run_batch_anthropic_only

args = sys.argv[1:]
if "--live-judge" in args:            # judge with live calls (OpenAI batch queue cap, 2026-12-17; see PREREGISTRATION.md)
    args.remove("--live-judge")
    import charter_eval.config as C, charter_eval.cli as CLI
    _load = C.load_config
    def _load_live(*a, **kw):
        cfg = _load(*a, **kw); cfg.judge_batch = False; return cfg
    C.load_config = CLI.load_config = _load_live

from charter_eval.cli import main
sys.exit(main(args))
