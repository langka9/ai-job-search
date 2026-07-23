# Template: Chinese-resume-template-work

- **Type:** CV
- **Engine:** xelatex
- **Page limit:** 1 page(s)
- **Fonts:** 华文宋体/华文黑体/华文楷体 (macOS system fonts or upload to fonts/ as STSong.ttf/STHeiti.ttf/STKaiti.ttf); Windows fallback: SimSun/SimHei/KaiTi (宋体/黑体/楷体, pre-installed); fallback: Noto Serif CJK SC / Noto Sans CJK SC; Western: Times New Roman
- **Class/packages:** ctexart (Chinese typesetting), fontawesome5, titlesec, enumitem, graphicx, adjustbox, tabularx, hyperref

## Compile command

    cd <output dir> && xelatex -interaction=nonstopmode <file>.tex

## Style rules

- Section headings in Chinese (教育背景、实习经历、项目经历、校园经历、荣誉技能) with blue underline rule (RGB 46,116,181)
- Profile photo in top-right corner via minipage layout (replace assets/profile-photo.png)
- Personal info header: name (large blue), birth date, phone, target role, email in tabular layout
- Entry format: `\entrytitle{公司 ｜ 职位}` + `\daterange{时间范围}` on same line
- Bullet points use `$\bullet$` with bold label prefix (e.g. `$\bullet$ \textbf{领域：}描述`)
- Page margins: 1.5cm all sides; line spread 1.15; no page numbers
- Date format: YYYY.MM ~ YYYY.MM (Chinese style with fullwidth tilde)
- Single-column layout, A4 paper

## Known pitfalls

- Requires XeLaTeX (not pdflatex or lualatex) — ctexart with fontset=none + fontspec requires XeLaTeX
- Default CJK fonts (华文宋体/华文黑体/华文楷体) are macOS system fonts; on Windows/Linux, either upload alternatives to fonts/ directory (named STSong.ttf, STHeiti.ttf, STKaiti.ttf) or ensure Noto CJK fonts are installed as fallback
- Profile photo must be placed at assets/profile-photo.png relative to the .tex file
- fontawesome5 package required — may fail on minimal TeX installations; install via tlmgr if missing
- `\section*{}` uses unnumbered sections — do not switch to `\section{}` or numbering will appear
