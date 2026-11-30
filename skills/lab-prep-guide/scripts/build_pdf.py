"""Convert a lab preparation manual Markdown file into styled HTML and print-ready A4 PDF.

Usage:
    python build_pdf.py <manual.md> <output.pdf> [--keep-html] [--html-only]
                        [--browser <path>] [--katex-dir <local_dir>] [--no-preview]

Features:
  * GitHub-style alerts (> [!IMPORTANT] / [!WARNING] / [!NOTE] / [!TIP]) -> colored callout cards
  * ```mermaid flowchart``` blocks -> print-safe horizontal HTML step flow diagrams
  * $...$ / $$...$$ math blocks protected from Markdown parsing and rendered via KaTeX
  * Relative and local image paths resolved cleanly to local file URIs via Path.as_uri()

Dependencies:
  * Python 3.10+ and `pip install markdown`
  * Optional for PDF/preview export: Microsoft Edge, Google Chrome, or Chromium
"""
from __future__ import annotations

import argparse
import html
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

import markdown

EXT = ["tables", "fenced_code", "md_in_html"]

CSS = """
@page { size: A4; margin: 13mm 12mm; }
body {
  font-family: 'Microsoft YaHei', 'PingFang SC', 'Noto Sans CJK SC', 'Segoe UI', sans-serif;
  font-size: 10.5pt;
  line-height: 1.65;
  color: #1e293b;
  max-width: 820px;
  margin: 0 auto;
}
h1 {
  text-align: center;
  font-size: 20pt;
  color: #ffffff;
  background: linear-gradient(90deg, #1d4ed8, #0ea5e9);
  padding: 12px 16px;
  border-radius: 8px;
  margin: 0 0 14px;
}
h2 {
  font-size: 14.5pt;
  color: #1d4ed8;
  border-left: 6px solid #1d4ed8;
  padding: 4px 10px;
  margin-top: 22px;
  background: #eff6ff;
  page-break-after: avoid;
}
h3 {
  font-size: 12pt;
  color: #0f766e;
  margin-top: 16px;
  border-bottom: 1px dashed #99f6e4;
  padding-bottom: 2px;
  page-break-after: avoid;
}
h4 {
  font-size: 10.8pt;
  color: #7c3aed;
  margin: 12px 0 4px;
  page-break-after: avoid;
}
img {
  max-width: 100%;
  display: block;
  margin: 8px auto;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  page-break-inside: avoid;
}
img.half { max-width: 70%; }
table {
  border-collapse: collapse;
  width: 100%;
  margin: 8px 0;
  font-size: 9.5pt;
  page-break-inside: avoid;
}
th {
  background: #1d4ed8;
  color: #ffffff;
  padding: 6px;
  border: 1px solid #1e3a8a;
}
td {
  padding: 6px;
  border: 1px solid #cbd5e1;
  vertical-align: top;
}
tr:nth-child(even) td { background: #f8fafc; }
td.sim, span.sim { color: #b45309; font-weight: bold; }
.alert {
  border-radius: 6px;
  padding: 8px 12px;
  margin: 10px 0;
  page-break-inside: avoid;
}
.alert p, .alert ul, .alert ol { margin: 3px 0; }
.alert .at { font-weight: bold; margin-bottom: 2px; }
.imp { background: #eff6ff; border-left: 5px solid #2563eb; }
.imp .at { color: #2563eb; }
.warn { background: #fef2f2; border-left: 5px solid #dc2626; }
.warn .at { color: #dc2626; }
.note { background: #f0fdf4; border-left: 5px solid #16a34a; }
.note .at { color: #16a34a; }
.tip { background: #fffbeb; border-left: 5px solid #d97706; }
.tip .at { color: #d97706; }
hr { border: none; border-top: 2px solid #e2e8f0; margin: 16px 0; }
code {
  background: #f1f5f9;
  padding: 1px 4px;
  border-radius: 3px;
  font-family: Consolas, 'JetBrains Mono', monospace;
  color: #be123c;
}
.flow {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 4px;
  margin: 10px 0;
  page-break-inside: avoid;
}
.flow .step {
  background: #dbeafe;
  border: 2px solid #3b82f6;
  border-radius: 8px;
  padding: 6px 8px;
  text-align: center;
  font-size: 8.5pt;
  font-weight: bold;
  color: #1e3a8a;
  max-width: 135px;
}
.flow .arrow { color: #3b82f6; margin: 0 2px; font-weight: bold; }
a { color: #2563eb; text-decoration: none; }
li { margin: 2px 0; }
.katex-display { margin: 6px 0; }
"""

ALERT_STYLE = {
    "IMPORTANT": ("imp", "重要 / IMPORTANT"),
    "WARNING": ("warn", "注意 / WARNING"),
    "CAUTION": ("warn", "警告 / CAUTION"),
    "NOTE": ("note", "说明 / NOTE"),
    "TIP": ("tip", "提示 / TIP"),
}


def find_browser(explicit: str | None = None) -> str | None:
    """Locate a Chromium-based browser across Windows, macOS, and Linux."""
    if explicit:
        p = pathlib.Path(explicit)
        return str(p) if p.is_file() else shutil.which(explicit)

    candidates = [
        os.environ.get("LAB_PREP_BROWSER"),
        shutil.which("msedge"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for c in candidates:
        if c and pathlib.Path(c).is_file():
            return str(c)
    return None


def mermaid_to_flow(match: re.Match[str]) -> str:
    labels: list[str] = []
    for node in re.findall(r'\w+\s*\[\s*"?(.*?)"?\s*\]', match.group(1)):
        if node not in labels:
            labels.append(node)
    steps = '<span class="arrow">▶</span>'.join(
        f'<div class="step">{html.escape(t)}</div>' for t in labels
    )
    return f'\n\n<div class="flow">{steps}</div>\n\n'


def alert_block(match: re.Match[str]) -> str:
    lines = match.group(0).rstrip("\n").split("\n")
    k = re.match(r">\s*\[!(\w+)\]", lines[0])
    if not k:
        return match.group(0)
    body = "\n".join(re.sub(r"^>\s?", "", ln) for ln in lines[1:])
    body = re.sub(r"([^\n])\n(\s*(?:\d+\.|[-*]) )", r"\1\n\n\2", body, count=1)
    cls, title = ALERT_STYLE.get(k.group(1).upper(), ("note", "说明 / NOTE"))
    return f'\n<div class="alert {cls}" markdown="1"><div class="at">{title}</div>\n\n{body}\n\n</div>\n\n'


def build_html(
    md_text: str,
    base_dir: pathlib.Path | None = None,
    katex_dir: pathlib.Path | None = None,
) -> str:
    md_text = re.sub(r"```mermaid\s*\n(.*?)```", mermaid_to_flow, md_text, flags=re.S)
    store: list[str] = []

    def keep(m: re.Match[str]) -> str:
        store.append(m.group(0))
        return f"@@MATH{len(store) - 1}@@"

    md_text = re.sub(r"\$\$.*?\$\$", keep, md_text, flags=re.S)
    md_text = re.sub(r"(?<![\\$])\$[^$\n]+?\$", keep, md_text)
    md_text = re.sub(r"(?:^>.*(?:\n|$))+", alert_block, md_text, flags=re.M)

    def resolve_img(m: re.Match[str]) -> str:
        alt, raw_path = m.group(1), m.group(2).strip()
        if raw_path.startswith(("http://", "https://", "data:", "file://")):
            return m.group(0)
        p = pathlib.Path(raw_path)
        if not p.is_absolute() and base_dir is not None:
            p = (base_dir / p).resolve()
        if p.exists():
            return f"![{alt}]({p.as_uri()})"
        return m.group(0)

    md_text = re.sub(r"!\[(.*?)\]\((.*?)\)", resolve_img, md_text)
    body = markdown.markdown(md_text, extensions=EXT)
    for i, s in enumerate(store):
        body = body.replace(f"@@MATH{i}@@", html.escape(s, quote=False))

    if katex_dir is not None and katex_dir.is_dir():
        css_href = (katex_dir / "katex.min.css").resolve().as_uri()
        js_src = (katex_dir / "katex.min.js").resolve().as_uri()
        ar_src = (katex_dir / "contrib" / "auto-render.min.js").resolve().as_uri()
    else:
        css_href = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css"
        js_src = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"
        ar_src = "https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"

    return (
        '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        "<title>Lab Prep Manual</title>"
        f'<link rel="stylesheet" href="{css_href}">'
        f'<script src="{js_src}"></script>'
        f'<script src="{ar_src}"></script>'
        f"<style>{CSS}</style></head><body>{body}"
        "<script>document.addEventListener('DOMContentLoaded',function(){"
        "if(typeof renderMathInElement==='function'){"
        "renderMathInElement(document.body,{delimiters:["
        "{left:'$$',right:'$$',display:true},"
        "{left:'$',right:'$',display:false}"
        "],throwOnError:false});}});</script></body></html>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Export lab prep Markdown to styled HTML and A4 PDF.")
    parser.add_argument("src", help="Input Markdown file path")
    parser.add_argument("out", help="Output PDF path (or HTML path when --html-only is set)")
    parser.add_argument("--keep-html", action="store_true", help="Keep intermediate HTML next to output")
    parser.add_argument("--html-only", action="store_true", help="Write HTML only without running headless browser")
    parser.add_argument("--browser", help="Explicit path to Edge/Chrome/Chromium binary")
    parser.add_argument("--katex-dir", help="Optional local KaTeX directory for 100%% offline math rendering")
    parser.add_argument("--no-preview", action="store_true", help="Skip full-page PNG preview capture")
    args = parser.parse_args()

    src = pathlib.Path(args.src).resolve()
    out_path = pathlib.Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    katex_dir = pathlib.Path(args.katex_dir).resolve() if args.katex_dir else None

    rendered_html = build_html(src.read_text(encoding="utf-8"), base_dir=src.parent, katex_dir=katex_dir)

    if args.html_only:
        html_out = out_path if out_path.suffix.lower() == ".html" else out_path.with_suffix(".html")
        html_out.write_text(rendered_html, encoding="utf-8")
        print(f"HTML: {html_out} ({html_out.stat().st_size} bytes)")
        return

    browser = find_browser(args.browser)
    if not browser:
        fallback = out_path.with_suffix(".html")
        fallback.write_text(rendered_html, encoding="utf-8")
        print(f"[WARN] No Edge/Chrome/Chromium binary found. Saved HTML to: {fallback}", file=sys.stderr)
        sys.exit(2)

    work = pathlib.Path(tempfile.gettempdir()) / "lab_prep_guide"
    work.mkdir(parents=True, exist_ok=True)
    html_path = (out_path.with_suffix(".html") if args.keep_html else work / f"{out_path.stem}.html")
    html_path.write_text(rendered_html, encoding="utf-8")

    uri = html_path.resolve().as_uri()
    profile_dir = work / "browser_headless_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)
    common = [
        browser,
        f"--user-data-dir={profile_dir}",
        "--headless",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--allow-file-access-from-files",
        "--virtual-time-budget=5000",
    ]
    subprocess.run(
        common + ["--no-pdf-header-footer", f"--print-to-pdf={out_path}", uri],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=120,
        check=False,
    )
    if not out_path.is_file():
        print("[ERROR] Headless browser failed to produce PDF.", file=sys.stderr)
        sys.exit(1)

    print(f"PDF: {out_path} ({out_path.stat().st_size} bytes)")
    if not args.no_preview:
        shot = work / f"{out_path.stem}_preview.png"
        subprocess.run(
            common + ["--window-size=900,2600", f"--screenshot={shot}", uri],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=120,
            check=False,
        )
        if shot.is_file():
            print(f"Preview PNG: {shot}")

    if not args.keep_html:
        html_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
