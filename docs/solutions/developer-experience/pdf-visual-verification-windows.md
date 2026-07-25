---
title: Visual PDF Verification on Windows Without pdftoppm (PyMuPDF Render in the job Conda Env)
date: 2026-07-25
category: developer-experience
module: cv-pdf-verification
problem_type: developer_experience
component: development_workflow
severity: medium
applies_when:
  - "Compiling LaTeX CVs or cover letters and the CLAUDE.md checklist requires visual PDF inspection"
  - "The Read tool fails on a PDF with a pdftoppm-not-installed error"
  - "Running an ATS text-layer check with pdftotext"
  - "Running any Python in a non-interactive Git Bash shell in this repo"
related_components: [tooling, documentation]
tags: [pdf, pymupdf, pdftoppm, lualatex, conda, windows, ats, pdftotext]
---

# Visual PDF Verification on Windows Without pdftoppm (PyMuPDF Render in the job Conda Env)

## Context
CLAUDE.md's verification checklist mandates compiled-PDF **visual** inspection for every CV and cover letter ("looks fine in the .tex is not acceptable"). On this Windows machine the Read tool cannot render PDFs — it errors with "pdftoppm is not installed" — blocking the mandatory step. Three environment quirks compound the friction: TeX Live 2026 sits at a non-default path not on Git Bash's PATH, the `job` conda env does not activate reliably in non-interactive shells, and Git Bash ships `pdftotext` (mingw) but no `pdftoppm`.

## Guidance

**Compile** — put TeX Live on PATH first (auto memory [claude]: installed at the non-default `D:\Software\texlive\2026\bin\windows`), then compile; run the engine twice so hyperref's `rerunfilecheck` outline warning settles:

```bash
export PATH="/d/Software/texlive/2026/bin/windows:$PATH"
cd cv && lualatex -interaction=nonstopmode main_<company>_<role>.tex   # CV
# cd cover_letters && xelatex -interaction=nonstopmode cover_<company>_<role>.tex  # cover letter
```

**Activate the job env correctly** — in non-interactive Git Bash, plain `source activate job` silently no-ops and `python` then resolves to the system `C:\Python314`, producing confusing `ModuleNotFoundError`s. The reliable incantation, and its verification:

```bash
source /d/Software/anaconda3/etc/profile.d/conda.sh && conda activate job
which python   # must show /d/Software/anaconda3/envs/job/python
```

**Visual inspection without pdftoppm** — render pages to PNG with PyMuPDF (installed in the `job` env on 2026-07-25; it was absent before) and Read the PNGs:

```bash
python -c "
import fitz
doc = fitz.open('main_<company>_<role>.pdf')
print('pages:', len(doc))
for i, page in enumerate(doc):
    page.get_pixmap(dpi=110).save(f'_preview_p{i+1}.png')
"
```

Check the rendered pages for: exact page count (CV = 2 with moderncv, CV = 1 with the Chinese template, cover letter = 1), no orphaned `\cventry` titles at page bottoms, signature block fits. Then **delete the preview PNGs** — they are scratch, not deliverables.

**ATS text-layer check** — Git Bash's mingw `pdftotext` works (no pdftoppm needed):

```bash
pdftotext -enc UTF-8 -layout main_<company>_<role>.pdf check.txt
grep -cE "\(cid:" check.txt        # must be 0
grep -E "phone|email-pattern" check.txt   # contact details must appear as literal text
```

Always pass `-enc UTF-8` — the Windows poppler/mingw builds can otherwise emit non-UTF-8 output (observed with the choco build during the DP application task). For CJK CVs, grep for distinctive ASCII strings (digits of the phone number, email) since CJK extraction varies by font embedding.

**Clean up** — after verification, remove `_preview_p*.png`, the check `.txt`, and `.aux/.log/.out`; keep only `.tex` + `.pdf` (same practice as the DP application task).

## Why This Matters
Without a working render path, the mandatory compile-and-inspect loop silently degrades to "looks fine in the .tex" — which the repo rules explicitly forbid, because LaTeX page-break decisions are unpredictable (orphaned titles, overflowing signature blocks, wrong page counts are all invisible in source). A blocked verification gate either gets skipped (quality risk) or burns time re-diagnosing the same environment each session. The wrong conda activation is the second trap: it fails *silently*, so Python errors surface far from their actual cause.

## When to Apply
- Every CV/cover-letter compile-and-inspect loop in this repo on this machine
- Any time the Read tool errors on a PDF for missing pdftoppm
- Any Python invocation from non-interactive Git Bash in this repo (use the activation incantation)
- ATS text-layer checks on any compiled CV (English or Chinese)

## Examples

Before (broken):
```bash
# Read main_example.pdf -> "pdftoppm is not installed"
source activate job && python -c "import fitz"   # ModuleNotFoundError (wrong env, silently)
```

After (works):
```bash
export PATH="/d/Software/texlive/2026/bin/windows:$PATH"
source /d/Software/anaconda3/etc/profile.d/conda.sh && conda activate job
cd cv && lualatex -interaction=nonstopmode main_example.tex   # 2 pages
python -c "import fitz; doc=fitz.open('main_example.pdf'); [p.get_pixmap(dpi=110).save(f'_p{i}.png') for i,p in enumerate(doc)]"
# Read _p0.png, _p1.png -> inspect layout; then rm _p*.png *.aux *.log *.out
pdftotext -enc UTF-8 -layout main_example.pdf - | grep -E "13431708180|kerongji999"   # literal contact text found
```

## Related
- [conda-env-knowledge-mgmt.md](../conventions/conda-env-knowledge-mgmt.md) — the `job` env convention and knowledge-management rules this doc's activation pattern serves
- `memory/2026-07-25-setup-profile-onboarding.md` — the task record where this workflow was worked out
- `memory/2026-07-23-dp-application-package.md` — earlier use of PyMuPDF (linespread tuning via text-block y-coordinates) and the `-enc UTF-8` pdftotext lesson
- Claude Code auto memory: `pdf-render-and-conda-env.md`, `texlive-install-pending.md`
