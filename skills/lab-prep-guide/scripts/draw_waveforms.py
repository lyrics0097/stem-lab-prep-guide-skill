"""Generate a 4-panel dark-screen oscilloscope waveform reference strip (1200x430 PNG).

Usage:
    python draw_waveforms.py --preset opamp --out ./opamp_waveforms.png
    python draw_waveforms.py --preset emitter-follower --out ./ef_waveforms.png

Dependencies:
    pip install pillow
"""
from __future__ import annotations

import argparse
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        "/System/Library/Fonts/PingFang.ttc",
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


def render_waveforms(preset: str, out_path: pathlib.Path) -> None:
    w, h = 1200, 430
    img = Image.new("RGB", (w, h), (248, 250, 252))
    draw = ImageDraw.Draw(img)

    t_font = load_font(15, bold=True)
    s_font = load_font(12, bold=False)

    if preset == "emitter-follower":
        titles = [
            "① 底部削平：截止失真（Q 点偏低）",
            "② 顶部削平：饱和失真（Q 点偏高）",
            "③ 最佳 Q 点：上下圆润对称不失真",
            "④ 输入/输出同相：幅度几乎相等",
        ]
        descs = [
            "负半周被削平 → 适当调大偏置电流\n或先调小信号源输入幅度",
            "正半周被削平 → 适当调小偏置电流\n让静态工作点回到中点附近",
            "空载调至上下同时微削后略减输入\n随后锁死电位器 Rw 不再改动",
            "黄=CH1 输入 ui   蓝=CH2 输出 uo\n波峰对波峰（0° 同相），Av ≈ 0.95~0.99",
        ]
    else:
        titles = [
            "① 反相比例：输出反相、放大 10 倍",
            "② X-Y 传输特性（反 Z 形）",
            "③ 积分电路：方波进 → 三角波出",
            "④ 输出饱和：顶部与底部被削平",
        ]
        descs = [
            "黄=CH1 输入 ui (0.5V)  蓝=CH2 输出 uo\n波峰对波谷（相差 180°），幅度约 10 倍",
            "切换 X-Y 模式：横轴=ui，纵轴=uo\n中间斜率 ≈ −10，两端变平即饱和区",
            "黄=±1V 1kHz 方波   蓝=输出三角波\n输入为正向下斜，输入为负向上斜",
            "理论输出超出 ±11V 时钳位在 ±10.5V\n属 ±12V 双电源运放正常饱和现象",
        ]

    for i in range(4):
        sx = 20 + i * 295
        sy = 46
        sw = 275
        sh = 250
        cx = sx + sw / 2
        cy = sy + sh / 2

        draw.rounded_rectangle((sx, sy, sx + sw, sy + sh), radius=6, fill=(15, 23, 42))
        for gx in range(sx + 25, sx + sw, 25):
            draw.line([(gx, sy), (gx, sy + sh)], fill=(45, 58, 82), width=1)
        for gy in range(sy + 25, sy + sh, 25):
            draw.line([(sx, gy), (sx + sw, gy)], fill=(45, 58, 82), width=1)
        draw.line([(sx, cy), (sx + sw, cy)], fill=(100, 116, 139), width=2)

        ch1: list[tuple[float, float]] = []
        ch2: list[tuple[float, float]] = []

        if preset == "emitter-follower":
            for px in range(sw + 1):
                ph = (px / sw) * 4 * math.pi
                s = math.sin(ph)
                if i == 0:
                    v = max(-52.0, 92.0 * s)
                    ch2.append((sx + px, cy - v))
                elif i == 1:
                    v = min(52.0, 92.0 * s)
                    ch2.append((sx + px, cy - v))
                elif i == 2:
                    ch2.append((sx + px, cy - 84.0 * s))
                else:
                    ch1.append((sx + px, cy - 82.0 * s))
                    ch2.append((sx + px, cy - 76.0 * s))
        else:
            if i == 1:
                draw.line([(cx, sy), (cx, sy + sh)], fill=(100, 116, 139), width=2)
                for px in range(-128, 129, 2):
                    v = max(-92.0, min(92.0, -px * 1.55))
                    ch2.append((cx + px, cy - v))
            else:
                for px in range(sw + 1):
                    ph = (px / sw) * 4 * math.pi
                    s = math.sin(ph)
                    if i == 0:
                        ch1.append((sx + px, cy - 10.0 * s))
                        ch2.append((sx + px, cy + 88.0 * s))
                    elif i == 2:
                        sq = 1.0 if s >= 0 else -1.0
                        ch1.append((sx + px, cy - 68.0 * sq))
                        frac = (ph % (2 * math.pi)) / (2 * math.pi)
                        tri = (1.0 - 4.0 * frac) if frac < 0.5 else (-3.0 + 4.0 * frac)
                        ch2.append((sx + px, cy - 46.0 * tri))
                    else:
                        v = max(-82.0, min(82.0, 118.0 * s))
                        ch2.append((sx + px, cy - v))

        if len(ch1) > 1:
            draw.line(ch1, fill=(250, 204, 21), width=3)
        if len(ch2) > 1:
            draw.line(ch2, fill=(56, 189, 248), width=3)

        draw.text((sx, 14), titles[i], fill=(15, 23, 42), font=t_font)
        draw.multiline_text((sx, sy + sh + 12), descs[i], fill=(30, 41, 59), font=s_font, spacing=5)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    print(f"Saved oscilloscope waveform strip: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Draw 4-panel oscilloscope waveform reference PNG.")
    parser.add_argument("--preset", choices=["opamp", "emitter-follower"], default="opamp")
    parser.add_argument("--out", default="./waveforms.png", help="Output PNG file path")
    args = parser.parse_args()
    render_waveforms(args.preset, pathlib.Path(args.out).resolve())


if __name__ == "__main__":
    main()
