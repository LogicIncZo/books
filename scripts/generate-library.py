#!/usr/bin/env python3
"""Generate the library landing page (SEO-optimised HTML), sitemap.xml and robots.txt."""
import html as htmlmod
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import booklib

OUTPUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "output"
INDEX_PATH = sys.argv[2] if len(sys.argv) > 2 else "docs/index.html"
BASE = booklib.base_url()
SITE_DIR = os.path.dirname(os.path.abspath(INDEX_PATH))

BADGE_COLORS = {
    "Published": ("#1e6b3a", "#e3f4ea"),
    "In editorial": ("#8a5a00", "#fdf1d6"),
    "Draft": ("#6b4a2f", "#f0e6d9"),
}

books = []
for slug in sorted(os.listdir(OUTPUT_DIR)):
    out_book = os.path.join(OUTPUT_DIR, slug)
    if not os.path.isdir(out_book):
        continue
    src_book = os.path.join("books", slug)
    if not os.path.isfile(os.path.join(src_book, "metadata.yaml")):
        continue
    meta = booklib.load_metadata(src_book)
    stats = booklib.book_stats(src_book)

    books.append(
        {
            "slug": slug,
            "title": meta.get("title", slug),
            "subtitle": meta.get("subtitle", ""),
            "description": meta.get("description", ""),
            "topics": meta.get("tags", []) or [],
            "status": meta.get("status", "draft"),
            "editorial_status": meta.get("editorial_status", "pre-editorial"),
            "badge": booklib.status_badge(meta),
            "edition": booklib.edition(meta),
            "updated": booklib.updated_date(src_book, meta),
            "words": stats["words"],
            "chapters": stats["chapters"],
            "has_pdf": os.path.exists(os.path.join(out_book, f"{slug}.pdf")),
            "has_epub": os.path.exists(os.path.join(out_book, f"{slug}.epub")),
            "has_mobi": os.path.exists(os.path.join(out_book, f"{slug}.mobi")),
            "has_html": os.path.exists(os.path.join(out_book, "index.html")),
            "has_md": os.path.exists(os.path.join(out_book, f"{slug}.md")),
            "has_og": os.path.exists(os.path.join(out_book, "og.png")),
        }
    )

books.sort(key=lambda b: b["title"])

schema_org = {
    "@context": "https://schema.org",
    "@type": "Collection",
    "name": "CashlessConsumer Books",
    "url": f"{BASE}/",
    "author": {"@type": "Organization", "name": "CashlessConsumer"},
    "description": "Independent research on fintech, digital public infrastructure, and consumer rights.",
    "hasPart": [
        {
            "@type": "Book",
            "name": b["title"],
            "url": f"{BASE}/books/{b['slug']}/",
            "bookEdition": b["edition"],
        }
        for b in books
    ],
}

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CashlessConsumer Books — Research Library</title>
<meta name="description" content="Independent research library covering fintech, digital public infrastructure, UPI, Aadhaar eSign, ONDC, and consumer rights in India's digital economy.">
<meta name="keywords" content="fintech, digital public infrastructure, DPI, UPI, Aadhaar, eSign, ONDC, India, CashlessConsumer">
<meta name="author" content="CashlessConsumer">
<link rel="canonical" href="{BASE}/">
<meta property="og:title" content="CashlessConsumer Books — Research Library">
<meta property="og:description" content="Independent research on fintech, DPI, and consumer rights.">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}/">
<meta property="og:image" content="{BASE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="CashlessConsumer Books">
<meta name="twitter:description" content="Independent research on fintech, DPI, and consumer rights.">
<meta name="twitter:image" content="{BASE}/assets/og.png">
<link rel="alternate" type="application/rss+xml" title="CashlessConsumer Books — New Releases" href="{BASE}/feed.xml">
<script type="application/ld+json">
{json.dumps(schema_org, indent=2).replace("</", "<\\/")}
</script>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: Georgia, 'Times New Roman', serif; background: #faf8f5; color: #1a1a1a; line-height: 1.7; }}
  .container {{ max-width: 960px; margin: 0 auto; padding: 2rem 1.5rem; }}
  header {{ border-bottom: 2px solid #d4a574; padding-bottom: 1.5rem; margin-bottom: 2rem; }}
  h1 {{ font-size: 2rem; font-weight: 700; color: #2d1b0e; }}
  .subtitle {{ color: #666; font-size: 0.95rem; margin-top: 0.3rem; }}
  .book {{ background: #fff; border: 1px solid #e0d5c8; border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem; }}
  .book h2 {{ font-size: 1.3rem; color: #2d1b0e; margin-bottom: 0.3rem; }}
  .book h2 a {{ color: #8b4513; text-decoration: none; }}
  .book h2 a:hover {{ text-decoration: underline; }}
  .badge {{ display: inline-block; font-family: -apple-system, 'Segoe UI', sans-serif; font-size: 0.7rem; font-weight: 600; letter-spacing: 0.03em; text-transform: uppercase; padding: 0.12rem 0.5rem; border-radius: 999px; vertical-align: middle; margin-left: 0.5rem; }}
  .book-meta {{ font-size: 0.85rem; color: #888; margin-bottom: 0.5rem; }}
  .book-stats {{ font-size: 0.8rem; color: #777; margin-bottom: 0.6rem; font-family: -apple-system, 'Segoe UI', sans-serif; }}
  .book-desc {{ color: #444; margin-bottom: 0.75rem; }}
  .formats {{ display: flex; gap: 0.5rem; flex-wrap: wrap; }}
  .formats a {{ display: inline-block; padding: 0.25rem 0.75rem; font-size: 0.8rem; border-radius: 4px; background: #f0ebe4; color: #555; text-decoration: none; border: 1px solid #ddd; }}
  .formats a:hover {{ background: #d4a574; color: #fff; border-color: #d4a574; }}
  .tags {{ margin-top: 0.5rem; }}
  .tag {{ display: inline-block; font-size: 0.75rem; padding: 0.15rem 0.5rem; border-radius: 3px; background: #e8e0d6; color: #666; margin-right: 0.3rem; }}
  .rss-sub {{ margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #e0d5c8; font-size: 0.9rem; color: #666; }}
  footer {{ margin-top: 3rem; padding-top: 1.5rem; border-top: 1px solid #e0d5c8; font-size: 0.85rem; color: #999; }}
</style>
</head>
<body>
<div class="container">
<header>
  <h1>📚 CashlessConsumer Books</h1>
  <p class="subtitle">Independent research on fintech, digital public infrastructure, and consumer rights.</p>
</header>

<main>
"""

for b in books:
    fg, bg = BADGE_COLORS.get(b["badge"], ("#555", "#eee"))
    html += '<article class="book">\n'
    html += f'  <h2><a href="books/{b["slug"]}/">{htmlmod.escape(b["title"])}</a>'
    html += f'<span class="badge" style="color:{fg};background:{bg}">{htmlmod.escape(b["badge"])}</span></h2>\n'
    if b.get("subtitle"):
        html += f'  <p class="book-meta">{htmlmod.escape(b["subtitle"])}</p>\n'
    html += (
        f'  <p class="book-stats">Edition {htmlmod.escape(b["edition"])} · {b["chapters"]} chapters · '
        f'{b["words"]:,} words · updated {htmlmod.escape(b["updated"] or "—")} · editorial: {htmlmod.escape(b["editorial_status"])}</p>\n'
    )
    if b.get("description"):
        html += f'  <p class="book-desc">{htmlmod.escape(b["description"])}</p>\n'
    html += '  <div class="formats">\n'
    if b["has_pdf"]:
        html += f'    <a href="books/{b["slug"]}/{b["slug"]}.pdf" download>PDF</a>\n'
    if b["has_epub"]:
        html += f'    <a href="books/{b["slug"]}/{b["slug"]}.epub" download>EPUB</a>\n'
    if b["has_mobi"]:
        html += f'    <a href="books/{b["slug"]}/{b["slug"]}.mobi" download>MOBI</a>\n'
    if b["has_html"]:
        html += f'    <a href="books/{b["slug"]}/">Read Online</a>\n'
    if b["has_md"]:
        html += f'    <a href="books/{b["slug"]}/{b["slug"]}.md" download>Markdown</a>\n'
    if b["has_html"]:
        html += f'    <a href="books/{b["slug"]}/#cite-this-book">Cite</a>\n'
    html += "  </div>\n"
    if b["topics"]:
        html += '  <div class="tags">\n'
        for t in b["topics"]:
            html += f'    <span class="tag">{htmlmod.escape(str(t))}</span>\n'
        html += "  </div>\n"
    html += "</article>\n"

html += f"""
</main>

<div class="rss-sub">
  <p>📖 All books available as PDF, EPUB, MOBI, HTML, and Markdown source.</p>
  <p>🔍 Research compiled from primary sources, court rulings, regulatory filings, and industry data.</p>
  <p>📡 Subscribe to new releases: <a href="feed.xml">RSS feed</a>.</p>
</div>

<footer>
  <p>By CashlessConsumer · <a href="{booklib.REPO_URL}">Source Repository</a> · <a href="{BASE}/sitemap.xml">Sitemap</a></p>
  <p style="font-size:0.78rem;">Cookieless analytics: GoatCounter (self-hosted by CashlessConsumer) counts aggregate page visits only — no cookies, IP addresses, user agents or individual pageviews. No advertising or cross-site trackers.</p>
</footer>

</div>
<script data-goatcounter="https://ocitwo.hen-economy.ts.net/library/count" async src="https://ocitwo.hen-economy.ts.net/library/count.js"></script>
</body>
</html>
"""

os.makedirs(SITE_DIR, exist_ok=True)
with open(INDEX_PATH, "w") as f:
    f.write(html)
print(f"Generated: {INDEX_PATH}")

# Default OG card for the landing page
try:
    booklib.render_card(
        os.path.join(SITE_DIR, "assets", "og.png"),
        "CashlessConsumer Books",
        "Independent research on fintech, DPI and consumer rights",
        "library.cashlessconsumer.in · Long-form reference works, built in the open",
        kicker="CASHLESSCONSUMER BOOKS · RESEARCH LIBRARY",
    )
except Exception as exc:  # Pillow missing should not break the site build
    print(f"og card skipped: {exc}")

# sitemap.xml
urls = [f'  <url><loc>{BASE}/</loc><changefreq>weekly</changefreq></url>']
for b in books:
    lastmod = f"<lastmod>{b['updated']}</lastmod>" if b["updated"] else ""
    urls.append(f'  <url><loc>{BASE}/books/{b["slug"]}/</loc>{lastmod}<changefreq>weekly</changefreq></url>')
sitemap = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "\n".join(urls)
    + "\n</urlset>\n"
)
with open(os.path.join(SITE_DIR, "sitemap.xml"), "w") as f:
    f.write(sitemap)
print("Generated: sitemap.xml")

with open(os.path.join(SITE_DIR, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("Generated: robots.txt")
