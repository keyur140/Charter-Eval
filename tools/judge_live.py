"""Judge a run with live calls instead of batch: the harness's own run_judging with judge_batch switched off in
memory only (no config change, so the frozen design hash is unchanged). Same judges, prompt, parser and budget cap.
Used from 2026-12-17 because the OpenAI account's batch queue cap ("token_limit_exceeded: Unable to reserve batch
capacity") blocked every OpenAI judge batch; see PREREGISTRATION.md.
--judge-provider=openai limits it to items whose judge is from that company (so an Anthropic batch for the other
items can run at the same time without judging anything twice).
Usage (from the charter-eval folder): python tools/judge_live.py <config> [--pilot] [--judge-provider=openai]"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from charter_eval.cli import _env, pilot_arms, pilot_tasks, tasks_for
_env()
from charter_eval.config import load_config
from charter_eval import judge as J
from charter_eval.judge import run_judging

only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--judge-provider=")]
if only:
    _todo = J._judge_todo
    J._judge_todo = lambda *a, **kw: [x for x in _todo(*a, **kw) if x[2].provider in only]

cfg = load_config(sys.argv[1]); tasks = tasks_for(cfg)
if "--pilot" in sys.argv:
    cfg.reps = 1; cfg.run_name += "_quick"; cfg.arms = pilot_arms(cfg.arms); tasks = pilot_tasks(tasks)
if "--keep-batch" not in sys.argv:      # --keep-batch: leave batch on (with --judge-provider=anthropic)
    cfg.judge_batch = False
print(run_judging(cfg, tasks, progress=True))
