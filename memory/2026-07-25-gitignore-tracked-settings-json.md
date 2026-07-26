# 2026-07-25: 让 .claude/settings.json 的本地改动不再显示（skip-worktree)

## Task/Requirement
`.gitignore` 第 92-93 行已写入 `.claude/settings.json*` / `.claude/settings.json`,但 VSCode git 面板仍显示该文件的修改。第一轮用 `git rm --cached` 取消跟踪后,用户明确要求**保留远程仓库中的该文件**,改为"保持跟踪 + 隐藏本地改动"方案。

## Files Changed
- git 索引: `git restore --staged .claude/settings.json`(撤回上一轮的暂存删除)→ `git update-index --skip-worktree .claude/settings.json`
- 未改动 `.gitignore`(规则对 tracked 文件本就无效;第 92 行 `settings.json*` 顺带覆盖 `settings.local.json` 等变体,保留)

## Code Logic
- 根因: `.gitignore` 只对**未跟踪**文件生效;该文件早已被提交(tracked),git 持续跟踪其改动。
- 最终方案: `--skip-worktree` 让 git 在 status/diff/pull 时跳过该文件——本地修改留在磁盘但不显示、不会被提交,文件在远程仓库中保持跟踪、不受影响。验证: `git ls-files -v` 显示 `S` 标志,`git status` 不再列出该文件。
- 撤销方式: `git update-index --no-skip-worktree .claude/settings.json`(要提交对它的改动时需先撤销、提交后再设回)。
- 排障陷阱(重要): **git ≥2.32 的 `git check-ignore` 默认参考索引——已跟踪文件直接报告"未被忽略"**,即使模式实际匹配;调试纯模式匹配须加 `--no-index`。

## Key Decisions
- 否决 `git rm --cached`(第一轮方案): 会把文件从远程仓库删除,用户明确要求保留。
- 选 `--skip-worktree` 而非 `--assume-unchanged`: 前者语义是"我有不想提交的本地改动",git 不会在 checkout/pull 时覆盖该文件;后者只是性能提示,文件仍可能被 git 覆写。
- 已知代价(已向用户说明): 该标志是**本地**设置,不随 push 传播,其他机器需各自设置;若远程版本更新,本地不会自动合并进工作区文件,需先 `no-skip-worktree` 再手动对齐。
