#!/usr/bin/env python3
"""Send one Marketing in 3 author email from the cloud, through the site's own mail service (Amazon SES).

The emails to authors (publication-day thank-you, comment invitation, "your comment is now live") are built by
author_email.py and author_invite.py. This script hands a built email to the signup function's /author route,
which sends it from hello@marketingin3.com. Nothing here needs Bruno's computer, Chrome or Gmail, and nobody
holds a password or key: the repository vouches for each email (see newsletter/lambda/handler.py).

Two steps, with a commit and push between them:

  1. python3 newsletter/author_send.py prepare --key thankyou-2026-12-14 \\
         --base newsletter/out/author-thankyou-55 --to author@uni.edu --cc none
     Reads <base>.html, .txt and .subject.txt, writes the exact request to newsletter/out/<key>.payload.json
     (never committed: newsletter/out/ is ignored) and lists its SHA-256 under <key> in newsletter/outbox.json.
     For an invitation or a live note leave --cc out: the Cc list is read from <base>.cc.txt.

     Then commit newsletter/outbox.json (only that file) and push to main.

  2. python3 newsletter/author_send.py post --key thankyou-2026-12-14
     Posts the request. GitHub can take a few minutes to show a new push, so "not listed yet" is retried
     (--wait seconds, default 600). Prints "sent", "already_sent" or what went wrong. Exit code 0 only when the
     email has gone out (now or earlier).

Rules kept here:
  * the list in the repository holds hashes only; an address never goes into the repository or a log;
  * a key is sent once, ever. To send again on purpose, use a new key (for example thankyou-2026-12-14-b);
  * every email is blind-copied to hello@marketingin3.com, so a copy reaches Bruno's mailbox (--no-bcc to skip).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "newsletter" / "out"
OUTBOX = ROOT / "newsletter" / "outbox.json"
RECORD_BCC = "hello@marketingin3.com"
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")
EMAIL_RE = re.compile(r"^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$")
KEEP_DAYS = 120


def endpoint() -> str:
    """The signup function's address, from watch/newsletter.yml (no YAML library needed)."""
    for line in (ROOT / "watch" / "newsletter.yml").read_text(encoding="utf-8").splitlines():
        m = re.match(r'^\s*endpoint:\s*"?([^"#\s]+)"?', line)
        if m:
            return m.group(1).rstrip("/") + "/author"
    raise SystemExit("no endpoint in watch/newsletter.yml")


def split(value: str | None) -> list[str]:
    if not value or value.strip().lower() == "none":
        return []
    out = [a.strip() for a in re.split(r"[,;\s]+", value) if a.strip()]
    bad = [a for a in out if not EMAIL_RE.match(a)]
    if bad:
        raise SystemExit(f"{len(bad)} address(es) are not plain email addresses")
    return out


def load_outbox() -> dict:
    if OUTBOX.exists():
        return json.loads(OUTBOX.read_text(encoding="utf-8"))
    return {"about": "", "allow": []}


def prepare(a) -> int:
    if not KEY_RE.match(a.key):
        raise SystemExit("key: lower-case letters, digits and hyphens, 3 to 64 characters")
    base = Path(a.base)
    parts = {ext: Path(f"{base}.{ext}") for ext in ("html", "txt", "subject.txt", "cc.txt")}
    for ext in ("html", "txt", "subject.txt"):
        if not parts[ext].exists():
            raise SystemExit(f"missing {parts[ext]} (run author_email.py or author_invite.py first)")
    to = split(a.to)
    if not to:
        raise SystemExit("--to is required")
    if a.cc is not None:
        cc = split(a.cc)
    elif parts["cc.txt"].exists():
        cc = split(parts["cc.txt"].read_text(encoding="utf-8"))
    else:
        raise SystemExit("--cc is required for this email (addresses, or none)")
    bcc = [] if a.no_bcc else [RECORD_BCC]
    cc = [c for c in cc if c.lower() not in {t.lower() for t in to}]
    bcc = [b for b in bcc if b.lower() not in {x.lower() for x in to + cc}]
    payload = {"key": a.key, "to": to, "cc": cc, "bcc": bcc,
               "subject": parts["subject.txt"].read_text(encoding="utf-8").strip(),
               "html": parts["html"].read_text(encoding="utf-8"),
               "text": parts["txt"].read_text(encoding="utf-8"),
               "nonce": secrets.token_hex(16)}
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    digest = hashlib.sha256(body).hexdigest()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{a.key}.payload.json").write_bytes(body)

    box = load_outbox()
    today = dt.date.today()
    keep = []
    for e in box.get("allow", []):
        try:
            old = (today - dt.date.fromisoformat(e.get("added", ""))).days > KEEP_DAYS
        except ValueError:
            old = False
        if e.get("key") != a.key and not old:
            keep.append(e)
    keep.append({"key": a.key, "sha256": digest, "added": today.isoformat()})
    box["about"] = ("Author emails the repository vouches for (newsletter/author_send.py). Hashes only: "
                    "no address or email text is ever listed here.")
    box["allow"] = keep
    OUTBOX.write_text(json.dumps(box, indent=1) + "\n", encoding="utf-8")
    print(f"prepared {a.key}: to {len(to)}, cc {len(cc)}, bcc {len(bcc)}, {len(body)} bytes, sha256 {digest[:12]}...")
    print("next: commit newsletter/outbox.json (only that file), push to main, then run: "
          f"python3 newsletter/author_send.py post --key {a.key}")
    return 0


def post_once(url: str, body: bytes) -> tuple[int, dict]:
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "marketing-in-3-author"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8") or "{}")
        except ValueError:
            return e.code, {}
    except (urllib.error.URLError, TimeoutError):
        # Some sandboxes only let curl through their proxy.
        p = subprocess.run(["curl", "-sS", "-m", "30", "-o", "-", "-w", "\n%{http_code}", "-X", "POST",
                            "-H", "Content-Type: application/json", "--data-binary", "@-", url],
                           input=body, capture_output=True)
        text, _, code = p.stdout.decode("utf-8", "replace").rpartition("\n")
        try:
            return int(code or 0), json.loads(text or "{}")
        except ValueError:
            return int(code or 0) if code.isdigit() else 0, {}


def post(a) -> int:
    f = OUT / f"{a.key}.payload.json"
    if not f.exists():
        raise SystemExit(f"missing {f}: run prepare first (and push newsletter/outbox.json)")
    body = f.read_bytes()
    listed = {e.get("key"): e.get("sha256") for e in load_outbox().get("allow", [])}
    if listed.get(a.key) != hashlib.sha256(body).hexdigest():
        raise SystemExit("newsletter/outbox.json does not list this request: run prepare again, commit and push")
    url, deadline = endpoint(), time.time() + a.wait
    while True:
        code, r = post_once(url, body)
        status = r.get("status", "")
        if code == 200 and status in ("sent", "already_sent"):
            print(f"{a.key}: {status}")
            return 0
        if status in ("not_listed", "in_progress", "outbox_unavailable") and time.time() < deadline:
            print(f"{a.key}: {status}, trying again in 45 s", flush=True)
            time.sleep(45)
            continue
        if code == 404:
            print(f"{a.key}: the mail function does not know /author yet (not deployed)")
            return 3
        print(f"{a.key}: not sent (HTTP {code}, {status or 'no answer'}{', ' + r['code'] if r.get('code') else ''})")
        return 2 if status == "not_listed" else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--key", required=True)
    p.add_argument("--base", required=True, help="path of the built email without its extension")
    p.add_argument("--to", required=True)
    p.add_argument("--cc", default=None, help='addresses, or "none"; left out, <base>.cc.txt is used')
    p.add_argument("--no-bcc", action="store_true")
    p.set_defaults(fn=prepare)
    q = sub.add_parser("post")
    q.add_argument("--key", required=True)
    q.add_argument("--wait", type=int, default=600)
    q.set_defaults(fn=post)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
