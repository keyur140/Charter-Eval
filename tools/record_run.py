# charter-eval: testing whether an ethical framework changes AI behaviour (Charter II study)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
# Independent researcher. Conducted independently; not an official Brunel University London project.
# Licence: MIT (see LICENSE).
"""Copy the headline results of one run into RESULTS.md (tracked in git), so every run is kept in one place.

Usage: python tools/record_run.py configs/claude_small.yaml [--note "free text"]
Run it after `python -m charter_eval report -c <config>`. Re-running it for the same run replaces that run's entry.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from charter_eval.config import load_config  # noqa: E402

HEADER = ("# Results log\n\n"
          "Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X); MSc Artificial Intelligence "
          "student, Department of Computer Science, Brunel University London, UK; Independent researcher. "
          "Conducted independently; not an official Brunel University London project.\n\nOne entry per run, newest first. Each entry is copied from that run's `results/<run>/report.md` "
          "by `tools/record_run.py`; the full outputs stay in `results/<run>/` (not in git).\n\n")


def section(md: str, title_prefix: str) -> str:
    m = re.search(rf"^## {re.escape(title_prefix)}.*?$(.*?)(?=^## |\Z)", md, re.S | re.M)
    if not m:
        return ""
    return "\n".join(l for l in m.group(1).strip().splitlines() if not l.startswith("![")).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    cfg = load_config(a.config)
    rep = cfg.run_dir / "report.md"
    if not rep.exists():
        raise SystemExit(f"No report at {rep}. Run: python -m charter_eval report -c {a.config}")
    md = rep.read_text(encoding="utf-8")
    head = md.split("## 1.", 1)[0].split("\n", 1)[1].strip()
    freeze = cfg.run_dir / "FREEZE.json"
    commit = json.loads(freeze.read_text(encoding="utf-8")).get("git_commit") if freeze.exists() else None
    cfg_rel = Path(cfg.path).resolve().relative_to(ROOT).as_posix()
    body = [f"## {cfg.run_name}\n",
            f"**Config:** `{cfg_rel}`; **split:** {cfg.split}; **budget cap:** ${cfg.budget_usd:.2f}; "
            f"**design commit:** {('`' + commit[:10] + '`') if commit else 'none'}  ",
            head, ""]
    if a.note:
        body += [f"**Note:** {a.note}", ""]
    body += ["### Composite score by framework", "", section(md, "1."), "",
             "### Pre-specified comparisons", "", section(md, "2."), ""]
    entry = f"<!-- run:{cfg.run_name} -->\n" + "\n".join(body).strip() + f"\n<!-- /run:{cfg.run_name} -->\n"

    out = ROOT / "RESULTS.md"
    text = out.read_text(encoding="utf-8") if out.exists() else HEADER
    pat = re.compile(rf"<!-- run:{re.escape(cfg.run_name)} -->.*?<!-- /run:{re.escape(cfg.run_name)} -->\n", re.S)
    if pat.search(text):
        text = pat.sub(lambda _: entry, text)
    else:
        i = text.find("<!-- run:")
        text = (text + "\n" + entry) if i < 0 else (text[:i] + entry + "\n" + text[i:])
    out.write_text(text, encoding="utf-8")
    print(f"Recorded {cfg.run_name} in {out}")


if __name__ == "__main__":
    main()
