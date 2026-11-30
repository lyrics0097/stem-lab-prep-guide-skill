"""Render pages of a scanned lab manual PDF to high-resolution PNGs or 8-up contact sheets.

Usage:
    python render_guide_pages.py --pdf ./lab_manual.pdf --sheets
    python render_guide_pages.py --pdf ./lab_manual.pdf --out ./pages 19 20 21 22

Dependencies:
    pip install pymupdf
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import pymupdf


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render scanned lab manual PDF pages to 1300px PNGs or 8-up thumbnail sheets."
    )
    parser.add_argument("--pdf", required=True, help="Path to the input lab manual PDF")
    parser.add_argument("--out", default="./guide_pages", help="Output directory for rendered PNGs")
    parser.add_argument("--sheets", action="store_true", help="Render 8-page contact sheets to locate page numbers")
    parser.add_argument("--width", type=int, default=1300, help="Target pixel width for single-page PNGs (default: 1300)")
    parser.add_argument("pages", nargs="*", type=int, help="1-based PDF page numbers to render")
    args = parser.parse_args()

    pdf_path = pathlib.Path(args.pdf).resolve()
    if not pdf_path.is_file():
        print(f"[ERROR] PDF not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)

    out_dir = pathlib.Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(pdf_path))

    if args.sheets:
        thumb_w = 420
        pixmaps = [
            page.get_pixmap(matrix=pymupdf.Matrix(thumb_w / page.rect.width, thumb_w / page.rect.width))
            for page in doc
        ]
        max_h = max(p.height for p in pixmaps)
        for start in range(0, len(pixmaps), 8):
            chunk = pixmaps[start : start + 8]
            sheet = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, thumb_w * 4, max_h * 2), False)
            sheet.set_rect(sheet.irect, (255, 255, 255))
            for idx, pm in enumerate(chunk):
                pm.set_origin((idx % 4) * thumb_w, (idx // 4) * max_h)
                sheet.copy(pm, pm.irect)
            out_file = out_dir / f"sheet_{start + 1:02d}-{start + len(chunk):02d}.png"
            sheet.save(str(out_file))
            print(out_file)
    else:
        if not args.pages:
            print("[ERROR] Provide 1-based page numbers or pass --sheets.", file=sys.stderr)
            sys.exit(1)
        for num in args.pages:
            if num < 1 or num > len(doc):
                print(f"[WARN] Skipping out-of-range page {num} (PDF has {len(doc)} pages)", file=sys.stderr)
                continue
            page = doc[num - 1]
            scale = args.width / page.rect.width
            out_file = out_dir / f"p{num:02d}.png"
            page.get_pixmap(matrix=pymupdf.Matrix(scale, scale)).save(str(out_file))
            print(out_file)


if __name__ == "__main__":
    main()
