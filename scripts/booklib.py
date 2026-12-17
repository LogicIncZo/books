#!/usr/bin/env python3
"""Shared helpers for the Books pipeline scripts."""
import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE_URL = "https://library.cashlessconsumer.in"
REPO_URL = "https://github.com/LogicIncZo/books"


def base_url():
    env = os.environ.get("LIBRARY_BASE_URL")
    if env:
        return env.rstrip("/")
    cname = REPO_ROOT / "docs" / "CNAME"
    if cname.is_file():
        host = cname.read_text().strip().splitlines()[0].strip() if cname.read_text().strip() else ""
        if host:
            return f"https://{host}"
    return DEFAULT_BASE_URL


def load_metadata(book_dir):
    import yaml

    meta_file = Path(book_dir) / "metadata.yaml"
    if not meta_file.is_file():
        return {}
    with open(meta_file) as f:
        return yaml.safe_load(f) or {}


def chapter_files(book_dir):
    """Chapter markdown files listed in chapter-index.yml (chapters only)."""
    import yaml

    book_dir = Path(book_dir)
    files = []
    idx_file = book_dir / "chapter-index.yml"
    if idx_file.is_file():
        idx = yaml.safe_load(idx_file.read_text()) or {}
        for part in idx.get("parts", []) or []:
            for ch in part.get("chapters", []) or []:
                f = ch.get("file")
                if f:
                    files.append(book_dir / f)
    if not files:
        manuscript = book_dir / "manuscript"
        if manuscript.is_dir():
            files = sorted(manuscript.glob("ch*.md"))
    return files


def word_count(text):
    return len(text.split())


def book_stats(book_dir):
    files = chapter_files(book_dir)
    counts = []
    for f in files:
        if f.is_file():
            counts.append(word_count(f.read_text(errors="ignore")))
    total = sum(counts)
    median = sorted(counts)[len(counts) // 2] if counts else 0
    return {"chapters": len(files), "words": total, "median_chapter_words": median, "chapter_words": counts}


def edition(meta):
    value = meta.get("edition")
    return str(value) if value not in (None, "") else "1.0"


def updated_date(book_dir, meta=None):
    meta = meta or {}
    if meta.get("updated"):
        return str(meta["updated"])
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cs", "--", str(book_dir)],
            cwd=REPO_ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        if out:
            return out
    except Exception:
        pass
    return str(meta.get("date", "") or "")


def status_badge(meta):
    """Reader-facing badge: Published / In editorial / Draft."""
    if meta.get("status") == "published":
        return "Published"
    ed = meta.get("editorial_status") or "pre-editorial"
    if ed == "pre-editorial":
        return "Draft"
    return "In editorial"


def _find_font(candidates):
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


FONT_SERIF_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSerif-Bold.ttf",
]
FONT_SERIF = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf",
]
FONT_SANS_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]
FONT_SANS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def _wrap(draw, text, font, max_width, max_lines):
    words = str(text).split()
    lines, current = [], ""
    for w in words:
        trial = (current + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = w
        if len(lines) >= max_lines:
            break
    if current and len(lines) < max_lines:
        lines.append(current)
    if len(lines) == max_lines and len(" ".join(words)) > len(" ".join(lines)):
        lines[-1] = lines[-1].rstrip(" .,;:") + "…"
    return lines


def render_card(path, title, subtitle, footer, kicker="CASHLESSCONSUMER BOOKS"):
    """Render a 1200x630 Open Graph card PNG. Requires Pillow."""
    from PIL import Image, ImageDraw, ImageFont

    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#faf8f5")
    draw = ImageDraw.Draw(img)

    def font(paths, size):
        p = _find_font(paths)
        if p:
            return ImageFont.truetype(p, size)
        try:
            return ImageFont.load_default(size)
        except TypeError:
            return ImageFont.load_default()

    f_kicker = font(FONT_SANS_BOLD, 22)
    f_title = font(FONT_SERIF_BOLD, 54)
    f_sub = font(FONT_SERIF, 30)
    f_foot = font(FONT_SANS, 24)

    # Frame
    draw.rectangle([0, 0, W, 14], fill="#d4a574")
    draw.rectangle([0, H - 14, W, H], fill="#d4a574")
    margin = 70

    y = 70
    draw.text((margin, y), kicker.upper(), font=f_kicker, fill="#8b4513")
    y += 60

    title_lines = _wrap(draw, title, f_title, W - 2 * margin, 3)
    for line in title_lines:
        draw.text((margin, y), line, font=f_title, fill="#2d1b0e")
        y += 66

    y += 14
    if subtitle:
        for line in _wrap(draw, subtitle, f_sub, W - 2 * margin, 2):
            draw.text((margin, y), line, font=f_sub, fill="#555555")
            y += 40

    if footer:
        draw.text((margin, H - 90), str(footer), font=f_foot, fill="#777777")

    img.save(path, "PNG")
    return path
