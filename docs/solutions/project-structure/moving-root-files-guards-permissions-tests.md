---
title: Moving Framework-Root Files Without Breaking Guards, Permissions, or Tests
date: 2026-07-29
category: project-structure
module: root-and-state-dirs
problem_type: reorganization
component: directory-layout, ci-guards, permissions
severity: low
applies_when:
  - "A tool script or state file sits in the repo root and should live in a subdirectory"
  - "A file referenced by .claude/commands or .claude/skills changes location"
  - "Edits touch surfaces guarded by tools/security_guards.py (settings.json permissions, .gitignore personal-data rules)"
tags: [file-reorganization, directory-structure, security-guards, gitignore, settings-json, skip-worktree, unittest-discovery]
---

# Moving Framework-Root Files Without Breaking Guards, Permissions, or Tests

## Context
The ai-job-search framework treats repo-root paths as a public contract: `.claude/commands/*.md` and `.claude/skills/**/SKILL.md` reference state files (e.g. `job_search_tracker.csv`) and tool scripts (e.g. `salary_lookup.py`) by root-relative path, and CI enforces parts of that contract mechanically. Moving a root file is never just `git mv` — it is a coordinated update across four surfaces, and missing any one fails CI or breaks a workflow command.

## Guidance

### The four surfaces every root-file move must update together

1. **Workflow prose** — every `` `filename` `` mention in `.claude/commands/*.md`, `.claude/skills/**/*.md`, plus `README.md` (both prose bullets *and* the ASCII file-structure tree), `SETUP.md`, and `documents/README.md`. Repo-wide grep for the bare filename; a backticked replace-all per file is safe when every hit is a path reference.
2. **CI guards** (`tools/security_guards.py`) — if the file is personal data, its `.gitignore` rule and the matching `REQUIRED_IGNORE_RULES` entry must change in the same diff. If it is a pre-approved command in `.claude/settings.json`, the `ALLOWED_PERMISSIONS` entries must cover whatever the *committed* settings.json ships, or the security-guards CI job fails on next push.
3. **Tests** — CI runs `python -m unittest discover -s tests -t .` from the repo root, so tests import moved scripts as `from tools import x` (namespace package, no `__init__.py` needed). `tests/test_security_guards.py::RealRepoTests` runs the guard against the *working tree*, so the local `.claude/settings.json` must also stay consistent with the allowlist.
4. **Path-relative code** — scripts that resolve sibling files via `Path(__file__).parent` (e.g. `DATA_FILE`) silently change what they point at when moved. Move producers/consumers together (e.g. the Excel converter's default output and the lookup tool's data file) and check whether the gitignore rule covering the data file is anchored (a bare `name.json` rule matches at any depth; a rooted `/name.json` one does not).

### The skip-worktree trap with .claude/settings.json

This fork keeps `.claude/settings.json` tracked but hides local edits with `git update-index --skip-worktree`, because the working copy contains personal secrets (API tokens) that must never be committed. Consequences when a pre-approved command's path changes:

- Do **not** commit the working-copy settings.json. Editing its `permissions.allow` list in place is safe — the `S` flag keeps the edit local.
- To keep CI green without touching the committed file, keep the *old* permission entries in `ALLOWED_PERMISSIONS` alongside the new ones (commented as legacy). The guard only errors on settings entries missing from the allowlist; allowlisted-but-absent entries just print a `note:`. Prune the legacy entries in the same future commit that intentionally updates the committed settings.json.

### Where root files should go

- Tool scripts → `tools/` (alongside their data-prep companions and READMEs).
- Personal state files → a dedicated root-level state dir with a whole-dir gitignore rule, mirroring the `gmail_sync/` precedent (e.g. `tracker/`). Don't overload `job_scraper/` (owned by `/scrape`) or `documents/` (source material for `/setup`) with state they don't own.

### Verification recipe (job conda env)

```bash
python -m unittest discover -s tests -t .   # full suite
python tools/security_guards.py              # guard self-check on working tree
python tools/lint_skills.py                  # needs pyyaml
git check-ignore -v <new-path>               # personal data still ignored
git ls-files -v .claude/settings.json        # 'S' = skip-worktree still set
```

Plus a repo-wide grep for the old path — the only remaining hits should be historical records (`memory/`) and intentionally-kept legacy entries.

## Related
- Project record: `memory/2026-07-29-root-file-cleanup-salary-tracker.md`
- Skip-worktree setup: `memory/2026-07-25-gitignore-tracked-settings-json.md`
- Earlier documents/ reorganization: [file-reorg-and-template-registration.md](file-reorg-and-template-registration.md)
