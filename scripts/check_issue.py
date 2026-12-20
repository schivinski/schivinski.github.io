#!/usr/bin/env python3
"""Run every automatic check on one Marketing in 3 issue, in order, and print one summary.

    python3 scripts/check_issue.py watch/issues/<file>.yml [--paper paper.pdf] [--preview <folder>]

1. scripts/style_check.py       banned phrases from watch/STYLE_LOG.md           must pass
2. scripts/issue_lint.py        structure, lengths and fixed rules               must pass (warnings: look and decide)
3. scripts/repetition_check.py  repeated numbers and wording                     a list to read and reword
4. scripts/preview_issue.py     only with --preview: builds the page, PDF, report must pass

The hand check against the style log (tone, headings, labels) is still to be done after this: the scripts passing is
not enough (style log entry 7). Exit code 1 when a "must pass" check fails.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(name: str, cmd: list[str]) -> tuple[int, str]:
    r = subprocess.run([sys.executable, str(HERE / name), *cmd], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    print(f"\n===== {name}\n{out}")
    return r.returncode, (out.splitlines() or [""])[-1]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("issue")
    ap.add_argument("--paper")
    ap.add_argument("--preview", help="folder for the PDF, phone screenshot and report")
    a = ap.parse_args()
    rows, failed = [], False
    code, last = run("style_check.py", [a.issue])
    rows.append(("style check (banned phrases)", "pass" if code == 0 else "FAIL", last))
    failed |= code != 0
    code, last = run("issue_lint.py", [a.issue] + (["--paper", a.paper] if a.paper else []))
    rows.append(("rule check (structure and fixed rules)", "pass" if code == 0 else "FAIL", last))
    failed |= code != 0
    code, last = run("repetition_check.py", [a.issue])
    rows.append(("repetition (read and reword)", "read", last))
    if a.preview:
        code, last = run("preview_issue.py", [a.issue, "--out", a.preview])
        rows.append(("preview (page, PDF, report)", "pass" if code == 0 else "FAIL",
                     f"PDF, phone screenshot and report are in {a.preview}" if code == 0 else "see \"faults\" in the report above"))
        failed |= code != 0
    print("\n===== summary")
    for name, state, last in rows:
        print(f"{state:5} {name}: {last}")
    print("Still to do by hand: read every line against watch/STYLE_LOG.md, and check the numbers against the paper.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
