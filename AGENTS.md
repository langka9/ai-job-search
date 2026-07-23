---
framework_version: 1.0.0
---

# Agent Guidelines: AI Job Search

This workspace is structured to manage job search activities, scraper tools, CVs, cover letters, and interview preparation.

## Thin-Pointer Design (Single Source of Truth)

To prevent duplication and configuration drift across different AI agent frameworks (Claude Code, Google Antigravity, Codex, Cursor, Gemini CLI, etc.), this workspace uses a unified thin-pointer design. All agent runtimes should load the canonical specifications and candidate profiles from the files and directories below:

1. **Personal Candidate Profile:**
   - The candidate profile, contact details, education, and target preferences are defined in [CLAUDE.md](CLAUDE.md) and the individual profile methodology files under [.claude/skills/job-application-assistant/](.claude/skills/job-application-assistant/) (specifically `01-*.md` etc.).
2. **Canonical Workflow Specifications:**
   - The step-by-step instructions and triggers for tasks (setup, scrape, rank, apply, upskill, interview) are defined in the [.claude/](.claude/) directory (specifically under `.claude/skills/` and `.claude/commands/`).
   - Do not duplicate these rules or specifications. Treat `.claude/` files as the single source of truth.
3. **Portal Search Skills:**
   - Job-portal search CLIs live under [.agents/skills/](.agents/skills/) in the portable Agent Skills format (with a `SKILL.md` per portal). Codex and Antigravity discover these automatically; the `/scrape` workflow in [.claude/skills/job-scraper/](.claude/skills/job-scraper/) orchestrates them.
4. **PDF Parsing:**
   - When parsing, extracting text from, or reading PDF files (job postings, candidate documents, etc.), **always use the `/pdf-converter` skill** (powered by MinerU). Do not use the Read tool or other ad-hoc methods for PDF content extraction — the `/pdf-converter` skill handles OCR, tables, formulas, and 80+ languages reliably.
5. **Conda Environment:**
   - All Python-based tools in this repo (scrapers, `/pdf-converter`, etc.) require the **`job` conda environment**. Before running any Python command, activate it with `conda activate job`. If a command fails with `ModuleNotFoundError` or `command not found`, verify the environment is active.
6. **Code-Logic Records (`memory/`):**
   - After completing each task, persist the code logic to `memory/` (one file per task, format `YYYY-MM-DD-short-task-name.md`, four sections: Task/Requirement, Files Changed, Code Logic, Key Decisions). Append a row to `memory/INDEX.md` for discoverability.
   - Before starting a new task, read `memory/INDEX.md` first; if related records exist, read them before proceeding.
   - This `memory/` is independent of Claude Code's built-in memory (`~/.claude/projects/.../memory/` + `MEMORY.md`).
7. **Engineering Experience Records (`docs/solutions/` + `CONCEPTS.md`):**
   - After completing each task, invoke `/ce-compound` to capture solved problems as reusable knowledge in `docs/solutions/` (problem-centered, YAML frontmatter, cross-task reuse). `ce-compound` also maintains `CONCEPTS.md` (domain vocabulary glossary) and adds pointers to `CLAUDE.md`/`AGENTS.md` when discoverability gaps are found.
   - Before starting a new task, search `docs/solutions/` and `CONCEPTS.md` for relevant entries (Grep on frontmatter fields / keywords). Reuse existing solutions; avoid re-discovering solved problems.
   - Periodically run `/ce-compound-refresh` to audit `docs/solutions/`, removing stale / duplicate / superseded entries.
   - Division of labor: `memory/` = what changed and why (changelog-style, per-task); `docs/solutions/` = how to solve this class of problem (knowledge-base-style, cross-task). Both must be done; they do not replace each other.
8. **Work Portfolio Reference Rule (`documents/references/*_work/`):**
   - When referencing work in `documents/references/*_work/`, **always read the same-named `.md` summary file first** (e.g., for `image_work/TRDM/`, read `image_work/TRDM.md`). These summaries capture background, methodology, results, and demonstrated skills without re-reading original sources.
   - If a summary `.md` file does not exist for a project: (1) read the original source files (`.tex` for LaTeX projects, `/pdf-converter` for PDFs, direct read for `.txt`/`.docx`); (2) create the same-named `.md` summary file in the `*_work/` directory following the established template; (3) update the `README.md` in the corresponding `*_work/` directory.
   - Skip image files when reading source files — focus on `.tex`, `.pdf`, `.txt`, and `.docx` content.
