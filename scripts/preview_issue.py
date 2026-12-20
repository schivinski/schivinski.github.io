#!/usr/bin/env python3
"""Preview one Marketing in 3 issue, drafts included, without touching the working clone or the live site.

    python3 scripts/preview_issue.py watch/issues/<file>.yml --out <folder> [--keep]

What it does:
  1. Copies the repo (without .git, _site and .quarto) to a throwaway folder.
  2. Builds the Marketing in 3 pages there WITHOUT PUBLISH=1, so an issue with `status: draft` is included.
  3. Renders that one issue page with Quarto.
  4. Opens it in a headless browser with every request to another host blocked (no analytics hit is sent), and writes
     into <folder>:  <slug>.pdf (the page as a reader sees it), <slug>-phone.png (the top of the page at 390 px)
     and <slug>-report.json. The report is also printed.

The report is a reading aid for the checks in watch/WATCH_GUIDE.md: title, kicker (number and day), evidence level,
author comment, counts of takeaways, steps, FAQ items and charts, author links in the first section and none in the
short answer, broken images, sideways scroll on a phone, JSON-LD. "dashes_on_page" quotes each en or em dash found on
the page with the words around it; a paper's title as printed may keep its dash, our own prose may not.
Exit code 1 means a hard fault (no page, broken image, sideways scroll, JSON-LD that does not parse).

Needs Quarto (bash scripts/setup-quarto.sh) and Playwright for Python with its Chromium.
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
UNSTICK = ("#quarto-header,header.headroom,.navbar,.fixed-top{position:static!important;transform:none!important}"
           "body,#quarto-content{padding-top:0!important;margin-top:0!important}"
           "h2,h3,figure,svg,.card,li{break-inside:avoid}")


def run(cmd: list[str], cwd: Path, env: dict) -> None:
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-3000:])
        raise SystemExit(f"failed: {' '.join(cmd)}")


def serve(folder: Path) -> tuple[http.server.ThreadingHTTPServer, int]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args, **kwargs):          # no request log
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("issue", help="watch/issues/<file>.yml")
    ap.add_argument("--out", required=True, help="folder for the PDF, the phone screenshot and the report")
    ap.add_argument("--keep", action="store_true", help="keep the throwaway copy and print its path")
    a = ap.parse_args()

    issue = Path(a.issue).resolve()
    d = yaml.safe_load(issue.read_text())
    slug = d["slug"]
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)

    work = Path(tempfile.mkdtemp(prefix="m3-preview-"))
    copy = work / "site"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "_site", ".quarto", "__pycache__", "out"))
    shutil.copy2(issue, copy / "watch" / "issues" / issue.name)      # the file may live outside the repo

    env = {k: v for k, v in os.environ.items() if k != "PUBLISH"}
    env["PATH"] = f"{Path.home()}/.local/bin:" + env.get("PATH", "")
    run([sys.executable, "scripts/build_watch.py"], copy, env)
    page = copy / "watch" / "posts" / slug / "index.qmd"
    if not page.exists():
        raise SystemExit(f"the builder made no page for slug '{slug}'")
    run(["quarto", "render", str(page.relative_to(copy))], copy, env)
    site = copy / "_site"
    html = site / "watch" / "posts" / slug / "index.html"
    if not html.exists():
        raise SystemExit("Quarto wrote no page")
    for folder in ("watch/images", "assets"):                       # a one-page render copies few resources
        src, dst = copy / folder, site / folder
        if src.exists():
            shutil.copytree(src, dst, dirs_exist_ok=True)

    from playwright.sync_api import sync_playwright

    srv, port = serve(site)
    url = f"http://127.0.0.1:{port}/watch/posts/{slug}/"
    names = [r.get("name", "") for r in (d.get("paper") or {}).get("researchers", [])]
    with_id = [r.get("name", "") for r in (d.get("paper") or {}).get("researchers", []) if r.get("orcid")]
    report: dict = {"file": issue.name, "status": d.get("status"),
                    "url_when_live": f"https://schivinski.com/watch/posts/{slug}/",
                    "short_answer_words": len(str(d.get("short_answer", "")).split()),
                    "description_chars": len(" ".join(str(d.get("description", "")).split()))}

    def local_only(route):
        route.continue_() if route.request.url.startswith(f"http://127.0.0.1:{port}/") else route.abort()

    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_page(viewport={"width": 1280, "height": 900})
        p.route("**/*", local_only)
        p.goto(url, wait_until="load")
        p.wait_for_timeout(600)
        p.evaluate("""async () => {
            for (const i of document.images) { i.loading = 'eager'; }
            window.scrollTo(0, document.body.scrollHeight);
            await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
            window.scrollTo(0, 0);
        }""")
        report.update(p.evaluate(
            """([names]) => {
                const q = s => document.querySelector(s);
                const t = s => q(s) ? q(s).textContent.replace(/\\s+/g, ' ').trim() : null;
                const orcid = e => e ? [...e.querySelectorAll('a[href*="orcid.org"]')].map(x => x.textContent.trim()) : null;
                const flat = e => e.textContent.replace(/\\s+/g, ' ');
                const firstWithAuthors = [...document.querySelectorAll('p')]
                    .find(e => names.length && names.every(n => flat(e).includes(n)));
                const main = q('main') || document.body;
                const dashes = [...main.innerText.matchAll(/.{0,28}[\\u2013\\u2014].{0,28}/g)].map(m => m[0].replace(/\\s+/g, ' '));
                const body = document.body.innerText;
                return {
                  h1: t('h1'),
                  kicker: t('.mw-kicker'),
                  evidence: t('.mw-ev') ? t('.mw-ev').slice(0, 80) : null,
                  author_block: t('.mw-voice') ? t('.mw-voice').slice(0, 120) : null,
                  takeaways: document.querySelectorAll('.mw-takeaways li').length,
                  how_to_steps: document.querySelectorAll('.mw-rsg-steps li').length,
                  faq_items: document.querySelectorAll('.mw-faq').length,
                  also_items: document.querySelectorAll('.mw-also-src').length,
                  charts: document.querySelectorAll('.mw-chart-svg').length,
                  first_section_names_all_authors: !!firstWithAuthors,
                  orcid_links_in_first_section: orcid(firstWithAuthors),
                  orcid_links_in_short_answer: orcid(q('.mw-answer')),
                  words: body.split(/\\s+/).length,
                  broken_images: [...document.images].filter(i => i.naturalWidth === 0).map(i => i.getAttribute('src')),
                  json_ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => {
                      try { const j = JSON.parse(s.textContent); return j['@type'] || (j['@graph'] ? 'graph' : 'ok'); } catch (e) { return 'INVALID'; } }),
                  dashes_on_page: dashes.slice(0, 8),
                };
            }""", [names]))
        p.emulate_media(media="screen")
        p.add_style_tag(content=UNSTICK)
        p.pdf(path=str(out / f"{slug}.pdf"), format="A4", print_background=True,
              margin={"top": "12mm", "bottom": "12mm", "left": "8mm", "right": "8mm"})
        m = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        m.route("**/*", local_only)
        m.goto(url, wait_until="load")
        m.wait_for_timeout(400)
        report["phone_sideways_scroll"] = m.evaluate(
            "document.documentElement.scrollWidth > document.documentElement.clientWidth")
        m.screenshot(path=str(out / f"{slug}-phone.png"), clip={"x": 0, "y": 0, "width": 390, "height": 1800})
        b.close()
    srv.shutdown()

    faults = []
    if report["broken_images"]:
        faults.append("broken image")
    if report["phone_sideways_scroll"]:
        faults.append("sideways scroll on a phone")
    if "INVALID" in report["json_ld"] or not report["json_ld"]:
        faults.append("JSON-LD missing or does not parse")
    if report["orcid_links_in_short_answer"]:
        faults.append("author link in the short answer (style log entry 9)")
    if names and not report["first_section_names_all_authors"]:
        faults.append("no paragraph names every author as written in paper.researchers")
    unlinked = [n for n in with_id if n not in (report["orcid_links_in_first_section"] or [])]
    if unlinked:
        faults.append("author with an ORCID iD is not linked in the first section (a name split over two lines "
                      "of the YAML is not linked): " + ", ".join(unlinked))
    report["faults"] = faults
    (out / f"{slug}-report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps(report, indent=1, ensure_ascii=False))
    print(f"\nPDF: {out / (slug + '.pdf')}\nPhone: {out / (slug + '-phone.png')}")
    if a.keep:
        print(f"Throwaway copy kept: {copy}")
    else:
        shutil.rmtree(work, ignore_errors=True)
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
