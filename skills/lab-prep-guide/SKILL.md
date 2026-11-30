---
name: lab-prep-guide
description: >-
  Generate beginner-proof benchtop electronics & circuit lab preparation manuals and print-ready A4 PDFs (emitter follower, common-emitter amplifier, op-amp arithmetic/filter/oscillator circuits, differential & power amplifiers). Takes user-provided lab manual PDFs and course slides as input and produces numbered test-point probe diagrams, instrument hookup cheat tables ("where black clip / red probe goes & what to read"), 4-panel oscilloscope waveform comparisons, step-by-step wiring workflows, simulated reference data tables, troubleshooting guides, and pre-lab derivations.
---

# Benchtop Electronics Lab Prep Guide & A4 PDF Generator

Generate clear, step-by-step physical circuit lab preparation guides and print-ready A4 PDFs from your own course lab manual (PDF) and lecture slides (PPT/PPTX/PDF).

Reference layout templates bundled in this skill:
- `examples/emitter-follower.md` — Classic BJT emitter follower lab manual template
- `examples/opamp-basic.md` — Classic μA741 operational amplifier operations template (with simulated reference values & saturation callouts)
- `examples/sample_probe_cfg.json` — Sample JSON configuration for `scripts/annotate_probes.py`

All helper scripts are cross-platform Python scripts located in `scripts/`. Save final manuals and PDFs to the user's chosen output folder (defaulting to `./lab_output/`).

---

## Stage 1: Source Material Extraction (Read Originals, Never Guess)

### 1.1 Lab Manual PDF (Including Scanned Image-Only PDFs)
- Many lab manuals are scanned PDFs with no text layer. Use `scripts/render_guide_pages.py` (requires `pip install pymupdf`) to render pages as crisp 1300px-wide PNGs and inspect them visually:
  ```bash
  # Generate 8-up contact sheets first to locate target page numbers
  python scripts/render_guide_pages.py --pdf ./lab_manual.pdf --out ./guide_pages --sheets

  # Render specific 1-based PDF pages at 1300px width
  python scripts/render_guide_pages.py --pdf ./lab_manual.pdf --out ./guide_pages 19 20 21 22
  ```
- Extract directly from the rendered pages: experiment objectives, exact schematic component values, step-by-step procedure, **table numbers / column headers / given input values**, pre-lab questions, report requirements, and safety notes.
- Optionally keep a local `guide_index.md` in your workspace mapping experiment names to PDF page ranges for reuse across a semester.

### 1.2 Course Slides (PPT / PPTX / PDF)
- For `.pptx` files, extract text and embedded images in pure cross-platform Python using `python-pptx` or `zipfile` (`ppt/media/*`), or export slides to PNGs via LibreOffice (`soffice --headless --convert-to pdf`) / PowerPoint.
- For embedded lecture audio (optional), you can offload transcription to a cloud GPU using a companion Whisper/Colab skill, or explicitly note in a `> [!NOTE]` callout if audio was skipped.

### 1.3 Cross-Check Discrepancies
- List every discrepancy between the lab manual and the slides (resistor/capacitor values, table numbering, added/omitted sub-experiments) in a `> [!IMPORTANT]` callout at the very top of the guide, reminding the student to **verify component labels on the actual lab breadboard/trainer kit** and follow the lab manual's table numbering when filling out reports.

---

## Stage 2: Visual Assets (Cross-Platform Python + Pillow)

### 2.1 Numbered Probe-Point Diagram (`scripts/annotate_probes.py`)
1. Inspect the extracted schematic PNG (optionally overlay a 50px/100px coordinate grid first using `--grid` mode) to find exact pixel coordinates of key test points (`①` input, `②`/`③` pins, `④` output, power rails, `GND`, trimpots).
2. Create a JSON configuration following `examples/sample_probe_cfg.json` and run:
   ```bash
   python scripts/annotate_probes.py --config ./probe_cfg.json
   ```
   - Color convention: **red** = input / power rails, **purple** = IC pins or DC test points, **blue** = output, **black** = GND, **green** = adjustable potentiometer, **orange** = wiring/operation callout notes.
   - Use `"covers": [[x, y, w, h], ...]` to cleanly mask cluttered original captions and place a structured `"card"` quick-reference panel on the side.
3. **Visual QA**: Always inspect the generated PNG to ensure badges do not obscure components, labels do not overlap, and card lines do not overflow.

### 2.2 4-Panel Oscilloscope Waveform Reference (`scripts/draw_waveforms.py`)
- Generate a dark-screen 4-panel oscilloscope comparison strip (`1200x430`) showing expected waveforms and distortion/saturation signatures:
  ```bash
  # Op-amp preset (inverting gain / X-Y transfer / integrator / saturation clipping)
  python scripts/draw_waveforms.py --preset opamp --out ./opamp_waveforms.png

  # Emitter-follower preset (cutoff clipping / saturation clipping / optimal sine / in-phase CH1+CH2)
  python scripts/draw_waveforms.py --preset emitter-follower --out ./ef_waveforms.png
  ```
- For custom experiments (filters, oscillators, differential amps, OTL power amps), customize the waveform curves, panel titles, and descriptions in `draw_waveforms.py`.

---

## Stage 3: Manual Authoring (Markdown + LaTeX)

Follow this proven 7-section structure (see `examples/emitter-follower.md` and `examples/opamp-basic.md`):

1. **Opening Callouts**:
   - `> [!IMPORTANT]` — Source cross-check summary and any component/table discrepancies.
   - `> [!NOTE]` — Clear disclosure that orange numbers (`<span class="sim">...</span>`) are **simulated reference values for sanity-checking only** and must not be copied as real measurements.
2. **Section 1 — Fundamentals First**: IC pinout diagram (with notch orientation and burn-out warnings), dual-rail power supply hookup (`±12 V` / `+12 V`), and key circuit topology equations.
3. **Section 2 — Test Points & Instrument Hookup Cheat Sheet**:
   - Annotated probe-point map (`①②③...`)
   - Unified instrument table: `Instrument | Used In | Black Clip / COM | Red Clip / Probe | Dial Settings & What to Read`
   - 4-panel oscilloscope waveform comparison image
4. **Section 3 — Step-by-Step Procedure**:
   - A `mermaid flowchart LR` overview (automatically converted by `build_pdf.py` into crisp print-safe flow boxes)
   - Every sub-step explicitly follows: **Wiring change → Theoretical equation → Which test point to probe → Which instrument to watch → Expected reading**
5. **Section 4 — Data Tables & Reference Values**:
   - Match the lab manual's exact table headers and given input conditions.
   - Use **two-tier data provenance**:
     1. If the user already provides real measured data from their course lab archive, adopt it directly and cite the source file.
     2. Otherwise, synthesize realistic reference values with ~1%–5% component tolerance only on measured columns (keep nominal inputs exact; clamp op-amp outputs exceeding `±10.5 V` on `±12 V` rails and mark `（饱和 / Saturated）`), highlighted in orange via `<span class="sim">...</span>`.
6. **Section 5 — Safety & Troubleshooting Table**: `Symptom | Likely Cause | Fix` (covering IC heating, output stuck at rails, zero output, missing common ground, offset drift).
7. **Section 6 — Pre-Lab Questions & Report Checklist**: Complete step-by-step derivations matching the lab manual's numbering, plus error-analysis and waveform-plotting pointers.

Writing hygiene: use LaTeX (`$...$` / `$$...$$`) for equations, keep signs and units explicit, and clearly separate AC RMS measurements (AC millivoltmeter / oscilloscope) from DC measurements (multimeter `DCV`).

---

## Stage 4: Export Print-Ready A4 PDF

```bash
python scripts/build_pdf.py ./lab_manual.md ./lab_output/experiment_guide.pdf
```

- **Dependencies**: `pip install markdown` plus a local Chromium-based browser (Microsoft Edge, Google Chrome, or Chromium — auto-detected across Windows, macOS, and Linux, or pass `--browser /path/to/browser`). Use `--html-only` to generate standalone HTML without invoking a headless browser.
- **KaTeX rendering**: Uses KaTeX auto-render (CDN by default; pass `--katex-dir <local_katex_folder>` for 100% offline rendering).
- **Mandatory Visual QA**: `build_pdf.py` also captures a full-page `*_preview.png` screenshot when a headless browser is used. Always inspect the preview PNG to verify math equations, tables, alerts, flow boxes, and embedded images rendered cleanly without clipping.
