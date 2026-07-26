---
title: Re-tuning \linespread to Re-fill the 1-Page Chinese CV After Content Edits (Measured Bisection)
date: 2026-07-27
category: developer-experience
module: cv-chinese-template
problem_type: developer_experience
component: development_workflow
severity: low
applies_when:
  - "Editing a Chinese-resume-template-work CV (ctexart, XeLaTeX, exactly 1 page) by adding or removing bullets/lines"
  - "The compiled PDF under-fills page 1 (large bottom whitespace) or spills to 2 pages after an edit"
related_components: [tooling]
tags: [linespread, xelatex, ctexart, chinese-cv, one-page-layout, pymupdf, bisection]
---

# Re-tuning \linespread to Re-fill the 1-Page Chinese CV After Content Edits (Measured Bisection)

## Context

The Chinese CVs from `Chinese-resume-template-work` (ctexart + XeLaTeX, 10pt, geometry top/bottom 1.2cm) are tuned to be **exactly 1 page and visually full** ("铺满") via a global `\linespread{}` in the preamble. Any content edit — deleting or adding a bullet — breaks that tuning: deletions leave a large bottom whitespace gap, additions spill to page 2. Re-tuning by guessing values is slow; the page-fill state must instead be measured and converged numerically.

## Guidance

**Acceptance criterion:** bottom remainder ≈ 40pt (the geometry bottom margin is ≈34pt), i.e. the last text line ends right at the margin. Under ≈35pt risks spilling to page 2 on the next tiny edit; over ≈55pt reads as visibly under-filled.

**Measure, don't eyeball** — quantify the bottom remainder with PyMuPDF (job conda env), the same render path as the visual-verification runbook:

```bash
source /d/Software/anaconda3/etc/profile.d/conda.sh && conda activate job
python -c "
import fitz
doc = fitz.open('main_<company>_<role>.pdf')
print('pages:', len(doc))
p = doc[0]
ymax = max(b[3] for b in p.get_text('blocks') if b[4].strip())
print('bottom margin pt:', round(p.rect.height - ymax, 1))
"
```

**Bisect `\linespread` in ~0.01 steps using the Edit tool** — never `sed` (GNU sed interprets `\l` in the replacement as a case-conversion escape and corrupts the line; recorded in memory/2026-07-23-dp-application-package.md). Recompile with `xelatex` after each step and re-measure.

**Calibration data (this template, 10pt, geometry 1.2cm):** slope ≈ **5.4pt of bottom remainder per 0.01 linespread step**, measured on `cv/main_DP_Technology_AI4S.tex` after removing ~3 rendered lines:

| `\linespread` | pages | bottom remainder |
|---|---|---|
| 1.16 | 1 | 81.6pt (under-filled) |
| 1.22 | 1 | 49.8pt |
| 1.23 | 1 | 44.3pt ✅ accepted |

Historical anchors with more content in the same file: 1.16 → 40pt (铺满), 1.19 → 铺满, 1.22 → overflow to 2 pages. So the safe band shifts with content volume — always re-measure, never reuse a previous value blindly.

**First-guess formula:** deficit ÷ 5.4 ≈ steps of 0.01 to add (e.g. 41.6pt deficit → +0.07~0.08 → try 1.22–1.23 from a 1.16 base). Note `\linespread` scales wrapped paragraph line height only; fixed `\vspace{...}` separators do not scale, so the true slope is slightly shallower than a pure linear estimate — expect to land within one 0.01 step of the guess.

## Why This Matters

The 1-page-and-full layout is a deliberate quality signal of these Chinese CVs; an under-filled page looks unfinished and a 2-page spill violates the template's hard 1-page limit. A measured bisection converges in 2–3 compile cycles instead of a dozen guesses, and the recorded slope turns future edits into a one-shot first guess. Guessing high also has an asymmetric cost: overflow to page 2 can push a trailing section heading onto the spill page unnoticed until the mandatory visual check.

## When to Apply

- After any content addition/removal in a `Chinese-resume-template-work`-based CV (bullets, skill lines, entries)
- When the CLAUDE.md compiled-PDF verification shows bottom whitespace obviously larger than the page margins, or a 2nd page appears
- Not for the moderncv/banking English CVs — those target exactly 2 pages and use `\needspace` / `\enlargethispage` instead

## Examples

Deleting the Vibe Coding bullet (3 rendered lines) plus shortening the skills line from `main_DP_Technology_AI4S.tex`: remainder went 40pt → 81.6pt at the unchanged `\linespread{1.16}`. Deficit ≈ 41.6pt → first guess 1.22 (measured 49.8pt) → one more 0.01 step to 1.23 (44.3pt, within tolerance of the ≈40pt target) — locked, 2 compile cycles.

## Related

- [Visual PDF Verification on Windows Without pdftoppm](pdf-visual-verification-windows.md) — the PyMuPDF render + pdftotext ATS runbook this measurement piggybacks on
- memory/2026-07-23-dp-application-package.md — original 1-page tuning history (11pt→10pt, 1.08→1.19→1.16) and the sed `\l` trap
- memory/2026-07-27-cv-homepage-remove-vibe-coding.md — the edit that produced this calibration data
