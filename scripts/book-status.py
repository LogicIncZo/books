#!/usr/bin/env python3
"""Print a status table of all books in the repository."""
import os, sys, yaml
from pathlib import Path

books_dir = Path(__file__).resolve().parent.parent / "books"
if not books_dir.is_dir():
    print("No books directory found")
    sys.exit(1)

for slug in sorted(books_dir.iterdir()):
    meta_file = slug / "metadata.yaml"
    if not meta_file.is_file():
        continue
    with open(meta_file) as f:
        meta = yaml.safe_load(f) or {}
    title = meta.get("title", "untitled")
    st = meta.get("status", "no status")
    ed = meta.get("editorial_status", "pre-editorial")
    subtitle = meta.get("subtitle", "")
    tag = f" ({subtitle})" if subtitle else ""
    print(f"  {slug.name:30s} {title}{tag}  [{st}] editorial: {ed}")
