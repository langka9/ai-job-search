---
title: Conda Environment and Knowledge Management Conventions
date: 2026-07-23
category: conventions
module: project-config
problem_type: convention
component: tooling
severity: medium
applies_when:
  - "Running Python-based tools (scrapers, pdf-converter, etc.)"
  - "Completing a task and needing to persist code logic or engineering experience"
  - "Starting a new task and needing to check prior work"
tags: [conda, memory, knowledge-management, ce-compound, pdf-converter]
---

# Conda Environment and Knowledge Management Conventions

## Context
The ai-job-search repo uses Python-based tools (scrapers, `/pdf-converter`, etc.) that depend on a specific conda environment. Additionally, there was no structured system for persisting per-task code logic or cross-task engineering experience, leading to repeated discovery of the same solutions and lack of institutional memory across sessions.

## Guidance

### Conda Environment
All Python-based tools in this repo require the **`job` conda environment**. Before running any Python command, activate it:

```bash
conda activate job
```

If a command fails with `ModuleNotFoundError` or `command not found`, verify that `conda activate job` was run first.

### Code-Logic Records (`memory/`)
After completing each task, persist the code logic to `memory/`:
- **One file per task**, filename format: `YYYY-MM-DD-short-task-name.md`
- **Four required sections**: Task/Requirement, Files Changed, Code Logic, Key Decisions
- **Template**: `memory/_TEMPLATE.md`
- **Index**: Append a row to `memory/INDEX.md` (Date / Task / Services Involved / Record File)
- **Before new tasks**: Read `memory/INDEX.md` first; if related records exist, read them before starting

This `memory/` is independent of Claude Code's built-in memory (`~/.claude/projects/.../memory/` + `MEMORY.md`). Built-in memory stores cross-session facts; `memory/` stores per-task code logic.

### Engineering Experience Records (`docs/solutions/` + `CONCEPTS.md`)
After completing each task, invoke `/ce-compound` to capture solved problems as reusable knowledge:
- **Output**: `docs/solutions/` (subdirectories by `problem_type`, YAML frontmatter for searchability)
- **Side effects**: `ce-compound` also maintains `CONCEPTS.md` (domain vocabulary glossary) and adds discoverability pointers to `CLAUDE.md`/`AGENTS.md`
- **Before new tasks**: Search `docs/solutions/` and `CONCEPTS.md` for relevant entries (Grep on frontmatter fields / keywords)
- **Maintenance**: Periodically run `/ce-compound-refresh` to audit `docs/solutions/`

### Division of Labor
| System | Purpose | Style | Scope |
|--------|---------|-------|-------|
| `memory/` | What changed and why | Changelog-style | Per-task |
| `docs/solutions/` | How to solve a class of problems | Knowledge-base-style | Cross-task reuse |

Both must be done after each task; they do not replace each other.

## Why This Matters
Without these conventions: (1) Python commands fail silently when the wrong environment is active, wasting debugging time; (2) solved problems get re-discovered in later sessions because there is no persistent record; (3) engineering patterns that should be reusable are lost between tasks.

## When to Apply
- **Conda**: Every time a Python command is run in this repo
- **memory/**: After completing any task or requirement
- **/ce-compound**: After completing any task or requirement (immediately after writing the `memory/` record)
- **Pre-task lookup**: Before starting any new task, check `memory/INDEX.md` and search `docs/solutions/`

## Examples

### After completing a task
```bash
# 1. Write per-task record
# Create memory/2026-07-23-my-task.md with four sections
# Append row to memory/INDEX.md

# 2. Invoke ce-compound for engineering experience
/ce-compound
```

### Before starting a new task
```bash
# 1. Check memory index
Read memory/INDEX.md

# 2. Search solutions for relevant experience
Grep "conda" docs/solutions/ --include="*.md"
Grep "pdf-converter" docs/solutions/ --include="*.md"
```

### Running Python tools
```bash
conda activate job
python .agents/skills/linkedinscraper/linkedinscraper.py --help
```

## Related
- [CLAUDE.md](../../CLAUDE.md) — Contains the canonical Environment, PDF Parsing, Code-Logic Records, and Engineering Experience Records sections
- [AGENTS.md](../../AGENTS.md) — Thin-pointer design items 5-7 covering the same conventions for all agent runtimes
