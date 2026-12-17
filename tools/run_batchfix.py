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

from charter_eval.cli import main
sys.exit(main(sys.argv[1:]))
