# 2026-07-29: Root File Cleanup — salary_lookup.py → tools/, job_search_tracker.csv → tracker/

## Task/Requirement
Per user request (MoveScript.md item 5): `salary_lookup.py` and `job_search_tracker.csv` must not live in the repo root; move them to appropriate directories without breaking the framework commands, CI guards, or tests that reference them.

## Files Changed

### Moved files
| Source | Destination | Notes |
|--------|-------------|-------|
| `salary_lookup.py` | `tools/salary_lookup.py` | `git mv` (tracked); staged as rename |
| `job_search_tracker.csv` | `tracker/job_search_tracker.csv` | untracked (gitignored) → plain `mv`; content (DP Technology row) verified intact |

### Modified files (salary tool references)
- `tools/salary_lookup.py` — docstring usage block → `python tools/salary_lookup.py ...`; data file now documented as `tools/salary_data.json` (`DATA_FILE = Path(__file__).parent / "salary_data.json"` resolves there automatically after the move)
- `tools/convert_salary_excel.py` — default output path `Path(__file__).parent.parent` → `Path(__file__).parent` (writes `tools/salary_data.json`, next to the consumer); docstring + `--output` help text updated
- `tools/README_SALARY_TOOL.md` — tool path, data-file location (`tools/`), all usage examples
- `.claude/commands/apply.md` — salary command → `python tools/salary_lookup.py "<Company Name>" --json`
- `.claude/skills/job-application-assistant/04-job-evaluation.md` — same command + "configured" check now `tools/salary_data.json`
- `SETUP.md` — §5 data-file location (`tools/`), §Troubleshooting permissions wording
- `tests/test_salary_lookup.py` — `import salary_lookup` → `from tools import salary_lookup` / `from tools.salary_lookup import ...` (matches `test_convert_salary_excel.py`'s existing pattern; works via namespace package, no `tools/__init__.py` needed)

### Modified files (tracker references)
- `.gitignore` — rule `job_search_tracker.csv` → `tracker/` (whole-dir ignore, mirrors `gmail_sync/` precedent)
- `tools/security_guards.py` — `REQUIRED_IGNORE_RULES`: `job_search_tracker.csv` → `tracker/`; `ALLOWED_PERMISSIONS`: added `Bash(python tools/salary_lookup.py:*)` + `Bash(python3 tools/salary_lookup.py:*)`, kept the two legacy root-path entries with an explanatory comment
- 8 command/skill files, all `` `job_search_tracker.csv` `` → `` `tracker/job_search_tracker.csv` ``: `.claude/commands/{rank,outcome,notion-sync,interview,html-report,gmail-sync}.md`, `.claude/skills/{upskill,job-scraper}/SKILL.md` (job-scraper also had one un-backticked mention in "Important Rules")
- `documents/README.md` — `/outcome` description
- `README.md` — `/html-report` bullet + file-structure tree (removed root `salary_lookup.py`/`job_search_tracker.csv` entries, added `tools/salary_lookup.py` and `tracker/`)
- `.claude/settings.json` (LOCAL ONLY, skip-worktree) — permission entries updated to the new `tools/` paths; env/secrets sections untouched, never staged

## Code Logic

### Why these destinations
1. `salary_lookup.py` → `tools/` — sibling of its data-prep companion (`convert_salary_excel.py`) and its docs (`README_SALARY_TOOL.md`); root stays for framework entry points
2. `job_search_tracker.csv` → `tracker/` — application-pipeline state owned by `/outcome`, read by `/scrape`, `/rank`, `/interview`, `/html-report`, `/gmail-sync`, `/notion-sync`, `/upskill`. Not scraper state (`job_scraper/` is owned by `/scrape`), not `/setup` source material (`documents/`). New root-level state dir mirrors the `gmail_sync/` precedent, including the whole-dir gitignore rule

### Guard/test coupling (the non-obvious part)
- `tools/security_guards.py` is a CI guard: every `settings.json` permission entry must be in `ALLOWED_PERMISSIONS` (else CI fails), and every `REQUIRED_IGNORE_RULES` entry must be in `.gitignore`. `tests/test_security_guards.py::RealRepoTests` runs the guard against the working tree, so LOCAL `settings.json` must also stay consistent with the allowlist
- Legacy permission entries kept in `ALLOWED_PERMISSIONS` because the COMMITTED `.claude/settings.json` still ships them (local file is skip-worktree and contains secrets — must never be committed; see memory/2026-07-25-gitignore-tracked-settings-json.md). Guard prints harmless `note:` lines for allowlisted-but-absent entries; it only errors on present-but-not-allowlisted
- CI runs `python -m unittest discover -s tests -t .` from repo root — `from tools import X` resolves via namespace package since root is on sys.path

### Verification (all in `job` conda env)
- `python -m unittest discover -s tests -t .` → 132 tests OK (3 pre-existing skips)
- `python tools/security_guards.py` → OK (2 informational notes for legacy entries)
- `python tools/lint_skills.py` → OK (9 skills, 12 commands, settings.json); installed `pyyaml` into job env (was missing)
- `python tools/salary_lookup.py --validate` → graceful "not found" error, exit 1, no traceback (no `salary_data.json` configured — by design)
- `git check-ignore -v tracker/job_search_tracker.csv` → matched by `.gitignore:79 tracker/`
- Repo-wide grep: no stale root-path references remain

## Key Decisions

1. **`tracker/` over `job_scraper/` or `documents/`** — the tracker is application state, not scraper state nor setup source material; a dedicated state dir mirrors `gmail_sync/` and keeps one ignore rule (`tracker/`) covering future tracker-adjacent state.

2. **Legacy permission entries retained in `ALLOWED_PERMISSIONS`** (with comment) instead of pruning — pruning would make CI's security-guards job fail the moment the user pushes, because the committed `settings.json` still contains the old entries and updating it requires skip-worktree surgery on a file whose working copy contains API secrets. Trade-off: two dead-but-harmless pre-approvals remain until the committed settings.json is next intentionally updated. TODO at that point: prune `Bash(python salary_lookup.py:*)` + `Bash(python3 salary_lookup.py:*)` from `ALLOWED_PERMISSIONS` and update committed settings.json in the same commit.

3. **Local `settings.json` edited in place (permissions only)** — gives prompt-free `python tools/salary_lookup.py` runs immediately; skip-worktree keeps the edit (and the secrets in other sections) out of git. Verified `S` flag intact after editing.

4. **`salary_data.json` location follows the script** — `DATA_FILE` is `Path(__file__).parent`-relative, so after the move the data file lives in `tools/`; the unanchored `salary_data.json` gitignore rule covers any depth, so no guard/gitignore change needed for it. No data file exists yet → zero migration. Producer (`convert_salary_excel.py`) default output aligned to the same dir.

5. **Upstream divergence accepted** — upstream keeps both files at root; future upstream pulls touching these command files may conflict around the path strings. Accepted per explicit user request; the path strings are the only divergence points.

## Pending / Follow-up
- Next time `.claude/settings.json` is intentionally committed (skip-worktree dance per memory/2026-07-25 record): prune the two legacy salary permission entries from `tools/security_guards.py` `ALLOWED_PERMISSIONS` in the same commit.
- Changes are unstaged/uncommitted except the staged `git mv` rename — left for the user to commit with their other in-flight work.
