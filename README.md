# STEM Benchtop Lab Prep Guide Skill (`stem-lab-prep-guide-skill`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-agentskills.io-6366f1.svg)](https://agentskills.io)
[![Print-Ready A4 PDF](https://img.shields.io/badge/Output-Print--Ready%20A4%20PDF-0ea5e9.svg)](#features)
[![Cross-Platform Python](https://img.shields.io/badge/Python-3.10%2B%20Cross--Platform-3776ab.svg)](#bundled-cross-platform-scripts)

> **Maintenance Policy (Released As-Is)**
>
> This repository is shared freely under the MIT License **as-is** for community reference and self-hosted customization. Issues, Discussions, Wiki, and Projects are intentionally disabled, and there is no active maintenance commitment or support SLA. Feel free to fork and adapt it for your own electronics lab courses.

[中文文档 (README_ZH.md)](./README_ZH.md)

A self-contained **Agent Skill** (`agentskills.io` standard) that turns scanned electronics lab manuals (PDF) and lecture slides into **beginner-proof benchtop lab preparation guides and print-ready A4 PDFs** — complete with **numbered test-point probe maps (`①②③...`)**, **"where the black clip & red probe go" instrument hookup cheat sheets**, **4-panel oscilloscope waveform comparisons**, **step-by-step wiring workflows**, **reference data tables with saturation callouts**, and **troubleshooting checklists**.

---

## Visual Preview

All visuals below are programmatically generated from the bundled scripts and templates with zero private course files or external backends.

### 1. Numbered Test-Point Circuit Map & Instrument Hookup Cheat Card

![Numbered Probe-Point Map Preview](assets/preview-probe-map.png)
*Color-coded probe badges (`①–⑧`: red = input/power, purple = IC pins, blue = output, black = GND, green = trimpot) paired with a side-by-side "Where Every Clip & Probe Goes" quick-reference card.*

### 2. Print-Ready A4 Lab Prep Manual & 4-Panel Oscilloscope Waveform Strip

![A4 Lab Prep Manual and Oscilloscope Preview](assets/preview-pdf-manual.png)
*Styled A4 HTML/PDF output featuring GitHub-style safety callouts, print-safe workflow boxes, LaTeX/KaTeX equations, tolerance-annotated reference tables (with op-amp saturation warnings), and a 4-panel dark-screen oscilloscope waveform reference.*

---

## Quick Installation

### One-Line Install (Recommended — `agentskills.io` Compatible)

```bash
npx skills add lyrics0097/stem-lab-prep-guide-skill
```

Natively compatible with **Qoder**, **Claude Code**, **Cursor**, **Codex**, **GitHub Copilot**, **Gemini CLI**, and any AI coding assistant supporting `agentskills.io`.

<details>
<summary><strong>Manual Installation via <code>git clone</code></strong></summary>

```bash
git clone https://github.com/lyrics0097/stem-lab-prep-guide-skill.git

# Example for Qoder CLI / IDE
mkdir -p .qoder/skills
cp -r stem-lab-prep-guide-skill/skills/lab-prep-guide .qoder/skills/
```

For other agents, copy `skills/lab-prep-guide` into `.claude/skills/`, `.cursor/skills/`, or `.codex/skills/`.

</details>

### Optional Python Dependencies for Bundled Helper Scripts

```bash
pip install markdown pillow pymupdf
```

---

## Features

- **Scanned Lab Manual Extraction (`render_guide_pages.py`)**: Converts image-only scanned lab manual PDFs into 8-up contact sheets (for fast page discovery) and crisp 1300px single-page PNGs so your AI agent reads exact component values and table numbers directly instead of hallucinating.
- **Numbered Probe Maps (`annotate_probes.py`)**: Cross-platform Pillow script that overlays a 50px/100px coordinate grid first (`--grid`), then renders clean numbered circular badges (`①②③...`), leader lines, callout notes, and a structured instrument hookup card from a single JSON config.
- **4-Panel Oscilloscope Waveform Reference (`draw_waveforms.py`)**: Cross-platform Pillow generator with built-in presets (`opamp` and `emitter-follower`) illustrating normal waveforms, phase inversion, X-Y transfer curves, integration ramps, and clipping/saturation signatures.
- **Print-Ready A4 PDF Exporter (`build_pdf.py`)**: Auto-detects Microsoft Edge, Google Chrome, or Chromium across Windows/macOS/Linux, converts GitHub Alerts (`[!IMPORTANT]`/`[!WARNING]`/`[!TIP]`) and `mermaid` flowcharts into print-safe HTML, protects KaTeX math blocks, and captures a full-page verification PNG (also supports `--html-only` and `--katex-dir` for 100% offline use).
- **Classic Reference Templates (`examples/`)**: Includes complete sanitized templates for a **BJT Emitter Follower** (`emitter-follower.md`) and **μA741 Op-Amp Arithmetic Circuits** (`opamp-basic.md`).

---

## Bundled Cross-Platform Scripts

```text
stem-lab-prep-guide-skill/
├── LICENSE
├── README.md
├── README_ZH.md
├── assets/
│   ├── preview-probe-map.png                  # Numbered test-point schematic & hookup card preview
│   └── preview-pdf-manual.png                 # Print-ready A4 manual & 4-panel scope preview
└── skills/
    └── lab-prep-guide/
        ├── SKILL.md                           # 4-stage benchtop lab prep workflow & rules
        ├── examples/
        │   ├── emitter-follower.md            # Classic BJT emitter follower template
        │   ├── opamp-basic.md                 # Classic uA741 op-amp operations template
        │   └── sample_probe_cfg.json          # Sample probe annotation JSON config
        └── scripts/
            ├── render_guide_pages.py          # Scanned PDF -> contact sheets / 1300px PNGs
            ├── annotate_probes.py             # Coordinate grid + numbered probe badges + hookup card
            ├── draw_waveforms.py              # 4-panel dark-screen oscilloscope waveform generator
            └── build_pdf.py                   # Markdown + KaTeX + Mermaid -> styled HTML / A4 PDF
```

---

## Usage Example

```text
Use the lab-prep-guide skill with ./my_lab_manual.pdf (pages 19-23) to create
a step-by-step benchtop prep guide for the Op-Amp Inverting & Summing Amplifier lab.
Generate a 4-panel oscilloscope reference image with scripts/draw_waveforms.py,
write the full manual in Markdown, and export an A4 PDF with scripts/build_pdf.py.
```

Run the bundled scripts directly anytime:

```bash
# Generate 4-panel oscilloscope waveform strip
python skills/lab-prep-guide/scripts/draw_waveforms.py --preset opamp --out ./opamp_waveforms.png

# Export Markdown manual to print-ready A4 PDF (or add --html-only)
python skills/lab-prep-guide/scripts/build_pdf.py skills/lab-prep-guide/examples/opamp-basic.md ./opamp_guide.pdf
```

---

## STEM AI Study Toolkit (Sister Repositories)

Pair this physical benchtop lab skill with its sister repositories by [lyrics0097](https://github.com/lyrics0097):

- **[`stem-circuit-notes-skill`](https://github.com/lyrics0097/stem-circuit-notes-skill)** — Exam-targeted STEM & analog electronics self-study skill featuring **GB/T 4728 & IEEE/IEC pure-SVG circuit schematics**, **pure-CSS offline review boards**, **`localStorage` interactive quizzes & mistake notebooks**, and a `<50ms` deterministic quality gate.
- **[`cloud-gpu-agent-skills`](https://github.com/lyrics0097/cloud-gpu-agent-skills)** — Dual-cloud free GPU/TPU offload skills (`colab-operator` + `kaggle-gpu-operator`) for accelerating Whisper lecture audio transcription and heavy ML/CV workloads.

---

## License

MIT License — Copyright (c) 2026 [lyrics0097](https://github.com/lyrics0097).
