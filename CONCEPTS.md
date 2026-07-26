# Concepts

Shared domain vocabulary for this project — entities, named processes, and status concepts with project-specific meaning. Seeded with core domain vocabulary, then accretes as ce-compound and ce-compound-refresh process learnings; direct edits are fine. Glossary only, not a spec or catch-all.

## Knowledge Management

### Code-Logic Record
A per-task changelog entry in `memory/` documenting what changed and why. One file per task (format `YYYY-MM-DD-short-task-name.md`), with four sections: Task/Requirement, Files Changed, Code Logic, Key Decisions. Indexed by `memory/INDEX.md`. Independent of Claude Code's built-in memory system.

### Engineering Experience Record
A problem-centered, cross-task reusable knowledge entry in `docs/solutions/` documenting how to solve a class of problems. Organized by category with YAML frontmatter for searchability. Created and maintained by the `/ce-compound` skill. Complements Code-Logic Records: the latter captures what changed (changelog), this captures how to solve (knowledge base).

### Job Conda Environment
The `job` conda environment containing all Python dependencies required by this repo's tools (scrapers, `/pdf-converter`, etc.). Must be activated before running any Python command in the project.

### Three-Layer Knowledge Engineering (三层知识工程)
The umbrella practice combining three layers so agentic coding with Claude Code stays consistent across sessions: CLAUDE.md conventions (constraints, workflows, rules), per-task Code-Logic Records in `memory/`, and compounded Engineering Experience Records in `docs/solutions/`. Also used verbatim in the candidate's CVs, cover letters, and interview answers as the name of this system — keep the term and its three layers intact when drafting application materials.
*Avoid:* 三层协作框架 (loose variant that circulated in CV/homepage bullet text; the canonical name is 三层知识工程)

### Tutorial-Driven Internalization (教程化复盘法)
A pre-review mastery practice for AI-co-built artifacts: before an interview, defense, or review that may include live code walkthrough, the owner writes themselves a tutorial of the artifact and treats finishing it as the mastery gate. Complements the recording practices (Code-Logic Record and Engineering Experience Record), which preserve what changed — this practice converts an artifact into personally explainable, derivable knowledge.

Its discipline: every quoted number is re-run and reconciled against archived outputs before writing; chapters anchor claims to exact code locations and carry interview-drill boxes plus self-check items; core algorithms get hand-calculation examples whose ground truth comes from a throwaway script that re-runs the real trainer with the same seed (never constructed data); mastery is accepted only via teach-back, where wrong answers are met with full data plus error-pattern hints for self-diagnosis rather than the answer; and known implementation traps and flaws are documented proactively with fixes, turning self-disclosure into a review asset.

## Directory Structure & Templates

### documents/ Subdirectory Purposes
Each subdirectory under `documents/` has a specific purpose defined in `documents/README.md`: `cv/` (master CV), `linkedin/` (LinkedIn export), `diplomas/` (certificates), `references/` (reference letters + work portfolios), `postings/` (job posting text), `applications/` (past application records). Files must be placed in the correct subdirectory for framework commands (`/setup`, `/expand`, `/apply`) to find them.

### Work Portfolio (`*_work` directories)
Subdirectories under `documents/references/` holding the candidate's own historical work products (published papers, projects, internship records) used as source material for CV writing. Distinct from reference letters (which are from third parties about the candidate). Each has its own `README.md` describing contents and publication status. Each project inside also has a same-named Portfolio Summary File that is read before the original sources.

### Portfolio Summary File
A same-named `.md` file placed alongside each project inside a Work Portfolio directory (e.g. `NetEase.md` for the NetEase internship) that captures the project's background, key contributions, results, and demonstrated skills. Project rules require reading this summary before the original source files, and creating it — plus a row in the directory README's summary table — when it does not yet exist. For confidential work the summary describes only technologies and methods, never specific business.

### /add-template Registration
The process of formally registering a custom LaTeX template with the `/apply` workflow. Steps: (1) source analysis → (2) create `template.tex` with `[PLACEHOLDER]` tokens → (3) create `TEMPLATE.md` manifest → (4) mandatory test compile → (5) activate via managed block in `05-cv-templates.md` or `06-cover-letter-templates.md`. A template is not usable by `/apply` until activated.

### ACTIVE-TEMPLATE Managed Block
A managed block (between `BEGIN ACTIVE-TEMPLATE` / `END ACTIVE-TEMPLATE` markers) inserted into `05-cv-templates.md` or `06-cover-letter-templates.md` by `/add-template`. Overrides stock template guidance for the active custom template. Exactly one block per file; `--use default` removes it entirely.

### Chinese-resume-template-work
A custom CV template for Chinese job applications using `ctexart` documentclass, XeLaTeX engine, 1-page format, with 3-level CJK font fallback (uploaded fonts → macOS system fonts → Noto CJK). Registered at `templates/cv/Chinese-resume-template-work/`.

## Application Demo Package

### MolScout
The candidate's drug-discovery agent demo submitted with the DP Technology 追光计划 application. Two tracks sharing one prediction kernel (the candidate's published DL-FSG/DTFF models): a virtual-screening track (retrieve → predict → interpret → confidence-gated report) and a molecular-optimization track in which natural-language goals are compiled into executable verifier programs whose all-pass/binary output serves as the GRPO reward (RLVR). The published models double as the reward's affinity-verification signal.

### Real-but-Degradable Demo
The house design pattern for all runnable demo code in this repo: algorithm mechanics are implemented faithfully (same structure as the production/paper path, only data scale reduced), while every heavy dependency (torch, rdkit, langgraph, LLM API) has a deterministic zero-dependency fallback selected automatically at import time. Degradation boundaries are always declared — in code comments, in the README capability-boundary section, and in the output's provenance fields — and every number quoted in docs must come from a real seeded run, never hand-written.
