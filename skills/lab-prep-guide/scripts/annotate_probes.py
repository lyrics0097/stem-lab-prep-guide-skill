"""Cross-platform test-point badge & instrument hookup card annotator for circuit schematics.

Usage:
    # Overlay a 50px/100px coordinate helper grid to measure test-point pixel coordinates
    python annotate_probes.py --grid ./schematic.png --out ./schematic_grid.png

    # Render numbered probe badges, callout notes, and an optional quick-reference card
    python annotate_probes.py --config ./probe_cfg.json

Dependencies:
    pip install pillow
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

from PIL import Image, ImageDraw, ImageFont

PALETTE: dict[str, tuple[int, int, int]] = {
    "red": (220, 38, 38),
    "blue": (37, 99, 235),
    "purple": (124, 58, 237),
    "black": (30, 41, 59),
    "orange": (234, 88, 12),
    "green": (5, 150, 105),
}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        # Windows CJK
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        # macOS CJK
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        # Linux CJK / DejaVu fallback
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if pathlib.Path(path).is_file():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def draw_grid(input_path: pathlib.Path, out_path: pathlib.Path) -> None:
    img = Image.open(input_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    w, h = img.size
    font = load_font(12, bold=True)
    for x in range(50, w, 50):
        color = (239, 68, 68) if x % 100 == 0 else (252, 165, 165)
        draw.line([(x, 0), (x, h)], fill=color, width=1)
        if x % 100 == 0:
            draw.text((x + 3, 4), str(x), fill=(185, 28, 28), font=font)
    for y in range(50, h, 50):
        color = (239, 68, 68) if y % 100 == 0 else (252, 165, 165)
        draw.line([(0, y), (w, y)], fill=color, width=1)
        if y % 100 == 0:
            draw.text((4, y + 2), str(y), fill=(185, 28, 28), font=font)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    print(f"Saved coordinate grid: {out_path}")


def draw_label(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    label: str,
    lx: float,
    ly: float,
    color: tuple[int, int, int],
    font_lbl: ImageFont.ImageFont,
    font_num: ImageFont.ImageFont,
    with_badge: bool,
    num: str = "",
) -> None:
    bbox = draw.textbbox((0, 0), label, font=font_lbl)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 8, 5
    rect = (lx, ly, lx + tw + pad_x * 2, ly + th + pad_y * 2)
    cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2

    draw.line([(x, y), (cx, cy)], fill=color, width=3)
    draw.rounded_rectangle(rect, radius=5, fill=(255, 253, 235), outline=color, width=2)
    draw.text((lx + pad_x, ly + pad_y - 1), label, fill=color, font=font_lbl)

    if with_badge:
        r = 15
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color, outline=(255, 255, 255), width=2)
        nb = draw.textbbox((0, 0), num, font=font_num)
        nw, nh = nb[2] - nb[0], nb[3] - nb[1]
        draw.text((x - nw / 2 - nb[0], y - nh / 2 - nb[1]), num, fill=(255, 255, 255), font=font_num)
    else:
        r = 6
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)


def annotate(cfg_path: pathlib.Path) -> None:
    cfg: dict[str, Any] = json.loads(cfg_path.read_text(encoding="utf-8"))
    base = cfg_path.parent
    in_path = pathlib.Path(cfg["input"])
    if not in_path.is_absolute():
        in_path = (base / in_path).resolve()
    out_path = pathlib.Path(cfg["output"])
    if not out_path.is_absolute():
        out_path = (base / out_path).resolve()

    img = Image.open(in_path).convert("RGB")
    draw = ImageDraw.Draw(img)

    for c in cfg.get("covers", []):
        x, y, w, h = c
        draw.rectangle((x, y, x + w, y + h), fill=(255, 255, 255))

    font_lbl = load_font(16, bold=True)
    font_num = load_font(18, bold=True)

    for n in cfg.get("notes", []):
        draw_label(
            draw, n["x"], n["y"], n["label"], n["lx"], n["ly"],
            PALETTE.get(n.get("color", "orange"), PALETTE["orange"]),
            font_lbl, font_num, with_badge=False,
        )

    for b in cfg.get("badges", []):
        draw_label(
            draw, b["x"], b["y"], b["label"], b["lx"], b["ly"],
            PALETTE.get(b.get("color", "blue"), PALETTE["blue"]),
            font_lbl, font_num, with_badge=True, num=str(b.get("num", "")),
        )

    card = cfg.get("card")
    if card:
        cx, cy, cw, ch = card["x"], card["y"], card["w"], card["h"]
        draw.rounded_rectangle(
            (cx, cy, cx + cw, cy + ch),
            radius=8,
            fill=(248, 250, 252),
            outline=(59, 130, 246),
            width=3,
        )
        t_font = load_font(18, bold=True)
        h_font = load_font(14, bold=True)
        b_font = load_font(13, bold=False)
        draw.text((cx + 14, cy + 12), card.get("title", ""), fill=PALETTE["blue"], font=t_font)
        yy = cy + 48
        for line in card.get("lines", []):
            if not line:
                yy += 8
                continue
            if line.startswith("●"):
                draw.text((cx + 14, yy), line, fill=PALETTE["red"], font=h_font)
                yy += 24
            elif line[0].isdigit() and "." in line[:3]:
                draw.text((cx + 14, yy), line, fill=(15, 23, 42), font=h_font)
                yy += 24
            else:
                draw.text((cx + 14, yy), line, fill=(30, 41, 59), font=b_font)
                yy += 22

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    print(f"Saved annotated schematic: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Annotate circuit schematics with numbered probe points.")
    parser.add_argument("--config", help="Path to JSON annotation config")
    parser.add_argument("--grid", help="Overlay 50px/100px coordinate grid on an input image")
    parser.add_argument("--out", help="Output PNG path when using --grid")
    args = parser.parse_args()

    if args.grid:
        in_img = pathlib.Path(args.grid).resolve()
        out_img = pathlib.Path(args.out).resolve() if args.out else in_img.with_name(f"{in_img.stem}_grid.png")
        draw_grid(in_img, out_img)
    elif args.config:
        annotate(pathlib.Path(args.config).resolve())
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
