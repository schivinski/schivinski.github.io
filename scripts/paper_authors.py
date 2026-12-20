#!/usr/bin/env python3
"""Draft the `paper.researchers` block of a Marketing in 3 issue from Crossref and OpenAlex.

Usage: python scripts/paper_authors.py <doi> [paper.pdf]

Prints YAML with each author's name, affiliation and ORCID. It is a starting point only: names and affiliations must be
checked against the paper itself (the published byline and affiliation footnotes win).

ORCID rule (Bruno, 14 Dec 2026): an iD comes from the paper itself. So an iD is kept only when the publisher lists it
for that author in Crossref, which mirrors what the paper prints. An iD that only OpenAlex knows is NOT used; it is
shown as a comment so it can be compared with the paper. Authors are matched by their full name, never by surname
alone (three authors named Zhang once received the same iD), and one iD is never given to two authors.
With the PDF as a second argument, the iDs the PDF links to are listed too (needs poppler's pdfinfo): an iD printed in
the paper but missing from Crossref can then be added by hand, next to the author it stands beside.
"""
import json
import re
import subprocess
import sys
import unicodedata
import urllib.request

UA = {"User-Agent": "schivinski.com Marketing in 3"}


def get(url: str) -> dict:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def key(name: str) -> str:
    """Full name without accents, case or punctuation: 'Xiaodan Zhang' -> 'xiaodan zhang'."""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z ]", " ", s.lower()).split())


def bare(orcid: str) -> str:
    return orcid.rsplit("/", 1)[-1] if orcid else ""


def main(doi: str, pdf: str | None = None) -> None:
    try:
        oa_work = get(f"https://api.openalex.org/works/doi:{doi}")
    except Exception:
        oa_work = {}
    oa = oa_work.get("authorships", [])
    try:
        m = get(f"https://api.crossref.org/works/{doi}")["message"]
    except Exception:
        m = {}
    cr = m.get("author", [])
    if not cr and not oa:
        sys.exit("Neither Crossref nor OpenAlex answered. Take the authors from the paper.")

    oa_by_name = {key(a["author"]["display_name"]): a for a in oa}
    rows = []
    if cr:                                           # the publisher's own list, in byline order
        for a in cr:
            name = " ".join(x for x in (a.get("given"), a.get("family")) if x)
            o = oa_by_name.get(key(name), {})
            raw = o.get("raw_affiliation_strings") or []
            aff = "; ".join(x.get("name", "") for x in a.get("affiliation", [])) or (raw[0] if raw else "")
            rows.append([name, aff, bare(a.get("ORCID", "")), bare((o.get("author") or {}).get("orcid") or "")])
    else:
        print("  # Crossref did not answer: no ORCID is filled in. Take the iDs from the paper.")
        for o in oa:
            raw = o.get("raw_affiliation_strings") or []
            rows.append([o["author"]["display_name"], raw[0] if raw else "", "", bare(o["author"].get("orcid") or "")])

    if m:                                            # the top of the paper block, to be checked against the paper
        online = (m.get("published-online") or m.get("published") or {}).get("date-parts", [[None]])[0]
        printed = (m.get("published-print") or {}).get("date-parts", [[None]])[0]
        lic = [x.get("URL", "") for x in m.get("license", [])]
        cc = next((u for u in lic if "creativecommons" in u), "")
        fam = [(a.get("family", ""), a.get("given", "")) for a in cr]
        print("paper:")
        print(f'  doi: "{doi}"')
        print(f'  title: "{re.sub("<[^>]+>", "", (m.get("title") or [""])[0])}"   # as printed in the paper')
        initials = lambda g: " ".join(w[0] + "." for w in re.sub(r"\([^)]*\)", " ", g).replace("-", " ").split())
        print("  authors: [" + ", ".join(f'"{f}, {initials(g)}"' for f, g in fam) + "]")
        print("  authors_full: [" + ", ".join(f'"{g} {f}"' for f, g in fam) + "]")
        print(f"  year: {online[0] if online and online[0] else ''}                     # the year it appeared online")
        print(f'  journal: "{(m.get("container-title") or [""])[0].replace("&amp;", "&")}"')
        if m.get("volume"):
            when = f"; printed {'-'.join(str(x) for x in printed if x)}" if printed and printed[0] else ""
            print(f'  volume: "{m.get("volume")}"                 # Crossref{when}')
            if m.get("issue"):
                print(f'  issue: "{m.get("issue")}"')
            if m.get("page"):
                print(f'  pages: "{m.get("page")}"')
        day = "-".join(f"{x:02d}" if i else str(x) for i, x in enumerate(online)) if online and online[0] else ""
        if not m.get("published-online") or len(online) < 3:
            day = f'{oa_work.get("publication_date") or day}'
            print(f'  online: "{day}"           # Crossref gives no full online date; this one is from OpenAlex: check it on the article page')
        else:
            print(f'  online: "{day}"')
        print(f"  open_access: {'true' if cc else 'false'}            # true only with an open licence in the PDF or Crossref")
        print(f'  licence: "{cc}"' + ("   # write it as CC BY 4.0 and so on, and check the PDF" if cc else ""))

    used: dict[str, str] = {}
    print("  researchers:   # check every line against the paper's byline and affiliations")
    for name, aff, orcid, oa_orcid in rows:
        note = ""
        if orcid and orcid in used:
            note = f"   # {orcid} is already given to {used[orcid]}: left empty, check the paper"
            orcid = ""
        elif orcid:
            used[orcid] = name
        elif oa_orcid:
            note = f"   # OpenAlex lists {oa_orcid}; the publisher does not. Use it only if the paper prints it"
        print(f'    - name: "{name}"')
        print(f'      affiliation: "{aff}"')
        print(f'      orcid: "{orcid}"{note}')

    if pdf:
        try:
            out = subprocess.run(["pdfinfo", "-url", pdf], capture_output=True, text=True).stdout
            ids = sorted(set(re.findall(r"orcid\.org/(\d{4}-\d{4}-\d{4}-\d{3}[\dX])", out)))
            print(f"  # ORCID iDs linked in the PDF: {', '.join(ids) if ids else 'none'}")
            missing = [i for i in ids if i not in used]
            if missing:
                print(f"  # In the PDF but not in the list above: {', '.join(missing)}. Find the author each one stands beside.")
        except FileNotFoundError:
            print("  # pdfinfo is not installed: could not list the iDs linked in the PDF")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
