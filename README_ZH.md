# 实体电子电路实验课前预习手册与 A4 PDF 生成技能（`stem-lab-prep-guide-skill`）

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-agentskills.io-6366f1.svg)](https://agentskills.io)
[![Print-Ready A4 PDF](https://img.shields.io/badge/Output-Print--Ready%20A4%20PDF-0ea5e9.svg)](#核心特性)
[![Cross-Platform Python](https://img.shields.io/badge/Python-3.10%2B%20Cross--Platform-3776ab.svg)](#目录结构与跨平台脚本)

> **维护声明（按现状开源发布）**
>
> 本仓库基于 MIT 协议**按现状免费开源分享**，仅供社区学习参考与自主二次改造。仓库已主动关闭 Issues、Discussions、Wiki 与 Projects，不提供持续维护承诺或工单支持；欢迎直接 Fork 按自身实验课程需求自由定制。

[English Documentation (README.md)](./README.md)

一套自包含、遵循 `agentskills.io` 开放规范的 **实体电子/电路实验课前预习实操手册 Agent Skill**。将用户自己的扫描版实验指导书 PDF 与课程课件，自动加工为新手也能一次接对线的 **实验台实操手册与美化 A4 打印版 PDF** —— 包含 **电路测试点编号标注图（`①②③...`）**、**“黑夹/红表笔插哪里、拧哪档、看什么”仪器速查表**、**4 格示波器波形对照图**、**分步接线流程图**、**带运放饱和提示的参考数据表** 与 **现场排障速查清单**。

---

## 效果预览

以下预览图均由本仓库自带跨平台脚本与通用模板纯代码生成，不含任何隐私信息与外部后端依赖。

### 1. 电路测试点编号标注图与仪器插孔一图速查卡

![电路测试点编号标注图预览](assets/preview-probe-map.png)
*按颜色区分的测试点圆圈编号（红=输入/电源、紫=芯片管脚、蓝=输出、黑=公共地 GND、绿=调零电位器）+ 右侧“仪器插哪里”速查卡，告别实验台找孔焦虑。*

### 2. 美化 A4 打印版实验手册与 4 格示波器波形对照图

![美化 A4 实验手册与示波器波形预览](assets/preview-pdf-manual.png)
*自带彩色警示框、打印安全版横向步骤流程图、KaTeX 数学公式、橙色模拟参考数据表（标注饱和区）以及 4 格深色示波器典型波形对照图。*

---

## 快速安装

### 一行命令安装（推荐 · 兼容 `agentskills.io` 生态）

```bash
npx skills add lyrics0097/stem-lab-prep-guide-skill
```

原生兼容 **Qoder**、**Claude Code**、**Cursor**、**Codex**、**GitHub Copilot** 与 **Gemini CLI** 等遵循 `agentskills.io` 开放规范的 AI 助手。

<details>
<summary><strong>手动克隆安装（<code>git clone</code>）</strong></summary>

```bash
git clone https://github.com/lyrics0097/stem-lab-prep-guide-skill.git

# 以 Qoder CLI / IDE 为例
mkdir -p .qoder/skills
cp -r stem-lab-prep-guide-skill/skills/lab-prep-guide .qoder/skills/
```

其他代理请将 `skills/lab-prep-guide` 复制到 `.claude/skills/`、`.cursor/skills/` 或 `.codex/skills/`。

</details>

### 可选 Python 脚本依赖

```bash
pip install markdown pillow pymupdf
```

---

## 核心特性

- **扫描版指导书高清拆页（`render_guide_pages.py`）**：针对没有文字层的扫描版 PDF，先输出 8 页一图的缩略总览图快速定位页码，再导出 1300px 高清单页供 AI 逐页看图核对元件值与表号，杜绝凭经验瞎编参数。
- **跨平台测试点标注工具（`annotate_probes.py`）**：纯 Python + Pillow 实现，支持 `--grid` 先铺 50px/100px 坐标网格取点，再按 JSON 配置批量绘制 `①②③...` 彩色编号圆圈、引线框与右侧“仪器插哪里”速查卡（Windows / macOS / Linux 通用）。
- **4 格示波器波形对照图（`draw_waveforms.py`）**：内置 `opamp`（反相放大 / X-Y 反 Z 传输特性 / 积分三角波 / 饱和削波）与 `emitter-follower`（截止失真 / 饱和失真 / 最佳 Q 点 / 同相跟随）双预设，一眼分辨正常波形与失真。
- **一键美化 A4 PDF 导出（`build_pdf.py`）**：自动探测本机 Edge / Chrome / Chromium，将 GitHub 提示框（`[!IMPORTANT]` / `[!WARNING]`）与 `mermaid` 流程图转为打印安全版 HTML，保护 KaTeX 公式并输出整页质检预览图（支持 `--html-only` 与 `--katex-dir` 100% 离线渲染）。
- **内置两大经典模板（`examples/`）**：附带脱敏泛化的 **射极跟随器（`emitter-follower.md`）** 与 **μA741 集成运放基本运算电路（`opamp-basic.md`）** 完整版式范例。

---

## 目录结构与跨平台脚本

```text
stem-lab-prep-guide-skill/
├── LICENSE
├── README.md
├── README_ZH.md
├── assets/
│   ├── preview-probe-map.png                  # 电路测试点编号标注与仪器速查卡预览
│   └── preview-pdf-manual.png                 # A4 打印版实验手册与 4 格示波器波形预览
└── skills/
    └── lab-prep-guide/
        ├── SKILL.md                           # 4 阶段实体实验预习手册生成工作流
        ├── examples/
        │   ├── emitter-follower.md            # 经典射极跟随器预习手册版式范例
        │   ├── opamp-basic.md                 # 经典 μA741 运放运算电路版式范例
        │   └── sample_probe_cfg.json          # 测试点标注 JSON 配置示例
        └── scripts/
            ├── render_guide_pages.py          # 扫描版 PDF 缩略总览与单页高清渲染
            ├── annotate_probes.py             # 坐标网格 + 测试点圆圈标注 + 仪器速查卡
            ├── draw_waveforms.py              # 4 格深色示波器波形对照图生成器
            └── build_pdf.py                   # Markdown + KaTeX + 流程图 -> 美化 HTML / A4 PDF
```

---

## 使用示例

```text
请使用 lab-prep-guide 技能，读取 ./my_lab_manual.pdf 的第 19~23 页，
为「集成运放基本运算电路」生成一份手把手课前预习实操手册。
使用 scripts/draw_waveforms.py 生成示波器波形对照图，
并用 scripts/build_pdf.py 导出美化 A4 PDF。
```

也可随时单独运行附带的跨平台 Python 脚本：

```bash
# 生成 4 格运放示波器波形对照图
python skills/lab-prep-guide/scripts/draw_waveforms.py --preset opamp --out ./opamp_waveforms.png

# 将 Markdown 实验手册导出为 A4 PDF（加 --html-only 可仅生成美化 HTML）
python skills/lab-prep-guide/scripts/build_pdf.py skills/lab-prep-guide/examples/opamp-basic.md ./opamp_guide.pdf
```

---

## 理工科 AI 学习工具箱（姊妹开源仓）

可与 [lyrics0097](https://github.com/lyrics0097) 维护的同系列开源 Agent Skills 搭配使用：

- **[`stem-circuit-notes-skill`](https://github.com/lyrics0097/stem-circuit-notes-skill)** — 理工科靶向自学与课堂笔记技能：支持 **国标 GB/T 4728 / IEEE 纯 SVG 矢量电路图**、**纯 CSS 三合一离线复习看板**、**`localStorage` 交互式随堂测验错题本** 与 `<50ms` 确定性质量门禁（理论学习 + 考前刷题）。
- **[`cloud-gpu-agent-skills`](https://github.com/lyrics0097/cloud-gpu-agent-skills)** — 双云端免费 GPU / TPU 调度技能包（`colab-operator` + `kaggle-gpu-operator`），可用于云端 T4 高精度 Whisper 课件语音转写与深度学习训练加速。

---

## 开源协议

MIT License — Copyright (c) 2026 [lyrics0097](https://github.com/lyrics0097)。
