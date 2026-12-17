#!/usr/bin/env python3
"""Scan books/ directory and produce books.json + RSS feed for the library site."""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import booklib


def rfc822(date_str):
    for fmt in ("%Y-%m-%d", "%Y-%m", "%B %Y"):
        try:
            dt = datetime.strptime(str(date_str), fmt).replace(tzinfo=timezone.utc)
            return format_datetime(dt)
        except ValueError:
            continue
    return format_datetime(datetime.now(timezone.utc))


def main():
    books_dir = sys.argv[1] if len(sys.argv) > 1 else "books"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "docs"
    base = booklib.base_url()

    books = []
    for entry in sorted(os.listdir(books_dir)):
        book_dir = os.path.join(books_dir, entry)
        if not os.path.isdir(book_dir) or not os.path.isfile(os.path.join(book_dir, "metadata.yaml")):
            continue

        meta = booklib.load_metadata(book_dir)
        stats = booklib.book_stats(book_dir)
        slug = entry
        title = meta.get("title", slug)
        description = meta.get("description", "")
        subtitle = meta.get("subtitle", "")
        status = meta.get("status", "draft")
        editorial_status = meta.get("editorial_status", "pre-editorial")
        updated = booklib.updated_date(book_dir, meta)
        date = str(meta.get("date", "") or updated)
        edition = booklib.edition(meta)

        formats = []
        for ext, label in [("pdf", "PDF"), ("epub", "EPUB"), ("mobi", "MOBI")]:
            fpath = os.path.join(output_dir, "books", slug, f"{slug}.{ext}")
            if os.path.isfile(fpath):
                formats.append({"label": label, "url": f"{base}/books/{slug}/{slug}.{ext}"})
        if os.path.isfile(os.path.join(output_dir, "books", slug, "index.html")):
            formats.append({"label": "Read Online", "url": f"{base}/books/{slug}/"})
        if os.path.isfile(os.path.join(output_dir, "books", slug, f"{slug}.md")):
            formats.append({"label": "Markdown", "url": f"{base}/books/{slug}/{slug}.md"})

        books.append(
            {
                "slug": slug,
                "title": title,
                "subtitle": subtitle,
                "description": description,
                "status": status,
                "editorial_status": editorial_status,
                "edition": edition,
                "date": date,
                "updated": updated,
                "word_count": stats["words"],
                "chapter_count": stats["chapters"],
                "page_url": f"{base}/books/{slug}/",
                "formats": formats,
            }
        )

    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "books.json"), "w") as f:
        json.dump(books, f, indent=2)
    print(f"books.json: {len(books)} books indexed")

    # RSS feed
    rss_items = []
    for b in books:
        rss_items.append(
            f"""    <item>
      <title>{escape(b['title'])}</title>
      <description>{escape(b['description'])}</description>
      <link>{escape(b['page_url'])}</link>
      <guid isPermaLink="true">{escape(b['page_url'])}</guid>
      <pubDate>{rfc822(b['updated'] or b['date'])}</pubDate>
    </item>"""
        )

    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>CashlessConsumer Books — New Releases</title>
    <link>{base}/</link>
    <description>New book releases from CashlessConsumer's independent DPI reference library</description>
    <language>en</language>
    <atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml"/>
{chr(10).join(rss_items)}
  </channel>
</rss>"""

    with open(os.path.join(output_dir, "feed.xml"), "w") as f:
        f.write(rss)
    print(f"feed.xml: {len(books)} entries")


if __name__ == "__main__":
    main()
