#!/usr/bin/env python3
"""
Render Chaoxing (超星) homework PDF pages to high-resolution PNGs for OCR / Read.

The exported PDF is usually image-only (text layer empty), so text extraction
yields nothing; render pages (or their top strip, where sticky headers may
cover the stem) instead.

Dependencies:
    pip install "pymupdf>=1.24"

Examples:
    python pdf_render.py homework.pdf --pages 1-4
    python pdf_render.py homework.pdf --pages 7 --top-ratio 0.30 --out ./out
    python pdf_render.py homework.pdf --pages 3 --libs-dir ./vendor/libs
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

INVALID_NAME = re.compile(r'[\\/:*?"<>|]')
PAGE_TOKEN = re.compile(r"^(\d+)(?:-(\d+))?$")


def load_libs(libs_dir: str) -> None:
    """Insert an optional extra dependency directory into sys.path."""
    if not libs_dir:
        return
    path = Path(libs_dir).expanduser()
    if not path.is_dir():
        sys.exit(f"--libs-dir is not a directory: {path}")
    sys.path.insert(0, str(path))


def import_backend():
    """Return the PyMuPDF module, preferring the modern `pymupdf` name."""
    try:
        import pymupdf  # PyMuPDF >= 1.24
        return pymupdf
    except ImportError:
        pass
    try:
        import fitz  # legacy namespace, deprecated but still shipped
        return fitz
    except ImportError:
        sys.exit(
            'PyMuPDF is missing. Install it with: pip install "pymupdf>=1.24" '
            "(or point --libs-dir at a directory that already contains it)."
        )


def parse_pages(spec: str, page_count: int) -> list[int]:
    """Parse '1-4' / '2,5,7' into sorted, de-duplicated 0-based page indices."""
    requested: list[int] = []

    for token in spec.split(","):
        token = token.strip()
        if not token:
            continue
        match = PAGE_TOKEN.match(token)
        if not match:
            sys.exit(f"Invalid --pages item '{token}'. Expected forms like 1-4 or 2,5,7.")
        start = int(match.group(1))
        end = int(match.group(2)) if match.group(2) else start
        if start < 1:
            sys.exit(f"Page numbers start at 1, got '{token}'.")
        if end < start:
            sys.exit(f"Page range '{token}' is reversed: start is greater than end.")
        requested.extend(range(start, end + 1))

    if not requested:
        sys.exit("--pages is empty. Pass something like 1-4 or 2,5,7.")

    in_range = sorted({p for p in requested if p <= page_count})
    out_of_range = sorted({p for p in requested if p > page_count})

    if out_of_range:
        shown = ", ".join(str(p) for p in out_of_range[:10])
        extra = "" if len(out_of_range) <= 10 else f" (+{len(out_of_range) - 10} more)"
        print(
            f"warning: skipping page(s) past the last page ({page_count}): {shown}{extra}",
            file=sys.stderr,
        )
    if not in_range:
        sys.exit(f"No requested page exists; the document has {page_count} page(s).")

    return [p - 1 for p in in_range]


def safe_stem(name: str) -> str:
    return INVALID_NAME.sub("_", name).strip(" .") or "homework"


def ratio_arg(value: str) -> float:
    try:
        ratio = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number: {value!r}")
    if not 0.0 <= ratio <= 1.0:
        raise argparse.ArgumentTypeError(f"must be between 0 and 1, got {ratio}")
    return ratio


def zoom_arg(value: str) -> float:
    try:
        zoom = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number: {value!r}")
    if zoom <= 0:
        raise argparse.ArgumentTypeError(f"must be greater than 0, got {zoom}")
    return zoom


def main() -> None:
    ap = argparse.ArgumentParser(description="Render Chaoxing homework PDF pages to PNG.")
    ap.add_argument("pdf_path", help="Path to the exported PDF")
    ap.add_argument("--pages", default="1", help="Page numbers, e.g. 1-4 or 2,5,7")
    ap.add_argument("--top-ratio", type=ratio_arg, default=0.0,
                    help="Crop to top N fraction (0 <= N <= 1); 0 renders the full page")
    ap.add_argument("--out", default="", help="Output directory (default: next to the PDF)")
    ap.add_argument("--zoom", type=zoom_arg, default=3.0, help="Render zoom factor")
    ap.add_argument("--libs-dir", default="", help="Optional extra directory to add to sys.path")
    args = ap.parse_args()

    load_libs(args.libs_dir)
    backend = import_backend()

    pdf = Path(args.pdf_path).expanduser()
    if not pdf.is_file():
        sys.exit(f"PDF not found: {pdf}")

    out_dir = Path(args.out).expanduser() if args.out else pdf.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    try:
        doc = backend.open(pdf)
    except Exception as exc:  # corrupt, encrypted, or unreadable file
        sys.exit(f"Cannot open {pdf}: {exc}")

    try:
        if doc.needs_pass:
            sys.exit(f"{pdf} is password-protected; decrypt it before rendering.")
        if doc.page_count == 0:
            sys.exit(f"{pdf} has no pages.")

        indices = parse_pages(args.pages, doc.page_count)

        stem = safe_stem(pdf.stem)
        cropped = 0.0 < args.top_ratio < 1.0
        # Keep cropped and full-page renders apart so a follow-up pass (re-reading
        # the strip hidden by the sticky header) never overwrites the first one.
        suffix = f"_top{round(args.top_ratio * 100)}" if cropped else ""
        matrix = backend.Matrix(args.zoom, args.zoom)

        for idx in indices:
            page = doc[idx]
            clip = None
            if cropped:
                rect = page.rect
                clip = backend.Rect(0, 0, rect.width, rect.height * args.top_ratio)
            pix = page.get_pixmap(matrix=matrix, clip=clip)
            target = out_dir / f"{stem}_p{idx + 1}{suffix}.png"
            existed = target.exists()
            pix.save(target)
            print(f"{target}{' (overwritten)' if existed else ''}")
    finally:
        doc.close()


if __name__ == "__main__":
    main()
