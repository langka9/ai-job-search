# 2026-07-29: Multi-CV 按岗位子目录重构

## Task/Requirement
用户要求按岗位维度组织产物（CV、cover letter、demo），将混在同一平面的文件拆分到 `cv/<company>_<role>/`、`cover_letters/<company>_<role>/`、`demo/<company>_<role>/` 子目录中。共享资源（fonts、assets、cover.cls、OpenFonts）通过符号链接从父目录链接到子目录，使 `.tex` 文件零修改即可从子目录直接编译。

## Files Changed

### 移动的文件
| 源 | 目标 | 方式 |
|---|---|---|
| `cv/main_DP_Technology_AI4S.tex` | `cv/dp_technology_ai4s/main.tex` | plain mv (gitignored) |
| `cv/main_DP_Technology_AI4S.pdf` | `cv/dp_technology_ai4s/main.pdf` | plain mv (gitignored) |
| `demo/code/` | `demo/dp_technology_ai4s/code/` | git mv |
| `demo/data/` | `demo/dp_technology_ai4s/data/` | git mv |
| `demo/images/` | `demo/dp_technology_ai4s/images/` | plain mv (png gitignored) |
| `demo/proposal.md` | `demo/dp_technology_ai4s/proposal.md` | git mv |
| `demo/README.md` | `demo/dp_technology_ai4s/README.md` | git mv |

### 创建的软链接
| 链接 | 目标 | 用途 |
|---|---|---|
| `cv/dp_technology_ai4s/fonts` | `cv/fonts` | CV 共享字体 |
| `cv/dp_technology_ai4s/assets` | `cv/assets` | CV 共享照片 |
| `cover_letters/dp_technology_ai4s/cover.cls` | `cover_letters/cover.cls` | Cover letter 类 |
| `cover_letters/dp_technology_ai4s/OpenFonts` | `cover_letters/OpenFonts` | Cover letter 字体 |

### 修改的框架文件
- `.gitignore` — `cv/main_*.*` → `cv/*/main.*`，新增软链接忽略规则
- `tools/security_guards.py` — `REQUIRED_IGNORE_RULES` 更新为新 glob 模式 + 软链接规则
- `CLAUDE.md` — CV/cover letter 输出路径模板
- `.claude/skills/job-application-assistant/SKILL.md` — Step 2/3 输出路径
- `.claude/skills/job-application-assistant/05-cv-templates.md` — 输出路径 + 编译命令 + 软链接说明
- `.claude/skills/job-application-assistant/06-cover-letter-templates.md` — 输出路径 + 编译命令 + 软链接说明
- `.claude/skills/job-application-assistant/01-candidate-profile.md` — 源引用注释
- `.claude/commands/apply.md` — 多处路径模板 + 编译命令 + pdftotext 命令 + Files Created + 软链接说明
- `.claude/commands/interview.md` — fallback 路径
- `.claude/commands/outcome.md` — archive 定位逻辑
- `.claude/commands/add-template.md` — 输出路径模板
- `README.md` — 文件结构树
- `tracker/job_search_tracker.csv` — `cv_file` 路径更新

## Code Logic

### 路径模板变更
- 旧: `cv/main_<company>_<role>.tex` → 新: `cv/<company>_<role>/main.tex`
- 旧: `cover_letters/cover_<company>_<role>.tex` → 新: `cover_letters/<company>_<role>/cover.tex`
- 编译: `cd cv/<company>_<role> && lualatex main.tex`（从子目录编译，软链接保证路径可达）

### 软链接策略
- 软链接不提交到 git（gitignore 忽略）
- `/apply` 创建新岗位时自动创建软链接
- Windows 使用 `New-Item -ItemType SymbolicLink`；Linux/macOS 使用 `ln -s`

### gitignore 变更
- `cv/main_*.*` → `cv/*/main.*`（匹配子目录中的定制 CV）
- 新增: `cv/*/fonts`、`cv/*/assets`、`cover_letters/*/cover.cls`、`cover_letters/*/OpenFonts`（忽略软链接）

## Key Decisions

1. **软链接而非修改 .tex 路径** — 用户明确要求用软链接解决 LaTeX 资源路径问题。`.tex` 文件零修改，编译从子目录运行。

2. **软链接不提交** — 跨平台兼容（Windows/Linux/macOS 路径格式不同），软链接是编译辅助不是源代码。

3. **`documents/applications/` 不动** — 框架已有按岗位归档机制，与 CV/demo 子目录互补不冲突。

4. **tracker 保持集中** — 用户选择不变，只更新 `cv_file` 列的路径值。

## Verification
- `lualatex main.tex` 从 `cv/dp_technology_ai4s/` 编译成功（1 页 PDF）
- `python tools/security_guards.py` → OK
- `python tools/lint_skills.py` → OK
- `python -m unittest discover -s tests -t .` → 132 tests OK
- `git check-ignore -v cv/dp_technology_ai4s/main.tex` → matched by `cv/*/main.*`
- `git check-ignore -v cv/dp_technology_ai4s/fonts` → matched by `cv/*/fonts`
- `cv/main_example.tex` → NOT ignored (correct)
- `grep -r "cv/main_" .claude/` → 0 hits (excluding cv/main_example)
