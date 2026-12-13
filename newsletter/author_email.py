#!/usr/bin/env python3
"""Author thank-you email for a published Marketing in 3 issue, in the same design as the subscriber email.

  python newsletter/author_email.py --date 2026-12-17 --salutation "Professor Yuan" --cc "a@uni.edu, b@uni.edu" [--out DIR]
  python newsletter/author_email.py --issue 50 --salutation "Professor Moorhouse" --cc none

--date is the issue's own date (week_of) and is the safe way to name the issue: from 2027 the issue numbers restart at 1
each year, so --issue alone takes the newest issue with that number. An issue that is not live is refused.

--cc is required and lists the co-authors being copied (or "none"). Bruno, 2 Nov 2026: when co-authors are copied, the
greeting addresses them too, "Dear Professor Yuan and colleagues,"; with nobody copied it stays "Dear Professor Yuan,".

Writes author-thankyou-<issue>.html and .txt (plus subject.txt) to DIR (default newsletter/out/). The text of the
message is the agreed template (project doc claude/mkt3-author-thankyou-template.md); the look (navy header bar with
the Marketing in 3 wordmark, issue hero, serif title, amber button, cream footer) is that of newsletter/send_issue.py,
so authors and subscribers get the same kind of email.

Sending (revised 2 Nov 2026): the Gmail connector's create_draft/send_message rewrite the HTML (every link wrapped in a
google.com/url redirect, the hero image dropped, the red, amber and cream backgrounds stripped), so never send the
connector's HTML as is. Create the draft with the connector for the addresses and subject, open it in Claude in Chrome,
then run the generated author-thankyou-<issue>.paste.js with the javascript tool: it pastes this exact HTML into the
Gmail editor (a paste event, because Gmail blocks innerHTML). Wait for "Draft saved", check the saved draft with
get_draft (links go to schivinski.com, one image, red wordmark present), switch From to hello@marketingin3.com, check
the To and Cc chips, send.
"""
from __future__ import annotations

import argparse
import sys
from urllib.parse import quote
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "newsletter"))
from build_watch import author_comments, dateline, esc, plain, researchers  # noqa: E402
from send_issue import AMBER, AMBER_TEXT, INK, MUTED, PAPER, RULE, SANS, SERIF, SITE  # noqa: E402

OUT = ROOT / "newsletter" / "out"


def load_issue(n: int | None, date: str | None = None, allow_draft: bool = False) -> dict:
    """Find the issue by its own date (--date, the file's week_of) or by its number (--issue). From 2027 the numbers
    restart at 1 each year, so a number alone can match two issues: the date settles it, and with a number alone the
    newest issue with that number is taken (14 Dec 2026). An issue that is not live is refused unless allow_draft."""
    hits = []
    for f in sorted((ROOT / "watch" / "issues").glob("*.yml")):
        d = yaml.safe_load(f.read_text(encoding="utf-8"))
        if d.get("issue") is None:   # look-back issues (series:) and special issues have no issue number
            continue
        if date and str(d.get("week_of")) != date:
            continue
        if n is not None and int(d["issue"]) != n:
            continue
        hits.append(d)
    if not hits:
        raise SystemExit(f"issue not found (issue {n}, date {date})")
    d = max(hits, key=lambda x: str(x["week_of"]))
    if d.get("status") != "live" and not allow_draft:
        raise SystemExit(f"issue {d['issue']} ({d['week_of']}) is not live yet (status: {d.get('status')}); "
                         "the thank-you goes out only after the issue is published")
    return d


def greeting(salutation: str, cc: list[str]) -> str:
    """'Professor Yuan' -> 'Professor Yuan and colleagues' when co-authors are copied (Bruno, 2 Nov 2026)."""
    s = salutation.strip().removeprefix("Dear ").rstrip(",").strip()
    if cc and "colleagues" not in s:
        s += " and colleagues"
    return s


def share_kit(d: dict) -> dict:
    """LinkedIn share prompt for the authors (Bruno, 25 Nov 2026): a tracked link, a one-click LinkedIn share and a short
    suggested post in the author's voice that quotes their own comment when they sent one."""
    n, paper = d["issue"], d["paper"]
    link = f"{SITE}/watch/posts/{d['slug']}/?utm_source=linkedin&utm_medium=social&utm_campaign=author-issue-{n}"
    cs = author_comments(d)
    whose = "Our" if len(researchers(paper) or paper.get("authors", [])) > 1 else "My"
    post = (f"{whose} article \u201c{plain(paper['title'])}\u201d ({plain(paper['journal'])}) is featured in Marketing in 3, "
            "a plain-English series on new marketing research.")
    if cs:
        post += f" My one takeaway for marketers: \u201c{plain(cs[0]['text'])}\u201d"
    post += " Read the summary here:"   # the LinkedIn button attaches the tracked link as a preview card below the text
    return {"link": link, "post": post, "commented": bool(cs),
            "share": "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(link, safe="")}


def build(d: dict, salutation: str) -> tuple[str, str, str]:
    e = esc
    n = d["issue"]
    paper = d["paper"]
    title, journal = paper["title"], paper["journal"]
    url = f"{SITE}/watch/posts/{d['slug']}/"
    link = f"{url}?utm_source=marketing-in-3&utm_medium=email&utm_campaign=author-issue-{n}"
    img = d["image"]
    when = dateline(d)
    subject = "Your article is now featured in Marketing in 3"
    para = f"font-family:{SANS};font-size:16px;line-height:1.6;color:#2a3246;"
    kit = share_kit(d)
    lead = ("Your comment is in the issue, next to your name. Thank you for adding it. " if kit["commented"] else "")
    ask = ("If you would like to share the issue with your network, the button below opens a LinkedIn post with the link "
           "already in it. You are welcome to use or change this text:")
    share_text = (f"{lead}If you would like to share the issue with your network, this link opens a LinkedIn post with the "
                  f"link already in it: {kit['share']}\nYou are welcome to use or change this text:\n{kit['post']}\n"
                  "If you tag me, I will happily reshare it.\n\n")
    share_html = f"""<tr><td class="px" style="padding:0 32px 6px;">
  <p style="margin:0 0 12px;{para}">{e(lead)}{e(ask)}</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f6f4ef;border:1px solid {RULE};border-radius:6px;margin:0 0 14px;"><tr><td style="padding:14px 18px;{para}font-size:15px;font-style:italic;">{e(kit['post'])}</td></tr></table>
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 10px;"><tr><td style="border-radius:999px;background:#0a66c2;">
  <a href="{e(kit['share'])}" style="display:inline-block;padding:12px 24px;font-family:{SANS};font-size:15px;font-weight:700;color:#ffffff;text-decoration:none;border-radius:999px;">Share on LinkedIn</a>
  </td></tr></table>
  <p style="margin:0 0 18px;{para}font-size:14px;color:{MUTED};">If you tag me, I will happily reshare it.</p>
</td></tr>
<tr><td class="px" style="padding:0 32px 6px;">"""

    text = (
        f"Dear {salutation},\n\n"
        "I hope you are well.\n"
        f"I am pleased to let you know that your article, \"{title}\", published in {journal}, is now featured "
        "in Marketing in 3:\n"
        f"{link}\n\n"
        "This is a fantastic piece of research, and I really enjoyed preparing the post. I hope you like it.\n"
        "In case you are new to Marketing in 3, each issue credits the authors by name with links to their ORCID "
        "profiles, and cites the original article with its DOI, so all the credit goes to you.\n\n"
        + share_text +
        "Thank you and your research team for your engagement in advancing marketing knowledge, and "
        "congratulations on the fascinating publication.\n\n"
        "Kind regards,\nBruno Schivinski\nAssociate Professor in Marketing\nGdansk University of Technology\nPoland\n\n"
        "--\n"
        f"You are getting this one-off note because your article is featured in issue {n} of Marketing in 3. "
        "Reply to this email to reach me.\n"
        "Marketing in 3 by Bruno Schivinski · schivinski.com\n"
    )

    html = f"""<!doctype html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light"><title>{e(subject)}</title>
<style>a{{color:{INK};}} @media (max-width:620px){{.px{{padding-left:20px!important;padding-right:20px!important;}} .h1{{font-size:22px!important;}} .hd{{display:block!important;width:100%!important;text-align:left!important;}} .hk{{padding-top:4px!important;}}}}</style>
</head>
<body style="margin:0;padding:0;background:{PAPER};-webkit-text-size-adjust:100%;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{PAPER};"><tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-radius:10px;overflow:hidden;">
<tr><td class="px" bgcolor="{INK}" style="background:{INK};padding:18px 32px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
  <td class="hd" style="white-space:nowrap;"><a href="{e(SITE)}/watch/?utm_source=marketing-in-3&amp;utm_medium=email&amp;utm_campaign=author" style="display:inline-block;background:#d71920;color:#ffffff;font-family:{SANS};font-size:18px;font-weight:700;line-height:1;text-decoration:none;padding:9px 14px;">Marketing in 3</a></td>
  <td class="hd hk" align="right" style="font-family:{SANS};font-size:12px;color:#c9cfdb;">Issue {n} · {e(when)}</td></tr></table>
</td></tr>
<tr><td><a href="{e(link)}"><img src="{SITE}/watch/images/{e(img['og'])}" width="600" alt="{e(img['alt'])}" style="display:block;width:100%;max-width:600px;height:auto;border:0;"></a></td></tr>
<tr><td class="px" style="padding:28px 32px 4px;">
  <h1 class="h1" style="margin:0 0 18px;font-family:{SERIF};font-size:26px;line-height:1.22;font-weight:600;color:{INK};">Your article is now featured in Marketing in 3</h1>
  <p style="margin:0 0 14px;{para}">Dear {e(salutation)},</p>
  <p style="margin:0 0 14px;{para}">I hope you are well. I am pleased to let you know that your article, &ldquo;{e(title)}&rdquo;, published in <em>{e(journal)}</em>, is now featured in Marketing in 3.</p>
</td></tr>
<tr><td class="px" align="left" style="padding:6px 32px 26px;">
  <table role="presentation" cellpadding="0" cellspacing="0"><tr><td style="border-radius:999px;background:{AMBER};">
  <a href="{e(link)}" style="display:inline-block;padding:14px 28px;font-family:{SANS};font-size:16px;font-weight:700;color:{INK};text-decoration:none;border-radius:999px;">Read the issue &rarr;</a>
  </td></tr></table>
</td></tr>
<tr><td class="px" style="padding:0 32px 6px;">
  <p style="margin:0 0 14px;{para}">This is a fantastic piece of research, and I really enjoyed preparing the post. I hope you like it.</p>
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fbf3e2;border-left:4px solid {AMBER};margin:0 0 16px;"><tr><td style="padding:14px 18px;{para}font-size:15px;">In case you are new to Marketing in 3: each issue credits the authors by name with links to their ORCID profiles, and cites the original article with its DOI, so all the credit goes to you.</td></tr></table>
</td></tr>
{share_html}
  <p style="margin:0 0 20px;{para}">Thank you and your research team for your engagement in advancing marketing knowledge, and congratulations on the fascinating publication.</p>
  <p style="margin:0 0 26px;{para}">Kind regards,<br><strong style="font-family:{SERIF};font-size:17px;color:{INK};">Bruno Schivinski</strong><br><span style="font-size:14px;color:{MUTED};">Associate Professor in Marketing<br>Gdansk University of Technology, Poland</span></p>
</td></tr>
<tr><td class="px" style="background:{PAPER};padding:22px 32px 26px;font-family:{SANS};font-size:13px;line-height:1.6;color:{MUTED};">
  You are getting this one-off note because your article is featured in issue {n} of Marketing in 3. Reply to this email to reach me.<br>
  <a href="{e(SITE)}/watch/?utm_source=marketing-in-3&amp;utm_medium=email&amp;utm_campaign=author" style="color:{MUTED};">All issues</a><br>
  Marketing in 3 by Bruno Schivinski · <a href="{e(SITE)}/" style="color:{MUTED};">schivinski.com</a>
</td></tr>
</table></td></tr></table></body></html>
"""
    return subject, text, html


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue", type=int, help="issue number (from 2027 the numbers restart each year: prefer --date)")
    ap.add_argument("--date", help="the issue's own date, YYYY-MM-DD (its week_of); settles which year's issue is meant")
    ap.add_argument("--allow-draft", action="store_true", help="build for an issue that is not live yet (previews only)")
    ap.add_argument("--salutation", required=True, help='corresponding author, e.g. "Professor Yuan"')
    ap.add_argument("--cc", required=True,
                    help='co-author addresses being copied, comma-separated, or "none"; any Cc adds "and colleagues"')
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    cc = [x.strip() for x in a.cc.split(",") if x.strip() and x.strip().lower() != "none"]
    if a.issue is None and not a.date:
        raise SystemExit("give --date YYYY-MM-DD (preferred) or --issue N")
    d = load_issue(a.issue, a.date, a.allow_draft)
    a.issue = int(d["issue"])
    print(f"issue {a.issue} · {d['week_of']} · {d['slug']}")
    salutation = greeting(a.salutation, cc)
    subject, text, html = build(d, salutation)
    print(f"greeting: Dear {salutation},  (Cc: {', '.join(cc) or 'none'})")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"author-thankyou-{a.issue}.html").write_text(html, encoding="utf-8")
    (out / f"author-thankyou-{a.issue}.txt").write_text(text, encoding="utf-8")
    (out / f"author-thankyou-{a.issue}.subject.txt").write_text(subject, encoding="utf-8")
    (out / f"author-thankyou-{a.issue}.paste.js").write_text(paste_js(html), encoding="utf-8")
    print(f"wrote {out}/author-thankyou-{a.issue}.[html|txt|subject.txt|paste.js]")


def paste_js(html: str) -> str:
    """JavaScript for Claude in Chrome: paste the email HTML into the open Gmail compose window and report what Gmail kept."""
    import json
    import re
    body = re.search(r"<body[^>]*>(.*)</body>", html, re.S).group(1).strip()
    inner = f'<div style="margin:0;padding:0;background:{PAPER};">{body}</div>'
    return (
        "const ed=document.querySelector('div[contenteditable=\"true\"][role=\"textbox\"][aria-label=\"Message Body\"]');"
        " ed.focus(); const sel=window.getSelection(); const r=document.createRange(); r.selectNodeContents(ed);"
        " sel.removeAllRanges(); sel.addRange(r); const dt=new DataTransfer();"
        f" dt.setData('text/html',{json.dumps(inner)}); dt.setData('text/plain','x');"
        " ed.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}));"
        " await new Promise(r=>setTimeout(r,800));"
        " ({imgs:ed.querySelectorAll('img').length,"
        " hosts:[...ed.querySelectorAll('a')].map(a=>{try{return new URL(a.href).hostname}catch(e){return '?'}}),"
        " red:!!ed.querySelector('[style*=\"215, 25, 32\"],[style*=\"d71920\"]'),"
        " signature:ed.innerText.includes('Pozdrawiam')})\n"
    )


if __name__ == "__main__":
    main()
