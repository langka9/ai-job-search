# Concepts

Shared domain vocabulary for this project — entities, named processes, and status concepts with project-specific meaning. Seeded with core domain vocabulary, then accretes as ce-compound and ce-compound-refresh process learnings; direct edits are fine. Glossary only, not a spec or catch-all.

## Knowledge Management

### Code-Logic Record
A per-task changelog entry in `memory/` documenting what changed and why. One file per task (format `YYYY-MM-DD-short-task-name.md`), with four sections: Task/Requirement, Files Changed, Code Logic, Key Decisions. Indexed by `memory/INDEX.md`. Independent of Claude Code's built-in memory system.

### Engineering Experience Record
A problem-centered, cross-task reusable knowledge entry in `docs/solutions/` documenting how to solve a class of problems. Organized by category with YAML frontmatter for searchability. Created and maintained by the `/ce-compound` skill. Complements Code-Logic Records: the latter captures what changed (changelog), this captures how to solve (knowledge base).

### Job Conda Environment
The `job` conda environment containing all Python dependencies required by this repo's tools (scrapers, `/pdf-converter`, etc.). Must be activated before running any Python command in the project.

## Directory Structure & Templates

### documents/ Subdirectory Purposes
Each subdirectory under `documents/` has a specific purpose defined in `documents/README.md`: `cv/` (master CV), `linkedin/` (LinkedIn export), `diplomas/` (certificates), `references/` (reference letters + work portfolios), `postings/` (job posting text), `applications/` (past application records). Files must be placed in the correct subdirectory for framework commands (`/setup`, `/expand`, `/apply`) to find them.

### Work Portfolio (`*_work` directories)
Subdirectories under `documents/references/` holding the candidate's own historical work products (published papers, projects, internship records) used as source material for CV writing. Distinct from reference letters (which are from third parties about the candidate). Each has its own `README.md` describing contents and publication status.

### /add-template Registration
The process of formally registering a custom LaTeX template with the `/apply` workflow. Steps: (1) source analysis → (2) create `template.tex` with `[PLACEHOLDER]` tokens → (3) create `TEMPLATE.md` manifest → (4) mandatory test compile → (5) activate via managed block in `05-cv-templates.md` or `06-cover-letter-templates.md`. A template is not usable by `/apply` until activated.

### ACTIVE-TEMPLATE Managed Block
A managed block (between `BEGIN ACTIVE-TEMPLATE` / `END ACTIVE-TEMPLATE` markers) inserted into `05-cv-templates.md` or `06-cover-letter-templates.md` by `/add-template`. Overrides stock template guidance for the active custom template. Exactly one block per file; `--use default` removes it entirely.

### Chinese-resume-template-work
A custom CV template for Chinese job applications using `ctexart` documentclass, XeLaTeX engine, 1-page format, with 3-level CJK font fallback (uploaded fonts → macOS system fonts → Noto CJK). Registered at `templates/cv/Chinese-resume-template-work/`.
