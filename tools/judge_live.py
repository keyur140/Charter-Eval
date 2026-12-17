"""Judge a run with live calls instead of batch: the harness's own run_judging with judge_batch switched off in
memory only (no config change, so the frozen design hash is unchanged). Same judges, prompt, parser and budget cap.
Used from 2026-12-17 because the OpenAI account's batch queue cap ("token_limit_exceeded: Unable to reserve batch
capacity") blocked every OpenAI judge batch; see PREREGISTRATION.md.
Usage (from the charter-eval folder): python tools/judge_live.py <config> [--pilot]"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
from charter_eval.cli import _env, pilot_arms, pilot_tasks, tasks_for
_env()
from charter_eval.config import load_config
from charter_eval.judge import run_judging

cfg = load_config(sys.argv[1]); tasks = tasks_for(cfg)
if "--pilot" in sys.argv:
    cfg.reps = 1; cfg.run_name += "_quick"; cfg.arms = pilot_arms(cfg.arms); tasks = pilot_tasks(tasks)
cfg.judge_batch = False
print(run_judging(cfg, tasks, progress=True))
