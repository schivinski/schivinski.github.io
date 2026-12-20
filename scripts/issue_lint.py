#!/usr/bin/env python3
"""Rule check for one Marketing in 3 issue: structure, lengths and the rules a script can test.

    python3 scripts/issue_lint.py watch/issues/<file>.yml [--paper paper.pdf|paper.txt]

It checks what watch/WATCH_GUIDE.md and watch/STYLE_LOG.md state as fixed rules (counts, lengths, where the authors
are named, dashes, citations, images, the agreed title, the also-new items). It prints ERROR lines (must be fixed) and
WARN lines (look and decide), and exits 1 when there is an error. With --paper it also lists every number in the
issue's text that does not occur in the paper (needs pdftotext for a PDF).

It does not judge the writing. The banned phrases are in scripts/style_check.py, repeated wording in
scripts/repetition_check.py, and tone is checked by hand against the style log.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ISSUES = ROOT / "watch" / "issues"
TOPICS = ["AI", "Advertising", "Social media", "UGC", "Influencers", "Personalization", "Privacy", "Retail", "Service",
          "Search", "Creative", "Research methods"]
DASH = re.compile("[\u2013\u2014]")
errors: list[str] = []
warns: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warns.append(msg)


def words(s) -> int:
    return len(str(s).split())


def flat(s) -> str:
    return " ".join(str(s).split())


def our_prose(d: dict) -> list[tuple[str, str]]:
    """(where, text) for every piece of text we wrote. Titles of papers and an author's comment are not ours."""
    out: list[tuple[str, str]] = []
    for k in ("dek", "short_title", "description", "short_answer"):
        out.append((k, str(d.get(k, ""))))
    out.append(("image.alt", str((d.get("image") or {}).get("alt", ""))))
    out.append(("image.caption", str((d.get("image") or {}).get("caption", ""))))
    out += [(f"takeaway {i + 1}", str(t)) for i, t in enumerate(d.get("takeaways") or [])]
    for i, s in enumerate(d.get("sections") or []):
        out.append((f"section {i + 1} heading", str(s.get("h", ""))))
        out.append((f"section {i + 1}", str(s.get("body", ""))))
        out += [(f"section {i + 1} facts", f"{a}: {b}") for a, b in (s.get("facts") or [])]
    out += [(f"step {i + 1}", f"{a} {b}") for i, (a, b) in enumerate(d.get("how_to") or [])]
    out += [(f"expect {i + 1}", str(t)) for i, t in enumerate(d.get("expect") or [])]
    out += [(f"limits {i + 1}", str(t)) for i, t in enumerate(d.get("limits") or [])]
    for i, q in enumerate(d.get("faq") or []):
        out.append((f"faq {i + 1}", f"{q.get('q', '')} {q.get('a', '')}"))
    out += [(f"also {i + 1}", str(a.get("text", ""))) for i, a in enumerate(d.get("also") or [])]
    for name, c in (d.get("charts") or {}).items():
        out.append((f"chart {name}", f"{c.get('title', '')} {c.get('source', '')} " + " ".join(str(b[0]) for b in c.get("bars", []))))
    return out


def agreed_title(d: dict) -> str | None:
    """The 'Agreed title' of this issue's slot in the plan, if the slot has one."""
    plan = ROOT / "watch" / ("PLAN_2027.md" if str(d["week_of"]) >= "2027" else "PLAN_2026.md")
    if not plan.exists():
        return None
    text = plan.read_text()
    m = re.search(rf"^### {d.get('issue')}\. .*?(?=^### |\Z)", text, re.M | re.S)
    if not m or str(d["week_of"]) not in m.group(0).split("\n", 1)[0] + m.group(0):
        return None
    slot = m.group(0)
    t = (re.search(r"\*\*Agreed title[^*]*\*\*:?\s*\"(.+?)\"\. Use it exactly", slot)
         or re.search(r"\*\*Agreed title[^*]*\*\*:?\s*\"([^\"]+)\"", slot))
    return t.group(1) if t else None


def paper_text(path: str) -> str:
    p = Path(path)
    if p.suffix.lower() == ".pdf":
        return subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True).stdout
    return p.read_text(errors="ignore")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("issue")
    ap.add_argument("--paper", help="the paper (PDF or text) to check the issue's numbers against")
    a = ap.parse_args()
    f = Path(a.issue)
    raw = f.read_text()
    d = yaml.safe_load(raw)
    special = d.get("kind") == "comment"
    p = d.get("paper") or {}

    # identity
    for k in ("week_of", "slug", "status", "title", "dek", "short_title", "description", "keywords", "topics", "image",
              "short_answer", "takeaways", "sections", "how_to", "expect", "limits", "faq"):
        if not d.get(k):
            err(f"missing field: {k}")
    if errors:
        return report(f)
    if not special and not d.get("issue"):
        err("missing field: issue")
    if d["status"] not in ("draft", "live"):
        err(f"status is '{d['status']}', expected draft or live")
    if not f.name.startswith(str(d["week_of"])) or not f.stem.endswith(d["slug"]):
        err(f"file name should be {d['week_of']}-{d['slug']}.yml")
    day = dt.date.fromisoformat(str(d["week_of"]))
    if not special and str(d["week_of"]) >= "2026-10-29" and day.weekday() not in (0, 3):
        err(f"week_of {d['week_of']} is a {day.strftime('%A')}; issues go out on Monday and Thursday")
    if d.get("email_key") and str(d["week_of"]) < "2027" and not special:
        warn("email_key is set on a 2026 issue; it is only needed when a date is corrected after the email went out")

    # title
    want = None if special else agreed_title(d)
    if want and flat(d["title"]) != flat(want):
        err(f"title differs from the agreed title in the plan: \"{want}\"")
    if not special and not want:
        warn("no 'Agreed title' found in the plan slot for this issue: confirm the title is agreed")
    q = d["title"].split("?")[0]
    if "?" in d["title"] and words(q) > 12:
        warn(f"the question in the title has {words(q)} words (aim for 12 or fewer)")

    # lengths and counts
    n = len(flat(d["description"]))
    if not 140 <= n <= 160:
        err(f"description is {n} characters (140 to 160)")
    n = words(d["short_answer"])
    if not 50 <= n <= 80:
        err(f"short answer is {n} words (50 to 80)")
    if len(d["takeaways"]) != 4:
        err(f"{len(d['takeaways'])} takeaways (exactly 4)")
    for i, t in enumerate(d["takeaways"], 1):
        if not re.search(r"\d", str(t)):
            err(f"takeaway {i} has no number")
        if re.match(r"\s*(In (the |a |an )?(study|experiment|first|second|third|fourth|pilot|field)|In Study|Across (the|all|both)|"
                    r"In (both|all|each))", str(t), re.I):
            err(f"takeaway {i} opens with where the result came from, not with the result (style log entry 10)")
    if len(d["how_to"]) != 6:
        err(f"{len(d['how_to'])} how-to steps (exactly 6)")
    for i, step in enumerate(d["how_to"], 1):
        if len(step) != 2:
            err(f"how-to step {i} is not a [title, text] pair")
            continue
        text = f"{step[0]} {step[1]}"
        if re.search(r"\b(the stud(y|ies)|the authors?|the researchers?|the paper|participants|respondents|the experiment|"
                     r"sample size|p\s*[<=]\s*0?\.\d)", text, re.I) or re.search(r"\d%", text):
            warn(f"how-to step {i} seems to refer to the paper or to a statistic: \"{flat(text)[:70]}\"")
    if not 4 <= len(d["faq"]) <= 5:
        err(f"{len(d['faq'])} FAQ items (4 or 5)")
    if not 8 <= len(d["keywords"]) <= 12:
        err(f"{len(d['keywords'])} keywords (8 to 12)")
    if not 2 <= len(d["topics"]) <= 3:
        err(f"{len(d['topics'])} topics (2 or 3)")
    for t in d["topics"]:
        if t not in TOPICS:
            err(f"topic '{t}' is not one of the existing topics ({', '.join(TOPICS)})")

    # paper block and authors
    if not special:
        for k in ("doi", "title", "authors", "authors_full", "year", "journal", "online", "researchers", "evidence"):
            if k not in p or p[k] in (None, "", []):
                err(f"paper.{k} is missing")
        res = p.get("researchers") or []
        names = [r.get("name", "") for r in res]
        if names and list(p.get("authors_full") or []) != names:
            err("paper.authors_full and the names in paper.researchers differ")
        ids = [r.get("orcid") for r in res if r.get("orcid")]
        for i in ids:
            if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", str(i)):
                err(f"ORCID '{i}' is not a bare iD (0000-0000-0000-0000)")
        if len(ids) != len(set(ids)):
            err("one ORCID iD is given to two authors")
        if p.get("online") and str(p["online"]) > str(d["week_of"]):
            err(f"the paper appeared online on {p['online']}, after the issue date")
        ev = p.get("evidence") or {}
        if ev.get("level") not in (1, 2, 3, None):
            err("evidence.level must be 1, 2, 3 or empty")
        if ev.get("level") is None and not str(ev.get("basis", "")).startswith("No level:"):
            err("no evidence level: basis must start with 'No level:'")
        if ev.get("level") == 1 and (ev.get("studies") or 1) > 1:
            warn("evidence level 1 with more than one study: keep 1 only if the authors call it one study")
        if ev.get("level") == 2 and (ev.get("studies") or 0) < 2:
            err("evidence level 2 needs two or more studies")
        if p.get("open_access") and not p.get("licence"):
            err("open_access is true but no licence is given")
        first = (p.get("authors") or [""])[0].split(",")[0].strip()
        bruno = any("Schivinski" in x for x in names)
        if first and not flat(d["description"]).startswith(first) and not bruno:
            err(f"description must start with the first author ({first} ...)")
        sa = flat(d["short_answer"])
        for nm in names:
            if nm and (nm in sa or re.search(rf"\b{re.escape(nm.split()[-1])}\b( et al\.| and | & |,)", sa)):
                err(f"the short answer names an author ({nm}); it names nobody (style log entry 9)")
                break
        body1 = str(d["sections"][0].get("body", ""))
        para1 = flat(body1.split("\n\n")[0])
        missing = [nm for nm in names if nm and nm not in para1]
        if missing and not bruno:
            err("the first paragraph of the first section does not name: " + ", ".join(missing))
        for nm in names:
            parts = nm.split()
            if len(parts) > 1 and nm not in raw and re.search(r"\s*\n\s*".join(map(re.escape, parts)), raw):
                err(f"'{nm}' is split over two lines in the file, so the builder will not link it: keep the name on one line")
        if bruno:
            warn("Bruno is an author: first person, no author emails of any kind, no disclosure line")

    # our prose: dashes, citations, importance words
    for where, text in our_prose(d):
        if DASH.search(text):
            err(f"en or em dash in {where}: \"{flat(text)[:60]}\"")
        if not where.startswith("also") and re.search(r"\bnot only\b", text, re.I):
            warn(f"\"not only\" in {where}: the \"not only X but also Y\" shape reads as written, say it plainly")
        for m in re.finditer(r"\(([^()]{3,80}?),? (19|20)\d{2}[a-z]?,\s*([A-Z][^()]{3,80})\)", text):
            err(f"citation with a journal name in {where}: ({m.group(0)[1:60]}")
    for i, s in enumerate(d["sections"], 1):
        if s.get("chart") and s["chart"] not in (d.get("charts") or {}):
            err(f"section {i} uses chart '{s['chart']}', which is not defined")

    # charts
    charts = d.get("charts") or {}
    used = {s.get("chart") for s in d["sections"] if s.get("chart")}
    if not special and not 1 <= len(charts) <= 3:
        warn(f"{len(charts)} charts (1 to 3)")
    for name, c in charts.items():
        if name not in used:
            warn(f"chart '{name}' is defined but no section uses it")
        lo, hi = c.get("scale", [0, 0])
        for b in c.get("bars", []):
            if not lo <= b[1] <= hi:
                err(f"chart '{name}': {b[1]} is outside the scale {lo} to {hi} (bars cannot go below the low end)")
            if len(str(b[0])) > 35:
                warn(f"chart '{name}': label over 35 characters: \"{b[0]}\"")
        if not c.get("source"):
            err(f"chart '{name}' has no source line (study and what the numbers are)")

    # images
    img = d["image"]
    for k in ("file", "og", "alt", "caption"):
        if not img.get(k):
            err(f"image.{k} is missing")
    for k in ("file", "og"):
        if img.get(k) and not (ROOT / "watch" / "images" / img[k]).exists():
            err(f"image file not found: watch/images/{img[k]}")
    if img.get("file"):
        stem = Path(img["file"]).stem
        if not list((ROOT / "watch" / "images" / "web").glob(f"{stem}-*.webp")):
            warn(f"no WebP copies for {img['file']}: run python3 scripts/make_watch_images.py and commit watch/images/web/")
    cap = str(img.get("caption", ""))
    if cap and not re.search(r"Photo: .+ on Unsplash\.|made with AI|Image: ", cap):
        warn("the caption has no photo credit (\"Photo: Name on Unsplash.\")")
    for c in d.get("author_comments") or []:
        if c.get("photo") and not (ROOT / "watch" / "images" / c["photo"]).exists():
            err(f"author photo not found: watch/images/{c['photo']}")
        if not special and c.get("name") not in [r.get("name") for r in p.get("researchers", [])]:
            err(f"author comment name '{c.get('name')}' is not in paper.researchers")
        if words(c.get("text", "")) > 85:
            warn(f"author comment is {words(c.get('text', ''))} words (ask Bruno when well over 80)")
    if len(d.get("author_comments") or []) > 2:
        err("more than two author comments")

    # also new
    also = d.get("also") or []
    if not special and len(also) != 2:
        err(f"{len(also)} also-new items (exactly 2)")
    others = {o.name: o.read_text().lower() for o in ISSUES.glob("*.yml") if o.resolve() != f.resolve()}
    for i, x in enumerate(also, 1):
        for k in ("doi", "title", "authors", "journal", "year", "text"):
            if not x.get(k):
                err(f"also {i}: {k} is missing")
        doi = str(x.get("doi", "")).lower()
        if doi and doi == str(p.get("doi", "")).lower():
            err(f"also {i} is the lead paper")
        hit = [nm for nm, t in others.items() if doi and doi in t]
        if hit:
            err(f"also {i} ({doi}) was already used in {hit[0]}")
        au = str(x.get("authors", ""))
        if au.count(",") >= 1 and " & " in au and ", & " not in au:
            warn(f"also {i}: three or more authors are written \"A, B, & C\" (comma before the &): \"{au}\"")
        n = len(re.findall(r"[.!?](\s|$)", flat(x.get("text", ""))))
        if not 3 <= n <= 5:
            warn(f"also {i} has {n} sentences (3 to 4)")
    for slug in d.get("related_pages") or []:
        if not (ROOT / "papers" / "data" / f"{slug}.yml").exists():
            err(f"related page '{slug}' does not exist in papers/data")

    # numbers against the paper
    if a.paper:
        text = paper_text(a.paper).replace("\u2212", "-").replace("\u00ad", "")
        have = {x.replace(",", "") for x in re.findall(r"\d[\d,]*\.?\d*", text)}
        missing = []
        for where, t in our_prose(d):
            if where.startswith(("step", "also", "image")):
                continue
            for num in re.findall(r"\d[\d,]*\.?\d*", t):
                num = num.rstrip(".,")
                bare = num.replace(",", "")
                if re.fullmatch(r"(19|20)\d{2}", bare):        # a year, usually a date of ours
                    continue
                if len(bare) > 1 and bare not in have and (bare, where) not in missing:
                    missing.append((bare, where))
        for bare, where in missing:
            warn(f"number {bare} in {where} is not in the paper as written: check it (a date, a rounded or a computed figure?)")
    return report(f)


def report(f: Path) -> int:
    for m in errors:
        print("ERROR", m)
    for m in warns:
        print("WARN ", m)
    print(f"issue lint: {f.name}: {len(errors)} error(s), {len(warns)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
