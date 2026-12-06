#!/usr/bin/env python3
"""Build the dedicated service pages (mentoring/<slug>.qmd) from data/mentoring_services.yml.

Each page: breadcrumb, hero with an "at a glance" card, who it is for, what the work covers, how it runs, what you
take away, price, evidence, FAQ, request form with the service preselected, and links to the other services.
JSON-LD: Service with offers, FAQPage and BreadcrumbList. Styles are the mentoring page's (.mt-*) plus .sv-*.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

import build_mentoring as bm
from build_mentoring import SITE, esc, icon

ROOT = Path(__file__).resolve().parent.parent
OTHER = {  # related services shown at the foot of each page
    "sem-mentoring": [("Expert Review", "Reviewer-level feedback on a manuscript, proposal or grant.", "file-search", "/mentoring/expert-review.html"),
                      ("Research Clinic", "One hour on one problem, at any stage of your research.", "message-circle-question", "/mentoring.html#plan-clinic"),
                      ("Research Mentorship", "Ongoing guidance for a publication record and a research career.", "compass", "/mentoring.html#plan-mentorship")],
    "expert-review": [("Methods & SEM Mentoring", "One-to-one help with CFA, SEM and scale validation.", "network", "/mentoring/sem-mentoring.html"),
                      ("Research Clinic", "One hour on one problem, at any stage of your research.", "message-circle-question", "/mentoring.html#plan-clinic"),
                      ("Research Mentorship", "Ongoing guidance for a publication record and a research career.", "compass", "/mentoring.html#plan-mentorship")],
}


def li_check(items) -> str:
    return "".join(f"<li>{icon('check', 'mt-tick')}<span>{esc(i)}</span></li>" for i in items)


def hero(p: dict) -> str:
    glance = "".join(f'<li><span class="mt-plan-icon mt-inv">{icon(g["icon"])}</span><div><span class="sv-k">{esc(g["label"])}</span>'
                     f'<span class="sv-v">{esc(g["value"])}</span></div></li>' for g in p["glance"])
    return (f'<section class="sv-hero"><div class="sv-hero-text"><p class="sv-eyebrow">{esc(p["eyebrow"])}</p>'
            f'<p class="mt-intro">{esc(p["lede"].strip())}</p>'
            f'<div class="mt-ctas"><a class="mt-btn mt-btn-primary" href="#request">{esc(p["cta"])}</a>'
            '<a class="mt-btn mt-btn-ghost" href="#request" data-service="intro">Book a free 15-minute intro call</a></div></div>'
            f'<div class="sv-glance"><h2>{esc(p["glance_title"])}</h2><ul>{glance}</ul></div></section>')


def fit(p: dict) -> str:
    return (f'<section class="sv-fit"><h2>{esc(p["fit_title"])}</h2><div class="sv-fit-grid">'
            f'<div class="sv-yes"><h3>{esc(p["fit_yes_title"])}</h3><ul class="mt-incl">{li_check(p["fit_yes"])}</ul></div>'
            f'<div class="sv-no"><span class="mt-plan-icon mt-soft">{icon("pen-off")}</span><h3>{esc(p["fit_no_title"])}</h3>'
            f'<p>{esc(p["fit_no"].strip())}</p></div></div></section>')


def work(p: dict) -> str:
    cards = "".join(f'<li><span class="mt-plan-icon mt-soft">{icon(w["icon"])}</span><h3>{esc(w["title"])}</h3><p>{esc(w["text"])}</p></li>'
                    for w in p["work"])
    return f'<section class="sv-work"><h2>{esc(p["work_title"])}</h2><ul class="sv-cards" style="--cols:{3 if len(p["work"]) % 3 == 0 else 2}">{cards}</ul></section>'


def docs(p: dict) -> str:
    cards = "".join(f'<li><h3>{esc(x["label"])}</h3><p class="mt-price"><span class="mt-amount">{esc(x["amount"])}</span>'
                    + (f'<span class="mt-unit">{esc(x["unit"])}</span>' if x.get("unit") else "")
                    + f'</p><p>{esc(x["text"])}</p><a class="mt-btn mt-btn-ghost" href="#request" data-service="{esc(p["service"])}">Request this review</a></li>'
                    for x in p["docs"])
    notes = "".join(f"<li>{esc(n)}</li>" for n in p["price_notes"])
    return (f'<section class="sv-docs"><h2>{esc(p["docs_title"])}</h2><ul class="sv-cards sv-docs-grid" style="--cols:4">{cards}</ul>'
            f'<ul class="sv-notes">{notes}</ul></section>')


def run(p: dict) -> str:
    steps = "".join(f'<li><span class="sv-step-n">{esc(s["n"])}</span><div><h3>{esc(s["title"])}</h3><p>{esc(s["text"])}</p></div></li>'
                    for s in p["run"])
    return (f'<section class="sv-run"><h2>{esc(p["run_title"])}</h2><p class="mt-lede">{esc(p["run_note"])}</p>'
            f'<ol class="sv-steps">{steps}</ol></section>')


def keep(p: dict) -> str:
    return (f'<section class="sv-keep"><span class="mt-plan-icon mt-inv">{icon("handshake")}</span><div><h2>{esc(p["keep_title"])}</h2>'
            f'<ul class="mt-incl">{li_check(p["keep"])}</ul></div></section>')


def price(p: dict) -> str:
    cards = "".join(f'<li><h3>{esc(x["label"])}</h3><p class="mt-price"><span class="mt-amount">{esc(x["amount"])}</span>'
                    f'<span class="mt-unit">{esc(x["unit"])}</span></p><p>{esc(x["text"])}</p>'
                    f'<a class="mt-btn mt-btn-ghost" href="#request" data-service="{esc(p["service"])}">{esc(p["cta"])}</a></li>'
                    for x in p["prices"])
    notes = "".join(f"<li>{esc(n)}</li>" for n in p["price_notes"])
    inst = ""
    if p.get("inst_text"):
        inst = (f'<div class="sv-inst"><p>{esc(p["inst_text"])}</p>'
                f'<a class="mt-btn mt-btn-amber" href="{esc(p["inst_link"]["href"])}">{esc(p["inst_link"]["text"])}</a></div>')
    return (f'<section class="sv-price"><h2>{esc(p["price_title"])}</h2><ul class="sv-cards sv-price-grid" style="--cols:2">{cards}</ul>'
            f'<ul class="sv-notes">{notes}</ul>{inst}</section>')


def proof(p: dict) -> str:
    if not p.get("proof"):
        return ""
    cards = "".join(f'<li><a href="{esc(x["href"])}"><h3>{esc(x["title"])}</h3><p>{esc(x["text"])}</p>'
                    f'<span class="sv-more">Open the files {icon("send", "mt-ico")}</span></a></li>' for x in p["proof"])
    return (f'<section class="sv-proof"><h2>{esc(p["proof_title"])}</h2><p class="mt-lede">{esc(p["proof_text"].strip())}</p>'
            f'<ul class="sv-cards" style="--cols:3">{cards}</ul></section>')


def creds(p: dict, d: dict) -> str:
    if not p.get("credentials"):
        return ""
    chosen = [c for c in d["credentials"] if c["icon"] in p["credentials"]]
    return '<section class="sv-creds"><ul class="mt-creds">' + "".join(
        f'<li>{icon(c["icon"])}<span>{esc(c["text"])}</span></li>' for c in chosen) + "</ul></section>"


def faq(p: dict) -> str:
    return ('<section class="mt-faq"><h2>Questions</h2>' + "".join(
        f'<details><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>' for f in p["faq"]) + "</section>")


def related(p: dict) -> str:
    cards = "".join(f'<li><a href="{esc(h)}"><span class="mt-plan-icon mt-soft">{icon(ic)}</span><div><h3>{esc(t)}</h3><p>{esc(x)}</p></div></a></li>'
                    for t, x, ic, h in OTHER[p["slug"]])
    return (f'<section class="sv-related"><h2>Other ways I can help</h2><ul class="sv-cards" style="--cols:3">{cards}</ul>'
            '<p><a href="/mentoring.html">See all mentoring services and prices</a></p></section>')


def jsonld(p: dict, d: dict) -> str:
    url = f"{SITE}/mentoring/{p['slug']}.html"
    person = {"@type": "Person", "@id": f"{SITE}/#person", "name": "Bruno Schivinski", "url": f"{SITE}/",
              "jobTitle": "Associate Professor of Marketing"}
    if p.get("docs"):
        offers = []
        for x, plan_d in zip(p["docs"], [t for t in next(q for q in d["plans"] if q["id"] == "review")["tiers"]]):
            offers.append({"@type": "Offer", "name": x["label"], "description": x["text"],
                           "priceSpecification": {"@type": "PriceSpecification", "minPrice": plan_d["min"], "maxPrice": plan_d["max"], "priceCurrency": "EUR"}})
    else:
        ind = next(t for q in d["plans"] if q["id"] == "sem" for t in q["tabs"] if t["id"] == "ind")
        offers = [{"@type": "Offer", "name": p["title"], "description": p["description"],
                   "priceSpecification": {"@type": "PriceSpecification", "minPrice": ind["min"], "maxPrice": ind["max"],
                                          "priceCurrency": "EUR", "unitText": ind["unit"]}}]
    graph = [
        {"@type": "Service", "@id": f"{url}#service", "name": p["title"], "url": url, "description": p["description"],
         "provider": person, "areaServed": "Worldwide", "serviceType": p["crumb"],
         "availableChannel": {"@type": "ServiceChannel", "serviceUrl": f"{url}#request"}, "offers": offers},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in p["faq"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Mentoring", "item": f"{SITE}/mentoring.html"},
            {"@type": "ListItem", "position": 3, "name": p["crumb"], "item": url}]},
    ]
    return f'    <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>\n'


def build(p: dict, d: dict, base: dict) -> str:
    crumbs = (f'<nav class="sv-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">›</span>'
              f'<a href="/mentoring.html">Mentoring</a><span aria-hidden="true">›</span><span aria-current="page">{esc(p["crumb"])}</span></nav>')
    order = [hero(p), fit(p), work(p)]
    order += [docs(p)] if p.get("docs") else []
    order += [run(p), keep(p)]
    order += [price(p)] if p.get("prices") else []
    order += [proof(p), creds(p, base), faq(p), bm.form(base, default=p["service"]), related(p)]
    body = f'<div class="mt-wrap sv-wrap">{crumbs}{"".join(x for x in order if x)}</div>{bm.SCRIPT}'
    fm = {"title": p["title"], "subtitle": p["subtitle"], "description": p["description"], "page-layout": "full",
          "body-classes": "mentoring-page sv-page"}
    return ("---\n" + yaml.safe_dump(fm, allow_unicode=True, sort_keys=False, width=1000)
            + "include-in-header:\n  text: |\n" + jsonld(p, base)
            + f'    <link rel="canonical" href="{SITE}/mentoring/{p["slug"]}.html">\n---\n\n'
            + "<!-- GENERATED from data/mentoring_services.yml by scripts/build_mentoring_services.py. Edit the data file. -->\n\n"
            + "```{=html}\n" + body + "\n```\n")


def main() -> None:
    base = yaml.safe_load((ROOT / "data" / "mentoring.yml").read_text())
    pages = yaml.safe_load((ROOT / "data" / "mentoring_services.yml").read_text())["pages"]
    (ROOT / "mentoring").mkdir(exist_ok=True)
    for p in pages:
        (ROOT / "mentoring" / f"{p['slug']}.qmd").write_text(build(p, base, base))
    print(f"Mentoring service pages: {len(pages)}")


if __name__ == "__main__":
    main()
