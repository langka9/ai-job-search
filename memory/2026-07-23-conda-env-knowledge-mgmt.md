# 2026-07-23: Add Conda Env + Knowledge Management to CLAUDE.md & AGENTS.md

## Task/Requirement
User requested three additions to CLAUDE.md and AGENTS.md:
1. **Conda environment**: All Python commands must run under `conda activate job`.
2. **Code-Logic Records (`memory/`)**: Per-task changelog records (one file per task, four sections: Task/Requirement, Files Changed, Code Logic, Key Decisions), indexed by `memory/INDEX.md`. Must read index before starting new tasks.
3. **Engineering Experience Records (`docs/solutions/` + `CONCEPTS.md`)**: After each task, invoke `/ce-compound` to capture solved problems as reusable knowledge. Before new tasks, search `docs/solutions/` and `CONCEPTS.md` for relevant entries.

All sections must be written in English.

## Files Changed
- `CLAUDE.md` — Added `## Environment` section (conda activate job), expanded `## Repo Structure` with `memory/` and `docs/solutions/` entries, added `## Code-Logic Records (memory/)` section, added `## Engineering Experience Records (docs/solutions/ + CONCEPTS.md)` section.
- `AGENTS.md` — Added items 5 (Conda Environment), 6 (Code-Logic Records), 7 (Engineering Experience Records) to the Thin-Pointer Design list.
- `memory/_TEMPLATE.md` — Created template file for per-task records.
- `memory/INDEX.md` — Created index file with first entry.
- `memory/2026-07-23-conda-env-knowledge-mgmt.md` — This file.

## Code Logic
- CLAUDE.md `## Environment` placed before `## PDF Parsing` so environment setup is established before any tool invocation instructions.
- AGENTS.md additions follow the existing numbered-list pattern under `## Thin-Pointer Design`, extending from item 4 to item 7 to maintain structural consistency.
- `memory/` scaffold includes `_TEMPLATE.md` (with the four-section structure and example format) and `INDEX.md` (markdown table with Date / Task / Services Involved / Record columns).
- The `memory/` directory is explicitly noted as independent of Claude Code's built-in memory system (`~/.claude/projects/.../memory/`).

## Key Decisions
- **English for all new sections**: User specified English despite Chinese instructions, matching the existing CLAUDE.md/AGENTS.md convention.
- **`memory/` vs built-in memory**: Explicitly documented the separation — built-in memory for cross-session facts, `memory/` for per-task code logic. Both serve different purposes and don't overlap.
- **`memory/` vs `docs/solutions/` division**: `memory/` is changelog-style (what changed, why), `docs/solutions/` is knowledge-base-style (how to solve a class of problems). Both are required after each task; neither replaces the other.
- **`/ce-compound` as the trigger**: Using the compound-engineering plugin's skill ensures structured YAML frontmatter and automatic `CONCEPTS.md` maintenance, rather than free-form docs.
