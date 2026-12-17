#!/usr/bin/env python3
"""
Scaffold a new book in the CCAgentOrg/books pipeline.

Generates the full directory structure including metadata, chapter index,
and manuscript stubs with mandatory templates.

Usage:
    python3 skills/scaffold-book/scripts/scaffold.py \\
        --slug "upi-101" \\
        --title "UPI: The Definitive Reference" \\
        --subtitle "India's Real-Time Payment Revolution (2010-2026)" \\
        --description "..." \\
        --parts-count 3 \\
        --chapters-per-part '[
            {"title":"Foundations","chapters":[
                {"num":1,"title":"Before UPI","summary":"How India paid before UPI"},
                {"num":2,"title":"The Birth of UPI","summary":"NPCI and the 2016 launch"}
            ]},
            {"title":"The System","chapters":[
                {"num":3,"title":"How UPI Works","summary":"Technical architecture"},
                {"num":4,"title":"The Players","summary":"Banks, apps, aggregators"}
            ]},
            {"title":"Impact","chapters":[
                {"num":5,"title":"Adoption Story","summary":"Growth from 0 to 300B transactions"},
                {"num":6,"title":"The Future","summary":"UPI 2.0, credit, international"}
            ]}
        ]'
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime


def parse_args():
    parser = argparse.ArgumentParser(
        description="Scaffold a new book in the CCAgentOrg/books pipeline"
    )

    # Book identity
    parser.add_argument("--slug", required=True, help="URL-friendly identifier (kebab-case)")
    parser.add_argument("--title", required=True, help="Book title")
    parser.add_argument("--subtitle", default="", help="Book subtitle")
    parser.add_argument("--description", default="", help="One-paragraph description")
    parser.add_argument("--audience", default="", help="Comma-separated audience list")
    parser.add_argument("--lens", default="", help="Consumer advocacy angle")

    # Scope
    parser.add_argument("--time-period", default="", help="Time period covered (e.g. 2014-2026)")
    parser.add_argument("--in-scope", default="", help="What's in scope")
    parser.add_argument("--out-scope", default="", help="What's out of scope")
    parser.add_argument("--key-terms", default="", help="Key acronyms/concepts")

    # Structure
    parser.add_argument("--parts-count", type=int, default=0, help="Number of parts")
    parser.add_argument(
        "--chapters-per-part",
        default="[]",
        help='JSON array of part objects with chapters: [{"title":"Part 1","chapters":[{"num":1,"title":"Ch1","summary":"..."}]}]'
    )
    parser.add_argument("--appendices", default="Timeline, Glossary", help="Required appendix sections")

    # Sources
    parser.add_argument("--primary-sources", default="", help="Key statutes, regulations, court cases")
    parser.add_argument("--datasets", default="", help="Relevant datasets")
    parser.add_argument("--secondary-sources", default="", help="Key reports, papers, journalism")
    parser.add_argument("--key-people", default="", help="People/organizations to cite")

    # Editorial direction
    parser.add_argument("--power-asymmetries", default="", help="Power asymmetries to highlight")
    parser.add_argument("--consumer-harms", default="", help="Consumer harms to investigate")
    parser.add_argument("--regulatory-capture", default="", help="Regulatory capture angles")
    parser.add_argument("--prescription", default="", help="What should change")

    # Format
    parser.add_argument("--edition", default="1.0", help="Edition number")
    parser.add_argument("--status", default="draft", help="draft or published")
    parser.add_argument("--formats", default="PDF, EPUB, MOBI, HTML, MD", help="Output formats")

    # Output
    parser.add_argument("--output-dir", default="", help="Base output directory (default: repo's books/)")

    return parser.parse_args()


def slugify(name):
    """Convert to kebab-case slug."""
    return name.lower().replace(" ", "-").replace("_", "-")


def find_books_dir():
    """Find the repo's books/ directory relative to the script's location in the repo."""
    # Script lives at skills/scaffold-book/scripts/scaffold.py
    # Repo root is 3 levels up: scripts/ → scaffold-book/ → skills/ → repo root
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent.parent.parent  # skills/scaffold-book/scripts → repo root
    candidate = repo_root / "books"
    if candidate.is_dir():
        return candidate
    # Fallback
    cwd = Path.cwd()
    if (cwd / "books").is_dir():
        return cwd / "books"
    sys.exit(f"Error: Could not find books/ directory from {script_dir} or {cwd}")


def build_audience_list(raw):
    """Parse comma-separated audience string into YAML list."""
    if not raw:
        return ["Practitioners", "Policy professionals", "Researchers"]
    return [a.strip() for a in raw.split(",") if a.strip()]


def create_book_directory(book_dir):
    """Create the book directory structure."""
    dirs = [
        book_dir,
        book_dir / "manuscript",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
    print(f"Created directory: {book_dir}")
    print(f"Created directory: {book_dir / 'manuscript'}")
    return book_dir


def write_metadata_yaml(book_dir, args):
    """Write metadata.yaml."""
    audience_list = build_audience_list(args.audience)
    audience_yaml = "\n".join(f"- {a}" for a in audience_list)

    content = f"""title: '{args.title}'
subtitle: '{args.subtitle}'
author: CashlessConsumer
compiled: {datetime.now().strftime('%B %Y')}
publisher: CashlessConsumer Research
rights: CC BY-NC-SA 4.0
language: en
status: {args.status}
edition: {args.edition}
editorial_status: pre-editorial
description: >
  {args.description}
audience:
{audience_yaml}
subject: {args.in_scope[:80] if args.in_scope else args.title}
version: '{args.edition}'
"""

    if args.lens:
        content += f"\n# Editorial Lens\n# {args.lens}\n"

    filepath = book_dir / "metadata.yaml"
    filepath.write_text(content.strip() + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def write_chapter_index_yaml(book_dir, args):
    """Write chapter-index.yml from JSON parts data."""
    try:
        parts = json.loads(args.chapters_per_part)
    except json.JSONDecodeError as e:
        print(f"Warning: Could not parse --chapters-per-part JSON: {e}", file=sys.stderr)
        print("Falling back: creating a single unnamed part with placeholder chapters.", file=sys.stderr)
        parts = [
            {
                "title": f"Part {chr(65+i)}",
                "chapters": [
                    {"num": i + 1, "title": f"Chapter {i + 1}", "summary": "TBD"}
                    for i in range(5)
                ],
            }
        ]

    lines = [
        f"book: '{args.title}'",
        f"subtitle: '{args.subtitle}'",
        f"compiled: {datetime.now().strftime('%B %Y')}",
        "parts:",
        "- title: Frontmatter",
        "  files:",
        "  - manuscript/00-frontmatter.md",
    ]

    # Add special "existing manuscript" notice if source material was referenced
    # We just compile the requested parts/chapters

    for part in parts:
        lines.append(f"- title: '{part['title']}'")
        chapters = part.get("chapters", [])
        if chapters:
            lines.append("  chapters:")
            for ch in chapters:
                ch_title = ch.get("title", f"Chapter {ch.get('num', '?')}")
                lines.append(f"  - num: {ch['num']}")
                lines.append(f"    title: '{ch_title}'")
                lines.append(f"    file: manuscript/ch{ch['num']:02d}.md")
        elif part.get("files"):
            lines.append("  files:")
            for f in part.get("files", []):
                lines.append(f"  - {f}")

    lines.append("- title: Appendices")
    lines.append("  files:")
    lines.append("  - manuscript/app-appendices.md")
    lines.append("  - manuscript/back-references.md")

    lines.append("- title: Backmatter")
    lines.append("  files:")
    lines.append("  - manuscript/90-about-this-book.md")
    lines.append("  - manuscript/91-about-the-author.md")

    filepath = book_dir / "chapter-index.yml"
    filepath.write_text("\n".join(lines) + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def write_agents_md(book_dir, args):
    """Write book-specific AGENTS.md with consumer lens instructions."""
    lens_paragraph = args.lens or "CashlessConsumer lens: independent, pro-consumer, anti-fluff."
    in_scope = args.in_scope or args.title
    out_scope = args.out_scope or "None specified"
    harms = args.consumer_harms or "Exclusion, privacy, lock-in, hidden costs"
    asymmetries = args.power_asymmetries or "Power asymmetries between platforms and users"

    content = f"""# {args.title} — Book AGENTS.md

## Overview

| Field | Value |
|-------|-------|
| **Title** | {args.title} |
| **Subtitle** | {args.subtitle} |
| **Author** | CashlessConsumer |
| **Compiled** | {datetime.now().strftime('%B %Y')} |
| **Status** | {args.status} |
| **Edition** | {args.edition} |

## Scope

**In scope:** {in_scope}

**Out of scope:** {out_scope}

## Consumer Lens

{lens_paragraph}

### Key investigation threads

- **Power asymmetries:** {asymmetries}
- **Consumer harms:** {harms}
- **Regulatory capture:** {args.regulatory_capture or 'Investigate as part of research'}
- **Prescription:** {args.prescription or 'To be developed during writing'}

## Ground Rules (from root AGENTS.md)

- Every chapter MUST have a **plain-language summary** (3-5 sentences) at the top
- Every chapter MUST end with **✅/❌ ELI6 analysis** with at least 3 points each
- Every factual claim MUST have a **[^n]** citation stored in back-references.md
- **No duplicate [^n] numbers** across the book
- Acronyms defined on first use
- **Named actors** — not "it was decided" but "the RBI chose to delay"
- All output formats must build cleanly before merging

## Files

```
books/{args.slug}/
├── metadata.yaml              # THIS BOOK's metadata
├── chapter-index.yml          # Build order
├── AGENTS.md                  # THIS FILE
├── README.md                  # Contributor guide
└── manuscript/
    ├── 00-frontmatter.md      # Title page, copyright
    ├── ch01.md → chNN.md      # Chapters
    ├── app-appendices.md      # Appendices (timeline, glossary, data)
    ├── back-references.md     # All [^n] definitions
    ├── 90-about-this-book.md  # Context, methodology
    └── 91-about-the-author.md # Bio
```

## Key Sources

- **Primary:** {args.primary_sources or 'To be identified during research'}
- **Datasets:** {args.datasets or 'None identified'}
- **Secondary:** {args.secondary_sources or 'To be identified during research'}
- **People/Orgs:** {args.key_people or 'To be identified during research'}

## Pre-Merge Checklist

- [ ] Plain-language summary in every chapter
- [ ] ELI6 with ✅ (≥3) and ❌ (≥3) in every chapter
- [ ] All acronyms defined on first use
- [ ] Every factual claim has a [^n] citation
- [ ] No duplicate [^n] numbers
- [ ] back-references.md complete
- [ ] Glossary compiled
- [ ] Timeline compiled (if applicable)
- [ ] PDF builds without errors
- [ ] EPUB builds without errors
- [ ] HTML renders correctly
- [ ] status: draft in metadata.yaml
"""
    filepath = book_dir / "AGENTS.md"
    filepath.write_text(content.strip() + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def write_readme(book_dir, args):
    """Write README.md for the book."""
    subtitle_line = f"*{args.subtitle}*" if args.subtitle else ""
    content = f"""# {args.title}

{subtitle_line}

{args.description}

## Audience

{args.audience}

## Status

{args.status.title()} — Edition {args.edition}

## How to Contribute

See the root-level CONTRIBUTING guide in the repository.
"""
    audience_list = build_audience_list(args.audience)
    audience_text = "\n".join(f"- {a}" for a in audience_list)
    content = content.replace("{args.audience}", audience_text)

    filepath = book_dir / "README.md"
    filepath.write_text(content.strip() + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def write_frontmatter(book_dir, args):
    """Write 00-frontmatter.md."""
    content = f"""# {args.title}

## {args.subtitle}

| | |
|---|---|
| **Author** | CashlessConsumer |
| **Compiled** | {datetime.now().strftime('%B %Y')} |
| **Edition** | {args.edition} |
| **Status** | {args.status} |
| **Rights** | CC BY-NC-SA 4.0 |

---

{args.description}

---
"""
    filepath = book_dir / "manuscript" / "00-frontmatter.md"
    filepath.write_text(content.strip() + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def write_chapter_stubs(book_dir, args):
    """Write chapter stub files with mandatory template."""
    try:
        parts = json.loads(args.chapters_per_part)
    except json.JSONDecodeError:
        parts = [
            {
                "chapters": [
                    {"num": i + 1, "title": f"Chapter {i + 1}", "summary": "TBD"}
                    for i in range(5)
                ]
            }
        ]

    for part in parts:
        for ch in part.get("chapters", []):
            num = ch["num"]
            title = ch.get("title", "Untitled")
            summary = ch.get("summary", "")

            content = f"""## Chapter {num}: {title}

**In plain language:** *[3-5 sentences explaining this chapter's essence in zero jargon.]*

{summary}

### 1.1 Introduction

*[Opening context — why this chapter matters, what question it answers.]*

### 1.2 Key Concepts

*[Definitions, foundational material, historical context.]*

### 1.3 Analysis

*[Main body — data, arguments, evidence, case studies.]*

### 1.4 Implications

*[So what? What this means for consumers, policy, markets.]*

### 🧒 ELI6 — Explain Like I'm 6

**What this chapter means in simple words:**
*[One-paragraph re-explanation in everyday language.]*

**✅ What Works Well**

- *[Point 1]*
- *[Point 2]*
- *[Point 3]*

**❌ What's Wrong or Missing**

- *[Point 1]*
- *[Point 2]*
- *[Point 3]*

---
"""
            ch_file = book_dir / "manuscript" / f"ch{num:02d}.md"
            ch_file.write_text(content.strip() + "\n")
            print(f"  Created: {ch_file.relative_to(book_dir.parent.parent.parent)}")


def write_appendices(book_dir, args):
    """Write app-appendices.md with requested appendix sections."""
    appendix_list = [a.strip() for a in args.appendices.split(",") if a.strip()]
    content = "# Appendices\n\n"

    for appendix in appendix_list:
        section_id = appendix.lower().replace(" ", "-").replace("_", "-")
        if appendix.lower() == "glossary":
            content += f"""## Appendix D: Glossary

| Term | Definition |
|------|------------|
| *[Term]* | *[Definition]* |

"""
        elif appendix.lower() == "timeline":
            content += f"""## Appendix A: Timeline

| Date | Event |
|------|-------|
| *[Date]* | *[Event]* |

"""
        elif appendix.lower() in ("data tables", "statistics", "data"):
            content += f"""## Appendix C: Key Statistics

| Metric | Value | Source |
|--------|-------|--------|
| *[Metric]* | *[Value]* | *[Source]* |

"""
        elif appendix.lower() in ("directory", "entities"):
            content += f"""## Appendix B: Directory of Entities

| Entity | Role | Notes |
|--------|------|-------|
| *[Name]* | *[Role]* | *[Notes]* |

"""
        else:
            content += f"""## Appendix: {appendix}

*[Content for {appendix}]*


"""

    content += "---\n"
    filepath = book_dir / "manuscript" / "app-appendices.md"
    filepath.write_text(content.strip() + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def write_references(book_dir, args):
    """Write empty back-references.md."""
    content = """# References

All footnote definitions for this book. Added in order of first appearance.

```text
[^1]: *[First source — full URL and access date]*
[^2]: *[Second source]*
...
```
"""
    filepath = book_dir / "manuscript" / "back-references.md"
    filepath.write_text(content.strip() + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def write_about_book(book_dir, args):
    """Write 90-about-this-book.md."""
    audience_lines = "\n".join(f"- {a}" for a in build_audience_list(args.audience))
    content = f"""# About This Book

## Context

{args.description}

## Audience

This book is written for:
{audience_lines}

## Methodology

*[Describe research methodology — source types, verification process, analytical framework.]*

## How to Read

Each chapter has the same structure:
1. A **plain-language summary** at the top (3-5 sentences, zero jargon)
2. The **main body** with detailed exposition and analysis
3. An **ELI6 (Explain Like I'm 6)** section at the end with a simplified re-explanation and a balanced assessment of ✅ What Works Well and ❌ What's Wrong or Missing

## The CashlessConsumer Lens

{args.lens or 'This book is published under the CashlessConsumer banner — independent, pro-consumer, anti-fluff. Every analysis asks: who benefits, who bears the risk, and can the user say no?'}

## License

CC BY-NC-SA 4.0 — You may share and adapt with attribution for non-commercial purposes.
"""

    filepath = book_dir / "manuscript" / "90-about-this-book.md"
    filepath.write_text(content.strip() + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def write_about_author(book_dir, args):
    """Write 91-about-the-author.md."""
    content = """# About the Author

**CashlessConsumer** is an independent research and advocacy collective focused on fintech, digital public infrastructure, and consumer finance in India. It publishes definitive reference works, investigative research, and daily newsletters (CashlessWatch, DPI Watch) tracking the intersection of technology, policy, and consumer rights.

Every CashlessConsumer book carries a pro-consumer, anti-fluff perspective. The goal is not just to explain how a system works, but to name the power asymmetries, flag the harms, and argue for what should change.

**Related works:** Aadhaar eSign: The Definitive Reference, Jan Parichay: The Definitive Reference

**Online:** https://cashlessconsumer.in
"""
    filepath = book_dir / "manuscript" / "91-about-the-author.md"
    filepath.write_text(content.strip() + "\n")
    print(f"  Created: {filepath.relative_to(book_dir.parent.parent.parent)}")


def main():
    args = parse_args()
    books_dir = Path(args.output_dir) if args.output_dir else find_books_dir()

    slug = args.slug.strip().lower().replace(" ", "-").replace("_", "-")
    book_dir = books_dir / slug

    if book_dir.exists():
        print(f"Error: Book directory already exists: {book_dir}", file=sys.stderr)
        print("Remove it first or choose a different slug.", file=sys.stderr)
        sys.exit(1)

    print(f"\\nScaffolding book: {args.title}")
    print(f"  Slug: {slug}")
    print(f"  Path: {book_dir}\\n")

    create_book_directory(book_dir)
    write_metadata_yaml(book_dir, args)
    write_chapter_index_yaml(book_dir, args)
    write_agents_md(book_dir, args)
    write_readme(book_dir, args)
    write_frontmatter(book_dir, args)
    write_chapter_stubs(book_dir, args)
    write_appendices(book_dir, args)
    write_references(book_dir, args)
    write_about_book(book_dir, args)
    write_about_author(book_dir, args)

    print(f"\\n✓ Book scaffolded at: books/{slug}/")
    print(f"  Next: cd repo && git checkout -b book/{slug}")
    print(f"  Then: begin writing chapters in books/{slug}/manuscript/")


if __name__ == "__main__":
    main()
