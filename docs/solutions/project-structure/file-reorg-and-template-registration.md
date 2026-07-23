---
title: Project File Reorganization and Custom Template Registration
date: 2026-07-23
category: project-structure
module: documents-and-templates
problem_type: reorganization
component: directory-layout, latex-templates
severity: low
applies_when:
  - "Files are placed in directories that don't match the framework's canonical structure"
  - "Registering a custom LaTeX template with the /add-template workflow"
  - "Moving personal data files between documents/ subdirectories"
tags: [file-reorganization, directory-structure, add-template, latex, xelatex, chinese-cv, placeholder-tokens, gitignore]
---

# Project File Reorganization and Custom Template Registration

## Context
The ai-job-search framework defines a canonical directory structure in `CLAUDE.md` and `documents/README.md`. When users place files in non-canonical locations (e.g., work portfolios in `documents/references/` which is meant for reference letters, or job postings mixed with personal photos), the framework commands (`/setup`, `/expand`, `/apply`) may not find or correctly interpret the data.

## Guidance

### Reorganizing misplaced files

1. **Map current state → canonical structure**: Read `documents/README.md` for each subdirectory's intended purpose. Compare against actual contents.

2. **Move files to their proper homes**:
   - Master CV → `documents/cv/`
   - Job posting text → `documents/postings/` (rename per `<Company> - <Job Title>.txt` convention)
   - Personal photo → `cv/assets/` (used by CV templates, not parsed by `/setup`)
   - Reference letters → `documents/references/` (from third parties about the candidate)

3. **For files that don't fit any existing directory**: Decide whether to (a) keep them in the closest-match directory with an updated README, or (b) create a new `documents/` subdirectory. Option (a) is preferred when it avoids breaking `.gitignore`, `security_guards.py`, and framework command references.

4. **Update README.md files** after every move. The `documents/references/README.md` is especially important — it should document both the framework's intended purpose and the actual contents.

5. **Do NOT modify** `.gitignore`, `tools/security_guards.py`, or `.claude/commands/*.md` unless a new directory is created or a directory's purpose fundamentally changes.

### Registering a custom LaTeX CV template

1. **Source analysis**: Read the `.tex` file. Extract: `% !TEX program` line (engine), `\fontspec`/`\setCJKmainfont` calls (fonts), `\geometry` (margins), `\documentclass` (class), custom commands.

2. **Create `template.tex`** with `[PLACEHOLDER]` tokens: Replace all personal data (names, emails, phone, dates, school, company, grades, skills) with tokens like `[YOUR_NAME]`, `[YOUR_EMAIL]`, `[YOUR_PHONE]`, `[UNIVERSITY_NAME]`, etc. This makes the template shareable and profile-agnostic.

3. **Create `TEMPLATE.md` manifest**: Must include Type, Engine, Page limit, Fonts, Class/packages, Compile command, Style rules, Known pitfalls. This is what `/apply` reads before drafting.

4. **Test compile is mandatory**: Create `_compile_test.tex` with realistic dummy data. Compile with the declared engine. Verify PDF renders correctly (page count, fonts, layout). Clean up test artifacts. **Never skip this step** — if the environment lacks the compiler, record the pending verification and block template usage until it passes.

5. **Activate via managed block** in `05-cv-templates.md` (CV) or `06-cover-letter-templates.md` (cover letter). The managed block is inserted after the H1 title, between `BEGIN ACTIVE-TEMPLATE` / `END ACTIVE-TEMPLATE` markers. This wires the template into `/apply` without rewriting the guidance file.

### Key patterns

- **`*_work` directories as work portfolios**: When `documents/references/` holds the candidate's own work (papers, projects, internship records) rather than third-party reference letters, keep them there and update the README. Moving to a new directory would break too many framework integrations for little benefit.
- **Chinese CV template specifics**: Uses `ctexart` documentclass, requires XeLaTeX (not pdflatex or lualatex), has a 3-level font fallback (uploaded → macOS system → Noto CJK), and targets 1 page (not the Western 2-page default).
- **`[PLACEHOLDER]` token convention**: `[YOUR_NAME]`, `[YOUR_EMAIL]`, `[YOUR_PHONE]`, `[TARGET_ROLE]`, `[UNIVERSITY_NAME]`, `[MAJOR]`, etc. — consistent, uppercase, bracketed tokens that `/apply` can find-and-replace.

## Why This Matters
Without correct file placement: `/setup` can't find the master CV, `/expand` misses competency data, `/apply` generates CVs from stale/wrong templates. Without template registration: custom templates aren't wired into `/apply`, compile errors surface mid-application (worst time), and personal data leaks into committed template files.

## When to Apply
- After placing any file in `documents/` — verify it's in the right subdirectory
- After creating or downloading a new LaTeX template — run `/add-template`
- Before running `/apply` — confirm the active template compiles

## Examples

### Moving a misplaced master CV
```bash
mv documents/references/old_resume.pdf documents/cv/old_resume.pdf
# Then update documents/references/README.md to note the move
```

### Registering a custom template (high-level steps)
```
1. Read template .tex → extract metadata
2. Create template.tex with [PLACEHOLDER] tokens
3. Create TEMPLATE.md manifest
4. Test compile with declared engine (MANDATORY)
5. Activate via managed block in 05-cv-templates.md
```

## Related
- [CLAUDE.md](../../CLAUDE.md) — Repo Structure section defines canonical directories
- [documents/README.md](../../documents/README.md) — Defines each documents/ subdirectory's purpose
- [templates/README.md](../../templates/README.md) — Defines template registration layout
- [.claude/commands/add-template.md](../../.claude/commands/add-template.md) — Full /add-template command spec
