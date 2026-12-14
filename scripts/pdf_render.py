#!/usr/bin/env python3
"""
Render Chaoxing (超星) homework PDF pages to high-resolution PNGs for OCR/Read.

The exported PDF is usually image-only (text layer empty), so text extraction
yields nothing; render pages (or their top strip, where sticky headers may
cover the stem) instead.

Dependencies:
    pip install pymupdf

Examples:
    python pdf_render.py homework.pdf --pages 1-4
    python pdf_render.py homework.pdf --pages 7 --top-ratio 0.30 --out ./out
    python pdf_render.py homework.pdf --pages 3 --libs-dir ./vendor/libs
"""

import argparse
import re
import sys
from pathlib import Path

INVALID_NAME = re.compile(r'[\\/:*?"<>|]')


def load_libs(libs_dir: str):
    """Insert an optional extra dependency directory into sys.path."""
    if libs_dir:
        p = Path(libs_dir)
        if p.is_dir():
            sys.path.insert(0, str(p))


def import_fitz():
    try:
        import fitz  # PyMuPDF
        return fitz
    except ImportError:
        sys.exit("PyMuPDF is missing. Install it with: pip install pymupdf")


def parse_pages(spec: str, page_count: int):
    """Parse '1-4' or '2,5,7' into 0-based page indices."""
    pages = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            lo, hi = part.split("-", 1)
            lo, hi = int(lo), int(hi)
            pages.extend(range(lo, hi + 1))
        else:
            pages.append(int(part))
    return [p - 1 for p in pages if 1 <= p <= page_count]


def safe_stem(name: str) -> str:
    return INVALID_NAME.sub("_", name).strip() or "homework"


def main():
    ap = argparse.ArgumentParser(description="Render Chaoxing homework PDF pages to PNG.")
    ap.add_argument("pdf_path", help="Path to the exported PDF")
    ap.add_argument("--pages", default="1", help="Page numbers, e.g. 1-4 or 2,5,7")
    ap.add_argument("--top-ratio", type=float, default=0.0,
                    help="Crop to top N fraction (0..1); 0 renders the full page")
    ap.add_argument("--out", default="", help="Output directory (default: next to PDF)")
    ap.add_argument("--zoom", type=float, default=3.0, help="Render zoom factor")
    ap.add_argument("--libs-dir", default="", help="Optional extra directory to add to sys.path")
    args = ap.parse_args()

    load_libs(args.libs_dir)
    fitz = import_fitz()

    pdf = Path(args.pdf_path)
    if not pdf.is_file():
        sys.exit(f"PDF not found: {pdf}")

    doc = fitz.open(pdf)
    out_dir = Path(args.out) if args.out else pdf.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    indices = parse_pages(args.pages, doc.page_count)
    if not indices:
        sys.exit(f"No valid pages in '{args.pages}' (document has {doc.page_count} page(s)).")

    stem = safe_stem(pdf.stem)
    for idx in indices:
        page = doc[idx]
        clip = None
        if 0.0 < args.top_ratio < 1.0:
            r = page.rect
            clip = fitz.Rect(0, 0, r.width, r.height * args.top_ratio)
        pix = page.get_pixmap(matrix=fitz.Matrix(args.zoom, args.zoom), clip=clip)
        target = out_dir / f"{stem}_p{idx + 1}.png"
        pix.save(target)
        print(target)


if __name__ == "__main__":
    main()
