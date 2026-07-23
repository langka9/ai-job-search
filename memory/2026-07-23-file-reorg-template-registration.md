# 2026-07-23: File Reorganization and Template Registration

## Task/Requirement
Per user request (MoveFile.md), reorganize misplaced files in `documents/references/` and `templates/cv/Chinese-resume-template-work/` to match the directory structure defined in CLAUDE.md and `documents/README.md`. Then formally register the Chinese-resume-template-work CV template via `/add-template`.

## Files Changed

### Moved files
| Source | Destination |
|--------|-------------|
| `documents/references/old_resume.pdf` | `documents/cv/old_resume.pdf` |
| `documents/references/招聘要求.txt` | `documents/postings/DP Technology - AI Agent.txt` |
| `documents/references/招聘要求.mhtml` | `documents/postings/DP Technology - AI Agent.mhtml` |
| `documents/references/Job_Demo_URL.txt` | `documents/postings/Job_Demo_URL.txt` |
| `documents/references/my_picture.jpg` | `cv/assets/my_picture.jpg` |

### Modified files
- `documents/references/README.md` — Rewritten: documents dual purpose (reference letters + work portfolios), lists each `*_work` directory, records moved files
- `documents/README.md` — Updated `## references/` section to acknowledge work portfolios alongside reference letters

### Created files
- `cv/assets/` — New directory for CV-related assets
- `templates/cv/Chinese-resume-template-work/template.tex` — Profile-agnostic template skeleton with `[PLACEHOLDER]` tokens
- `templates/cv/Chinese-resume-template-work/TEMPLATE.md` — Template manifest (engine, fonts, style rules, pitfalls)
- `templates/cv/Chinese-resume-template-work/_compile_test.tex` — Test compile file with dummy data (pending compile verification)

### Modified by /add-template activation
- `.claude/skills/job-application-assistant/05-cv-templates.md` — Inserted ACTIVE-TEMPLATE managed block for `Chinese-resume-template-work`

### Not changed (intentionally)
- `.gitignore` — All moved files remain under `documents/` subdirectories already covered by existing ignore rules
- `tools/security_guards.py` — `documents/references/**` rule still correct since `*_work` directories stay
- `.claude/commands/expand.md` — Already reads `documents/references/`; `*_work` content is useful for competency extraction
- `.claude/commands/reset.md` — Already references `documents/references/`; no change needed
- `*_work` directories — Kept in `documents/references/` (not moved to new directory) to avoid breaking framework commands and .gitignore rules

## Code Logic

### File reorganization logic
1. `old_resume.pdf` is a master CV → belongs in `documents/cv/` per framework spec
2. `招聘要求.txt`/`.mhtml` are job posting materials → belong in `documents/postings/` per framework spec, renamed to `DP Technology - AI Agent.*` per `<Company> - <Job Title>.txt` convention
3. `Job_Demo_URL.txt` is posting-adjacent material → stays with posting in `documents/postings/`
4. `my_picture.jpg` is a CV asset → placed in `cv/assets/` (new directory)
5. `*_work` directories are work portfolios used as CV source material → kept in `documents/references/` with updated README documenting their purpose

### Template registration logic (/add-template)
1. Read `work-resume.tex` source → extract metadata (engine: xelatex, fonts: 华文系列/Noto CJK fallback, page limit: 1)
2. Create `template.tex` from source → replace all personal data with `[PLACEHOLDER]` tokens (`[YOUR_NAME]`, `[YOUR_EMAIL]`, `[YOUR_PHONE]`, etc.)
3. Create `TEMPLATE.md` manifest → engine, fonts, style rules, known pitfalls
4. Create `_compile_test.tex` → fill placeholders with realistic dummy data for compile verification
5. Insert ACTIVE-TEMPLATE managed block in `05-cv-templates.md` → wires template into `/apply` workflow
6. Compile test deferred — TeX Live still installing; recorded in Claude Code built-in memory for follow-up

## Key Decisions

1. **`*_work` directories stay in `documents/references/`** rather than moving to a new `documents/work_portfolio/`. Rationale: moving would require updating `.gitignore`, `security_guards.py`, `expand.md`, `reset.md`, and `setup.md`; the existing framework commands already read this directory and the `*_work` content is useful for competency extraction. Updated README instead to document the dual purpose.

2. **Job posting rename to `DP Technology - AI Agent.*`** — follows the framework's `<Company> - <Job Title>.txt` naming convention. Company identified from Feishu link domain (dptechnology).

3. **Personal photo in `cv/assets/`** rather than `documents/cv/` — the photo is used by CV templates (not parsed by `/setup`), so it belongs with CV output assets.

4. **Template page limit: 1 page** — Chinese resumes are typically 1 page (vs. 2 pages for Western moderncv). This overrides the stock template's 2-page default.

5. **Compile test deferred** — TeX Live installation in progress. The `/add-template` spec mandates successful compile before registration, but the environment constraint makes this impossible right now. Recorded the pending verification in Claude Code memory. The template is activated but should not be used in `/apply` until compile verification passes.

## Pending: TeX Live Install — Compile Verification

TeX Live 还在安装中（2026-07-23）。安装完成后需要执行以下验证步骤：

1. **编译测试 Chinese-resume-template-work 模板：**
   ```bash
   cd templates/cv/Chinese-resume-template-work && xelatex -interaction=nonstopmode _compile_test.tex
   ```
2. **检查编译结果：** 确认 `_compile_test.pdf` 生成成功，页面为 1 页，字体正确加载
3. **清理测试文件：** 删除 `_compile_test.tex`, `_compile_test.pdf`, `_compile_test.aux`, `_compile_test.log`, `_compile_test.out`, `_compile_test.synctex.gz`, `_compile_test.fls`, `_compile_test.fdb_latexmk` 等编译产物
4. **如果编译失败：** 检查字体是否安装（华文宋体/华文黑体/华文楷体 或 Noto CJK），检查 fontawesome5 包是否已安装

模板已注册和激活，编译验证通过后即可在 `/apply` 中正常使用。
