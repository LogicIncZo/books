#!/usr/bin/env python3
"""Enrich built book HTML with OG tags, JSON-LD Book schema, citation block and OG card."""
import html as htmlmod
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import booklib

MARKER_HEAD = "<!-- library-enrich:head -->"
MARKER_CITE = "<!-- library-enrich:cite -->"
MARKER_ANALYTICS = "<!-- library-enrich:analytics -->"


def bib_escape(text):
    return (
        str(text)
        .replace("\\", "\\textbackslash{}")
        .replace("&", "\\&")
        .replace("%", "\\%")
        .replace("_", "\\_")
        .replace("#", "\\#")
    )


def main():
    output_dir = sys.argv[1] if len(sys.argv) > 1 else "output"
    base = booklib.base_url()

    for slug in sorted(os.listdir(output_dir)):
        out_book = os.path.join(output_dir, slug)
        src_book = os.path.join("books", slug)
        page = os.path.join(out_book, "index.html")
        if not os.path.isdir(out_book) or not os.path.isfile(page):
            continue
        if not os.path.isfile(os.path.join(src_book, "metadata.yaml")):
            continue

        meta = booklib.load_metadata(src_book)
        stats = booklib.book_stats(src_book)
        title = meta.get("title", slug)
        subtitle = meta.get("subtitle", "")
        description = meta.get("description", "")
        edition = booklib.edition(meta)
        updated = booklib.updated_date(src_book, meta)
        year = (updated[:4] if updated and updated[:4].isdigit() else "2026")
        badge = booklib.status_badge(meta)
        editorial = meta.get("editorial_status", "pre-editorial")
        page_url = f"{base}/books/{slug}/"
        og_url = f"{base}/books/{slug}/og.png"
        repo_url = f"{booklib.REPO_URL}/tree/main/books/{slug}"

        # OG card
        try:
            booklib.render_card(
                os.path.join(out_book, "og.png"),
                title,
                subtitle,
                f"library.cashlessconsumer.in · {stats['chapters']} chapters · {stats['words']:,} words",
                kicker=f"CashlessConsumer Books · Edition {edition} · {badge}",
            )
        except Exception as exc:
            print(f"  {slug}: og card failed: {exc}")

        with open(page) as f:
            doc = f.read()

        if MARKER_HEAD not in doc:
            head_bits = [
                MARKER_HEAD,
                f'<link rel="canonical" href="{htmlmod.escape(page_url)}">',
                '<meta property="og:type" content="book">',
                f'<meta property="og:title" content="{htmlmod.escape(title)}">',
                f'<meta property="og:description" content="{htmlmod.escape(description)}">',
                f'<meta property="og:url" content="{htmlmod.escape(page_url)}">',
                f'<meta property="og:image" content="{htmlmod.escape(og_url)}">',
                '<meta name="twitter:card" content="summary_large_image">',
                f'<meta name="twitter:title" content="{htmlmod.escape(title)}">',
                f'<meta name="twitter:description" content="{htmlmod.escape(description)}">',
                f'<meta name="twitter:image" content="{htmlmod.escape(og_url)}">',
            ]
            schema = {
                "@context": "https://schema.org",
                "@type": "Book",
                "name": title,
                "alternateName": subtitle,
                "author": {"@type": "Organization", "name": "CashlessConsumer"},
                "publisher": {"@type": "Organization", "name": meta.get("publisher", "CashlessConsumer Research")},
                "bookEdition": edition,
                "inLanguage": meta.get("lang", "en"),
                "dateModified": updated,
                "url": page_url,
                "image": og_url,
                "description": description,
            }
            head_bits.append(f'<script type="application/ld+json">{json.dumps(schema).replace("</", "<\\/")}</script>')
            if "</head>" in doc:
                doc = doc.replace("</head>", "\n".join(head_bits) + "\n</head>", 1)

        if MARKER_CITE not in doc and "</body>" in doc:
            cite_key = f"{slug}-{year}"
            plain = (
                f"CashlessConsumer. ({year}). {title}"
                + (f": {subtitle}" if subtitle else "")
                + f" (ed. {edition}, {badge.lower()}; editorial status: {editorial}). "
                + f"CashlessConsumer Research. {page_url}"
            )
            bibtex = "\n".join(
                [
                    f"@book{{{cite_key},",
                    "  author    = {{CashlessConsumer}},",
                    f"  title     = {{{bib_escape(title)}}},",
                ]
                + ([f"  subtitle  = {{{bib_escape(subtitle)}}},"] if subtitle else [])
                + [
                    f"  edition   = {{{bib_escape(edition)}}},",
                    f"  year      = {{{year}}},",
                    f"  publisher = {{{bib_escape(meta.get('publisher', 'CashlessConsumer Research'))}}},",
                    f"  note      = {{{bib_escape(badge)}; editorial status: {bib_escape(editorial)}}},",
                    f"  url       = {{{page_url}}}",
                    "}",
                ]
            )
            cite = f"""
{MARKER_CITE}
<section id="cite-this-book" style="margin-top:3rem;padding:1.25rem 1.5rem;border:1px solid var(--border,#e0d5c8);border-radius:8px;background:var(--card,#fff);">
  <h2 style="margin-top:0;font-size:1.25rem;">Cite this book</h2>
  <p style="text-align:left;"><strong>Plain text:</strong> {htmlmod.escape(plain)}</p>
  <p style="text-align:left;margin-bottom:0.3rem;"><strong>BibTeX:</strong></p>
  <pre style="white-space:pre-wrap;text-align:left;"><code>{htmlmod.escape(bibtex)}</code></pre>
  <p style="text-align:left;font-size:0.85rem;color:var(--muted,#666);">
    <a href="{htmlmod.escape(repo_url)}">Source on GitHub</a> ·
    <a href="{htmlmod.escape(page_url)}">Canonical page</a> ·
    <a href="{base}/">Library</a> ·
    <a href="{base}/books.json">books.json</a>
  </p>
</section>
"""
            doc = doc.replace("</body>", cite + "</body>", 1)

        if MARKER_ANALYTICS not in doc and "</body>" in doc:
            analytics = f"""
{MARKER_ANALYTICS}
<section style="margin-top:2rem;padding:1rem 1.25rem;border-top:1px solid var(--border,#e0d5c8);font-size:0.85rem;color:var(--muted,#666);">
  <p style="margin:0;">Cookieless analytics: GoatCounter (self-hosted by CashlessConsumer) counts aggregate page visits only — no cookies, IP addresses, user agents or individual pageviews. No advertising or cross-site trackers.</p>
</section>
<script data-goatcounter="https://ocitwo.hen-economy.ts.net/library/count" async src="https://ocitwo.hen-economy.ts.net/library/count.js"></script>
"""
            doc = doc.replace("</body>", analytics + "</body>", 1)

        with open(page, "w") as f:
            f.write(doc)
        print(f"  {slug}: enriched ({page})")


if __name__ == "__main__":
    main()
