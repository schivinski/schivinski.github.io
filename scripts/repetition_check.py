#!/usr/bin/env python3
"""Repetition check for one Marketing in 3 issue (watch/WATCH_GUIDE.md, "Freshness rules").

    python3 scripts/repetition_check.py watch/issues/<file>.yml [--n 5] [--strict]

It reports three things, all of them to be fixed by hand before the issue goes to Bruno:
  1. Numbers that appear in three or more blocks of the issue (short answer, takeaways, sections, FAQ, what to
     expect, limits). Each fact has one home.
  2. Runs of N words (default 5) that occur more than once inside the issue.
  3. Runs of N words that the issue shares with any other issue file. Keep the structure, vary the sentences.

Not checked, on purpose: the agreed title, the paper block, chart data, keywords, image fields and an author's own
comment (their words are never rewritten). The six how-to step titles and section headings are checked like any text.
With --strict the script exits 1 when anything is reported; without it, it always exits 0 (it is a reading aid).
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

import yaml

SKIP_KEYS = {"title", "paper", "charts", "keywords", "image", "author_comments", "related_pages", "topics",
             "slug", "week_of", "status", "issue", "email_key", "sources", "bibliography", "about", "source_basis"}
BLOCKS = ("dek", "description", "short_answer", "takeaways", "sections", "how_to", "expect", "limits", "faq")
NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?")


def strings(x, key: str = "") -> list[str]:
    """Every piece of prose under x, skipping fields that are not ours to vary."""
    out: list[str] = []
    if isinstance(x, str):
        out.append(x)
    elif isinstance(x, dict):
        for k, v in x.items():
            if k in SKIP_KEYS:
                continue
            if k == "also":                       # only the blurbs; titles and journals are citations
                out += [a.get("text", "") for a in (v or []) if isinstance(a, dict)]
                continue
            if k in ("chart", "doi", "url", "photo", "file", "og"):
                continue
            out += strings(v, k)
    elif isinstance(x, list):
        for v in x:
            out += strings(v, key)
    return out


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def grams(text: str, n: int) -> list[str]:
    w = words(text)
    return [" ".join(w[i:i + n]) for i in range(len(w) - n + 1)]


def wordy(phrase: str) -> bool:
    """A run made mostly of figures ("3 64 out of 7") is a scale, not wording."""
    return sum(1 for t in phrase.split() if t.isalpha() and len(t) > 1) >= 4


def stretches(texts: list[str], n: int, hit) -> dict[str, list[str]]:
    """Walk each text once and join neighbouring hits into the longest shared stretch.
    hit(gram) returns a list (who else has it, or how often) or an empty list."""
    out: dict[str, list[str]] = {}
    for text in texts:
        w = words(text)
        i = 0
        while i <= len(w) - n:
            who = hit(" ".join(w[i:i + n]))
            if not who:
                i += 1
                continue
            j, seen = i, list(who)
            while j + 1 <= len(w) - n:
                more = hit(" ".join(w[j + 1:j + 1 + n]))
                if not more:
                    break
                seen += [x for x in more if x not in seen]
                j += 1
            phrase = " ".join(w[i:j + n])
            if wordy(phrase):
                out.setdefault(phrase, seen)
            i = j + 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("issue")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    f = Path(a.issue)
    d = yaml.safe_load(f.read_text())
    problems = 0

    # 1. Numbers that travel across blocks
    where: dict[str, set[str]] = collections.defaultdict(set)
    for block in BLOCKS:
        for s in strings({block: d.get(block)}):
            for num in NUMBER.findall(s):
                num = num.rstrip(",.")
                if re.fullmatch(r"(19|20)\d{2}", num):                              # a year is not a finding
                    continue
                if len(num.strip("%").replace(",", "")) > 1 or num.endswith("%"):   # skip bare 1-digit counts
                    where[num].add(block)
    spread = {n: sorted(b) for n, b in where.items() if len(b) >= 3}
    print(f"1. Numbers in three or more blocks: {len(spread)}")
    for num, blocks in sorted(spread.items()):
        print(f"   {num}: {', '.join(blocks)}")
    problems += len(spread)

    # 2. Word runs repeated inside the issue
    texts = strings(d)
    counts = collections.Counter(g for t in texts for g in grams(t, a.n))
    inside = stretches(texts, a.n, lambda g: [f"{counts[g]}x"] if counts[g] >= 2 else [])
    print(f"2. Runs of {a.n} or more words repeated inside the issue: {len(inside)}")
    for g, k in sorted(inside.items()):
        print(f"   \"{g}\" ({k[0]})")
    problems += len(inside)

    # 3. Word runs shared with other issues
    mine = set(counts)
    owners: dict[str, list[str]] = collections.defaultdict(list)
    for other in sorted(f.parent.glob("*.yml")):
        if other.resolve() == f.resolve():
            continue
        try:
            od = yaml.safe_load(other.read_text())
        except Exception:
            continue
        for g in {g for t in strings(od) for g in grams(t, a.n)} & mine:
            owners[g].append(other.name[:40])
    shared = stretches(texts, a.n, lambda g: owners.get(g, []))
    print(f"3. Runs of {a.n} or more words shared with other issues: {len(shared)}")
    for g, files in sorted(shared.items()):
        more = f" and {len(files) - 3} more" if len(files) > 3 else ""
        print(f"   \"{g}\": {', '.join(files[:3])}{more}")
    problems += len(shared)

    print("Nothing to fix." if not problems else f"{problems} item(s) to move or reword.")
    return 1 if (a.strict and problems) else 0


if __name__ == "__main__":
    sys.exit(main())
