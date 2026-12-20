#!/usr/bin/env python3
"""Find and verify the two "also new" papers of a Marketing in 3 issue.

    python3 scripts/also_new.py search "celebrity endorsement social media" --before 2026-12-24
    python3 scripts/also_new.py verify 10.1080/02650487.2026.2722506 10.1080/13527266.2026.2714915

search  asks OpenAlex for recent journal articles with an abstract, keeps marketing, advertising and consumer
        journals, and marks each one USED (its DOI is already in an issue file) or free. Run it with two or three
        different sets of words. The plan's reserve list is not pruned, so check its papers here too.
verify  prints, for each DOI: where it was used (must be nowhere), the date, journal and authors from Crossref and
        OpenAlex, the abstract (write the blurb from it, in our own words), and a stub for the `also:` block.

Rules (watch/WATCH_GUIDE.md): two items per issue, abstract verified, published before the issue's date, never used
in any earlier issue, 3 to 4 sentences in our own words, ending on a fresh line.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "schivinski.com Marketing in 3"}
JOURNALS = re.compile(r"Marketing|Advertising|Consumer|Retailing|Interactive|Business Research|Brand|Service Research|"
                      r"Management Science|Information Systems Research", re.I)


def get(url: str) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def used_text() -> dict[str, str]:
    return {f.name: f.read_text().lower() for f in (ROOT / "watch" / "issues").glob("*.yml")}


def where_used(doi: str, files: dict[str, str]) -> list[str]:
    return [n for n, t in files.items() if doi.lower() in t]


def abstract(w: dict) -> str:
    inv = w.get("abstract_inverted_index") or {}
    return " ".join(t for _, t in sorted((p, t) for t, ps in inv.items() for p in ps))


def names(surnames: list[str]) -> str:
    if len(surnames) == 1:
        return surnames[0]
    if len(surnames) == 2:
        return f"{surnames[0]} & {surnames[1]}"
    return ", ".join(surnames[:-1]) + f", & {surnames[-1]}"


def search(a) -> int:
    files = used_text()
    flt = f"from_publication_date:{a.since},to_publication_date:{a.before},type:article,has_abstract:true"
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"search": a.words, "filter": flt, "per-page": a.n, "sort": "relevance_score:desc"})
    shown = 0
    for w in get(url).get("results", []):
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
        if not doi or not JOURNALS.search(src):
            continue
        mark = "USED" if where_used(doi, files) else "free"
        print(f"{mark}  {w.get('publication_date')}  {src[:40]:40}  {doi}\n      {w.get('title')}")
        shown += 1
    print(f"{shown} article(s) in marketing, advertising and consumer journals, published {a.since} to {a.before}.")
    return 0


def verify(a) -> int:
    files = used_text()
    bad = 0
    for doi in a.doi:
        doi = doi.replace("https://doi.org/", "").strip()
        print(f"== {doi}")
        hit = where_used(doi, files)
        print("   used in:", ", ".join(hit) if hit else "no issue (free)")
        bad += bool(hit)
        try:
            w = get(f"https://api.openalex.org/works/https://doi.org/{doi}")
        except Exception:
            w = {}
        try:
            m = get(f"https://api.crossref.org/works/{doi}")["message"]
        except Exception:
            m = {}
        title = re.sub(r"<[^>]+>", "", (m.get("title") or [w.get("title") or ""])[0])
        journal = (m.get("container-title") or [((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""])[0]
        journal = journal.replace("&amp;", "&")
        online = (m.get("published-online") or m.get("published") or {}).get("date-parts", [[None]])[0]
        fam = [x.get("family", "") for x in m.get("author", [])] or [x["author"]["display_name"].split()[-1] for x in w.get("authorships", [])]
        year = online[0] if online and online[0] else (w.get("publication_date") or "")[:4]
        print(f"   {journal} | online {'-'.join(str(x) for x in online if x)} (OpenAlex: {w.get('publication_date')}) | type {w.get('type')}")
        print(f"   {title}")
        ab = abstract(w) or re.sub(r"<[^>]+>", " ", m.get("abstract", ""))
        print("   ABSTRACT:", " ".join(ab.split()) if ab else "NONE FOUND: do not use this paper without a verified abstract")
        bad += not ab
        print("   stub:")
        print(f'  - doi: "{doi}"\n    title: "{title}"\n    authors: "{names(fam)}"\n    journal: "{journal}"\n    year: {year}\n    text: >-\n      ...')
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("words")
    s.add_argument("--before", required=True, help="the issue's date, YYYY-MM-DD")
    s.add_argument("--since", default="", help="earliest publication date (default: 6 months before --before)")
    s.add_argument("--n", type=int, default=50)
    v = sub.add_parser("verify")
    v.add_argument("doi", nargs="+")
    a = ap.parse_args()
    if a.cmd == "search":
        if not a.since:
            y, mth, day = map(int, a.before.split("-"))
            mth -= 6
            if mth < 1:
                y, mth = y - 1, mth + 12
            a.since = f"{y:04d}-{mth:02d}-01"
        return search(a)
    return verify(a)


if __name__ == "__main__":
    sys.exit(main())
