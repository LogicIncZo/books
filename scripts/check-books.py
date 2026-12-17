#!/usr/bin/env python3
"""Quality gate for the Books repo.

Usage:
  python3 scripts/check-books.py            # source checks + link check
  python3 scripts/check-books.py --skip-links
  python3 scripts/check-books.py --live     # verify the deployed library URLs (after deploy)

Exit code 1 on any error. Warnings are printed but do not fail.
"""
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import booklib

WORD_TARGET = 2000
WORD_WARN = 1500
URL_TIMEOUT = 12
URL_WORKERS = 8
UA = "Mozilla/5.0 (compatible; CashlessConsumerBooksLinkCheck/1.0)"

errors = []
warnings = []


def error(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def gated(meta):
    """Books past editorial gates must meet the strict checks."""
    return meta.get("status") == "published" or meta.get("editorial_status") == "editorial-complete"


def check_metadata(slug, meta):
    for field in ("title", "description", "status", "editorial_status"):
        if not meta.get(field):
            error(f"{slug}: metadata.yaml missing required field '{field}'")
    for field in ("edition", "updated"):
        if not meta.get(field):
            warn(f"{slug}: metadata.yaml missing '{field}' (defaults used)")
    if meta.get("status") not in ("draft", "published"):
        error(f"{slug}: status must be 'draft' or 'published', got {meta.get('status')!r}")
    valid_ed = {
        "pre-editorial", "fact-check", "reader-review", "copy-edit",
        "blind-review", "editorial-complete", "published",
    }
    if meta.get("editorial_status") and meta.get("editorial_status") not in valid_ed:
        error(f"{slug}: unknown editorial_status {meta.get('editorial_status')!r}")


def check_chapters(slug, book_dir, meta):
    manuscript = os.path.join(book_dir, "manuscript")
    idx_file = os.path.join(book_dir, "chapter-index.yml")
    if not os.path.isdir(manuscript):
        if os.path.isfile(os.path.join(book_dir, "manuscript.md")):
            return  # monolithic manuscript: structure checks are not applicable
        error(f"{slug}: no manuscript/ directory or manuscript.md")
        return

    import yaml

    listed = set()
    if os.path.isfile(idx_file):
        idx = yaml.safe_load(open(idx_file)) or {}
        for part in idx.get("parts", []) or []:
            for ch in part.get("chapters", []) or []:
                f = ch.get("file")
                if f:
                    listed.add(f)
                    if not os.path.isfile(os.path.join(book_dir, f)):
                        error(f"{slug}: chapter-index.yml lists missing file {f}")
            for f in part.get("files", []) or []:
                listed.add(f)
                if not os.path.isfile(os.path.join(book_dir, f)):
                    error(f"{slug}: chapter-index.yml lists missing file {f}")
    else:
        error(f"{slug}: chapter-index.yml missing")

    on_disk = {
        os.path.relpath(p, book_dir)
        for p in glob.glob(os.path.join(manuscript, "ch*.md"))
    }
    for f in sorted(on_disk - listed):
        error(f"{slug}: {f} exists on disk but is not listed in chapter-index.yml")

    strict = gated(meta)
    below = []
    for rel in sorted(on_disk):
        path = os.path.join(book_dir, rel)
        text = open(path, errors="ignore").read()
        low = text.lower()
        has_plain = ("in plain language" in low) or ("what this chapter means in simple words" in low)
        has_assess = ("what works well" in low) and ("what's wrong or missing" in low)
        if not has_plain:
            error(f"{slug}: {rel} missing plain-language summary (In plain language / What this chapter means in simple words)")
        if not has_assess:
            error(f"{slug}: {rel} missing balanced assessment (What Works Well / What's Wrong or Missing)")
        words = len(text.split())
        if words < WORD_TARGET:
            below.append((rel, words))

    if below:
        total = len(below)
        under_warn = [b for b in below if b[1] < WORD_WARN]
        summary = ", ".join(f"{r}={w}" for r, w in below)
        if strict:
            error(f"{slug}: {total} chapter(s) under {WORD_TARGET}-word floor: {summary}")
        else:
            warn(f"{slug}: {total} chapter(s) under {WORD_TARGET}-word target ({len(under_warn)} under {WORD_WARN}): {summary}")


def check_year(slug, meta):
    years = []
    for field in ("title", "subtitle"):
        for m in re.findall(r"(?<!\d)(19\d{2}|20\d{2})(?!\d)", str(meta.get(field, ""))):
            years.append(int(m))
    if not years:
        return
    latest = max(years)
    current = date.today().year
    if latest < current:
        msg = f"{slug}: title/subtitle year {latest} is older than current year {current}"
        if gated(meta):
            error(msg)
        else:
            warn(msg)


def check_books_json(base):
    path = os.path.join("docs", "books.json")
    if not os.path.isfile(path):
        warn("docs/books.json not found; skipping URL validation")
        return
    base_host = urllib.parse.urlparse(base).netloc
    try:
        books = json.load(open(path))
    except Exception as exc:
        error(f"docs/books.json is not valid JSON: {exc}")
        return
    urls = []
    for b in books:
        slug = b.get("slug", "?")
        page = b.get("page_url", "")
        if urllib.parse.urlparse(page).netloc != base_host:
            error(f"books.json: {slug} page_url host is not {base_host}: {page}")
        else:
            local = os.path.join("docs", urllib.parse.urlparse(page).path.lstrip("/"), "index.html")
            if not os.path.isfile(local):
                error(f"books.json: {slug} page_url has no built page at {local}")
        for fmt in b.get("formats", []):
            u = fmt.get("url", "")
            urls.append(u)
            parsed = urllib.parse.urlparse(u)
            if parsed.netloc != base_host:
                error(f"books.json: {slug} {fmt.get('label')} URL host is not {base_host}: {u}")
                continue
            rel = parsed.path.lstrip("/")
            local = os.path.join("docs", rel)
            if u.endswith("/"):
                local = os.path.join(local, "index.html")
            if not os.path.isfile(local) and not local.endswith(".pdf"):
                # PDFs are gitignored and built only in CI (see .gitignore); --live verifies them after deploy.
                error(f"books.json: {slug} {fmt.get('label')} URL has no built file: {u}")
    # base URL embedded in generated pages
    idx = os.path.join("docs", "index.html")
    if os.path.isfile(idx):
        html = open(idx).read()
        m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        if not m or urllib.parse.urlparse(m.group(1)).netloc != base_host:
            error(f"docs/index.html canonical is missing or not on {base_host}")
        if "ccagentorg.github.io" in html or "logicinczo.github.io" in html:
            error("docs/index.html still references a github.io host")
    feed = os.path.join("docs", "feed.xml")
    if os.path.isfile(feed):
        fx = open(feed).read()
        if base_host not in fx:
            error("docs/feed.xml does not use the library host")
    for page in glob.glob(os.path.join("docs", "books", "*", "index.html")):
        html = open(page).read()
        if "ccagentorg.github.io" in html or "logicinczo.github.io" in html:
            error(f"{page} still references a github.io host")


def collect_reference_urls():
    urls = {}
    for f in glob.glob(os.path.join("books", "*", "manuscript", "back-references.md")):
        text = open(f, errors="ignore").read()
        for u in re.findall(r"https?://[^\s\)\]>\"']+", text):
            u = u.rstrip(".,;:")
            urls.setdefault(u, f)
    return urls


GEO_HOSTS = (
    # Returns 404 from outside India; verified 200 from Mumbai (ocitwo), 2026-12-17.
    "meripehchaan.gov.in",
)


def probe(url):
    """Return (state, detail): state is 'ok', 'unverified' or 'dead'.

    Only HTTP 404/410 on an ordinary host counts as dead. Bot blocks are alive.
    Timeouts, TLS/DNS/connection errors and geo-blocked government hosts are
    reported as unverified warnings so CI does not fail on network weather.
    """
    last = ""
    host = urllib.parse.urlparse(url).hostname or ""
    geo = any(host == h or host.endswith("." + h) for h in GEO_HOSTS)
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=URL_TIMEOUT) as resp:
                return "ok", f"{resp.status}"
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403, 405, 429):
                return "ok", f"{exc.code} (bot-blocked)"
            last = f"HTTP {exc.code}"
            if exc.code in (404, 410):
                if geo:
                    return "unverified", last + " (geo-blocked; verified from India)"
                return "dead", last
        except Exception as exc:  # URLError, timeout, TLS, DNS
            last = type(exc).__name__ + ": " + str(exc)[:120]
    return "unverified", last


def check_links():
    urls = collect_reference_urls()
    if not urls:
        return
    print(f"Checking {len(urls)} reference URLs ...")
    with ThreadPoolExecutor(max_workers=URL_WORKERS) as pool:
        results = list(pool.map(lambda u: (u, probe(u)), sorted(urls)))
    for u, (state, detail) in results:
        if state == "dead":
            error(f"dead link (back-references.md): {u} — {detail}")
        elif state == "unverified":
            warn(f"link unverified (network/geo): {u} — {detail}")


def check_live(base):
    """Verify the deployed site: books.json and every URL in it return 200."""
    print(f"Checking live site {base} ...")

    def fetch_json():
        last = None
        for attempt in range(24):  # wait for gh-pages deploy + CDN purge (up to ~6 min)
            try:
                req = urllib.request.Request(f"{base}/books.json?cb={int(time.time())}", headers={"User-Agent": UA, "Accept": "application/json"})
                with urllib.request.urlopen(req, timeout=URL_TIMEOUT) as resp:
                    data = json.loads(resp.read().decode())
                books = data if isinstance(data, list) else []
                if books and all(str(b.get("page_url", "")).startswith(base) for b in books):
                    return books
                last = RuntimeError("books.json still serves pre-deploy URLs")
            except Exception as exc:
                last = exc
            time.sleep(15)
        raise RuntimeError(f"could not fetch updated {base}/books.json: {last}")

    try:
        books = fetch_json()
    except Exception as exc:
        error(str(exc))
        return
    urls = [f"{base}/", f"{base}/feed.xml", f"{base}/sitemap.xml", f"{base}/robots.txt"]
    for b in books:
        urls.append(b.get("page_url", ""))
        for fmt in b.get("formats", []):
            urls.append(fmt.get("url", ""))
    urls = [u for u in urls if u]
    for u in sorted(set(urls)):
        state, detail = "", ""
        for wait_attempt in range(8):
            state, detail = probe(u)
            if state == "ok":
                break
            time.sleep(10)
        if state != "ok":
            error(f"live URL not 200: {u} — {detail}")
        else:
            print(f"  ok {detail:>16} {u}")


def main():
    args = sys.argv[1:]
    skip_links = "--skip-links" in args
    live = "--live" in args
    base = booklib.base_url()

    if live:
        check_live(base)
    else:
        books_dir = "books"
        for slug in sorted(os.listdir(books_dir)):
            book_dir = os.path.join(books_dir, slug)
            if not os.path.isdir(book_dir) or not os.path.isfile(os.path.join(book_dir, "metadata.yaml")):
                continue
            meta = booklib.load_metadata(book_dir)
            check_metadata(slug, meta)
            check_chapters(slug, book_dir, meta)
            check_year(slug, meta)
        check_books_json(base)
        if not skip_links:
            check_links()

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
