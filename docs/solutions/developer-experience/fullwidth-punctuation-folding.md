---
title: Edit/Write Silently Folds Full-Width CJK Punctuation to ASCII - Verify Bytes, Fix with a Pure-ASCII-Source Script
date: 2026-07-29
category: developer-experience
module: chinese-docs-editing
problem_type: developer_experience
component: development_workflow
severity: medium
applies_when:
  - "Editing Chinese-language files in this repo with Edit/Write (homepage HTML under documents/homepage/, Chinese LaTeX CVs under cv/, Chinese markdown docs)"
  - "Copy must preserve full-width CJK punctuation that has ASCII half-width variants (U+FF08/U+FF09 parens, U+FF0C comma, U+FF1A colon, U+FF1B semicolon)"
  - "Verifying a just-written Chinese file at byte level (od -c) after an AI-tool edit"
  - "Writing a fix script whose source must survive the same folding - use pure-ASCII source with unicode escapes only, no literal CJK punctuation in the script source"
  - "Screenshot-verifying a freshly reloaded page with IntersectionObserver reveal animations via kimi-webbridge (secondary learning)"
symptoms:
  - "od -c on the written file shows ASCII bytes 0x28 0x29 0x2C 0x3A 0x3B where UTF-8 full-width bytes (e.g. EF BC 9A for U+FF1A) were intended; non-ASCII-derived CJK punctuation passes through unmodified"
  - "kimi-webbridge screenshot taken immediately after a page reload captures blank content on IntersectionObserver reveal pages (.reveal{opacity:0} until the .in class is added)"
root_cause: missing_workflow_step
resolution_type: workflow_improvement
related_components: [tooling, documentation]
tags: [fullwidth-punctuation, cjk, edit-write, chinese-documents, byte-verification, unicode-escapes, kimi-webbridge, intersection-observer]
---

# Claude Code Edit/Write Silently Folds Full-Width ASCII-Variant Punctuation （全角→半角）: Detection and Scoped Repair

## Context

This repo is a Chinese-language job-application workspace. Its deliverables — the personal homepage (`documents/homepage/index.html`), Chinese LaTeX CVs under `cv/` (e.g. the ctexart Chinese-resume-template-work), and Chinese markdown docs — are written in Chinese and use 全角 (full-width) punctuation consistently.

While inserting a Chinese-language project card into `documents/homepage/index.html`, the Edit tool reported success, but the bytes on disk told a different story: ASCII `(`, `)`, `,`, `:`, `;` had been written where full-width `（`, `）`, `，`, `：`, `；` were intended. Detection came from `od -c` on the file, which showed byte `0x3A` (ASCII `:`) where the UTF-8 sequence `EF BC 9A` (U+FF1A `：`) was intended; a rendered-page screenshot also showed visibly narrower punctuation.

The folding targets exactly the Unicode fullwidth ASCII-variant block U+FF01–FF5E (U+FF08 `（`, U+FF09 `）`, U+FF0C `，`, U+FF1A `：`, U+FF1B `；`, …). CJK punctuation that is NOT derived from ASCII — `、` `「」` `——` `×` `→` (U+3001 etc.) — passes through the same tool calls unmodified.

Root cause is a hypothesis, not established fact: the Edit/Write tool-parameter text pipeline appears to apply an NFKC-style compatibility normalization that folds fullwidth ASCII variants to their half-width ASCII forms before writing. The verified fact is the observable behavior: fullwidth ASCII-variant punctuation in Edit/Write parameters lands on disk as ASCII, and the tool reports success either way — the failure is silent.

A secondary learning from the same edit-and-verify workflow (smaller scope, kept as a subsection below): kimi-webbridge screenshot verification captures blank content when run immediately after a page reload on pages using IntersectionObserver reveal animations.

## Guidance

### 1. Detect at byte level, not by eye

Half-width and full-width punctuation look similar at a glance, and Edit reports success regardless, so visual review of the source or of the tool result message will not catch the fold. Check bytes instead:

- `od -c <file>` and look for single-byte `:` / `,` / `(` / `)` / `;` where the three-byte UTF-8 of a full-width character (e.g. `357 274 232` = `EF BC 9A` = `：`) was intended; or
- scan for ASCII punctuation adjacent to CJK characters over the affected file or region (e.g. `[^\x00-\x7F][():,;]` or `[():,;][^\x00-\x7F]`).

### 2. Repair with a pure-ASCII-source Python script

Run a python 3 stdlib script (`re`/`io` only, no dependencies) inside the repo that:

1. Uses ONLY `\uXXXX` escape sequences for every CJK and full-width literal in its source. The script's own source text is then pure ASCII, so the tool pipeline cannot fold the very patterns the script needs to write. (Writing the fix script via Edit/Write with literal `：` in it would fold the fix itself.)
2. Locates the affected line range via marker lines (unique strings delimiting the newly-inserted block) and rewrites only that range.
3. Applies the exact scoped regexes verified in this repo:
   - `(?<=[一-鿿]):` → `：` — full-width colon after a CJK char
   - `(?<!\d),(?!\d)` → `，` — full-width comma EXCEPT between digits (protects thousands separators like `$3,333`)
   - `(` → `（` and `)` → `）` — full-width parens; applied only inside the Chinese-text line range, where no code/attribute parens exist
   - `(?<=[一-鿿]);` → `；` — full-width semicolon after a CJK char
4. Self-checks inside the same script: re-scan the repaired range for remaining targeted ASCII punctuation and assert the count is 0.

Scope discipline is what makes this safe: replacements were restricted to the newly-inserted Chinese-text lines only, so code (CSS selectors, JS, HTML attributes such as `loading="lazy"`) and English text (e.g. flow-node names) elsewhere in the file were untouched.

After the script runs, re-verify in the browser (rendered page shows full-width glyphs): the byte-level self-check proves the file is right, the render check proves the page reads right.

Machine detail (this repo's Windows machine): run Python via the conda incantation

```bash
source /d/Software/anaconda3/etc/profile.d/conda.sh && conda activate job
```

— plain `source activate job` silently fails here.

### 3. (Secondary) Wait for reveal animations before webbridge screenshots

When verifying a page with kimi-webbridge (local `http.server` + webbridge: `scrollTo(el.offsetTop - 60)` then screenshot), a screenshot taken immediately after a page reload captures BLANK content on pages that use IntersectionObserver reveal animations (`.reveal{opacity:0}` until the `.in` class is added). Fix: inside the webbridge `evaluate` call, `await new Promise(r => setTimeout(r, 1500))` after scrolling, THEN screenshot. Re-screenshots on an already-settled tab do not need the wait.

## Why This Matters

- The failure is SILENT. Edit reports success; nothing in the tool result hints that parameter text was altered. Only byte-level or dedicated scans catch it.
- The two forms look similar at a glance, so ordinary visual proofreading of source diffs passes them — but to a native reader, half-width punctuation in an otherwise full-width document is a visible style break. This repo's deliverables (Chinese CVs, Chinese homepage, Chinese cover letters) are exactly the documents where typographic consistency carries professional weight.
- Every future Edit/Write that emits full-width punctuation can reintroduce the defect, so the detection scan and the scoped-repair script are recurring tools, not one-offs.

## When to Apply

- Any Edit/Write call whose intended output contains CJK full-width ASCII-variant punctuation (`（），：；` etc.) — assume the fold may have happened and verify at byte level.
- Any review pass over Chinese text produced by tool writes (homepage HTML, ctexart CVs, Chinese markdown): scan for ASCII punctuation adjacent to CJK characters.
- Any time you write a fix/verification script whose own source must contain full-width characters: write the source in `\uXXXX` escapes so the script itself is immune.
- Any verification loop that screenshots pages with reveal-on-scroll (IntersectionObserver) animations: settle-wait before the first screenshot after a reload.

## Examples

### Example 1 — Byte-level before/after evidence

Text intended to contain `：` (U+FF1A) was written via Edit. `od -c` on the resulting file showed a single byte where three were expected:

```
before (as written by Edit):   ...   :   ...        <- 0x3A, ASCII ':'
after repair:                  ... 357 274 232 ...  <- EF BC 9A, UTF-8 for U+FF1A
```

The fold replaces the three-byte full-width character with a single ASCII byte. A rendered-page screenshot corroborated the finding: the colon and parentheses rendered visibly narrower than the surrounding full-width text.

### Example 2 — Reusable scoped-repair script pattern

Pure-ASCII source via `\uXXXX` escapes; marker-delimited line range; digit-protecting lookaround; built-in self-check:

```python
import io, re

PATH = "documents/homepage/index.html"
START_MARKER = "..."  # unique line marking the start of the inserted block
END_MARKER = "..."    # unique line marking its end

# All full-width / CJK literals as \uXXXX escapes ONLY (source stays pure ASCII):
COLON  = r"(?<=[一-鿿]):"
COMMA  = r"(?<!\d),(?!\d)"
SEMI   = r"(?<=[一-鿿]);"
LPAREN = r"\("
RPAREN = r"\)"

FW_COLON, FW_COMMA, FW_SEMI = "：", "，", "；"
FW_LP, FW_RP = "（", "）"

lines = io.open(PATH, encoding="utf-8").read().splitlines(keepends=True)
i0 = next(i for i, l in enumerate(lines) if START_MARKER in l)
i1 = next(i for i, l in enumerate(lines) if END_MARKER in l and i >= i0)

def fix(s):
    s = re.sub(COLON, FW_COLON, s)
    s = re.sub(COMMA, FW_COMMA, s)
    s = re.sub(SEMI, FW_SEMI, s)
    s = re.sub(LPAREN, FW_LP, s)
    s = re.sub(RPAREN, FW_RP, s)
    return s

lines[i0:i1 + 1] = [fix(l) for l in lines[i0:i1 + 1]]
io.open(PATH, "w", encoding="utf-8", newline="").write("".join(lines))

# Self-check: no targeted ASCII punctuation left in the repaired range
residual = sum(
    len(re.findall(p, l))
    for l in lines[i0:i1 + 1]
    for p in (COLON, COMMA, SEMI, LPAREN, RPAREN)
)
assert residual == 0, f"residual ASCII punctuation: {residual}"
print("repair OK, residual =", residual)
```

Run it with:

```bash
source /d/Software/anaconda3/etc/profile.d/conda.sh && conda activate job
python fix_fullwidth.py
```

Notes on the scoping choices:

- `(?<!\d),(?!\d)` keeps `$3,333`-style thousands separators intact.
- The bare-paren replacements are safe ONLY because the delimited range is pure Chinese prose. In a range containing code or attributes (`href="..."`, `loading="lazy"`, CSS/JS), gate the paren rule behind CJK-adjacency lookarounds like the colon/semicolon rules instead.
- `newline=""` preserves the file's existing line endings.

### Example 3 — Webbridge settle-wait one-liner

Inside the kimi-webbridge `evaluate` call, after scrolling and before screenshotting a freshly reloaded page:

```js
window.scrollTo(0, el.offsetTop - 60);
await new Promise(r => setTimeout(r, 1500));  // let IntersectionObserver add .in
```

Without the wait, `.reveal{opacity:0}` elements are still transparent and the screenshot comes back blank. Skip the wait when re-screenshotting a tab that has already settled.

## Related

- `docs/solutions/developer-experience/chinese-cv-linespread-retuning.md` — sibling pitfall: GNU sed `\l` case-conversion escape silently mangling CJK text (same "tool silently corrupts Chinese deliverables" genre)
- `docs/solutions/developer-experience/pdf-visual-verification-windows.md` — verify-with-tooling conventions for Chinese CVs (PyMuPDF render, pdftotext ATS layer); same conda incantation
- `docs/solutions/web-extraction/feishu-virtualized-doc-extraction.md` — records the element-screenshot variant of the reveal-animation timing pitfall that the secondary section here generalizes
- `memory/2026-07-29-homepage-adhd-project.md` — per-task changelog (Code-Logic Record) of the homepage task that surfaced this
