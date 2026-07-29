# 2026-07-29: TwoNewCV_Problem2 修复（去 Claude Code + 量化结果 + 规则沉淀）

## Task/Requirement

`TwoNewCV_Problem2.md`（继 `TwoNewCV_Problem.md` 之后的第二轮问题）要求：

1. 读取 CLAUDE.md / README.md / docs/solutions / memory 并遵循规范（流程性要求）。
2. `cv/nature_ai_lab_ra` 和 `cv/hkust_special_education` 的中英文简历（共 4 份）都不要提及 Claude Code。
3. 上述 4 份简历的「实习与科研经历」中把量化结果展示出来。
4. CLAUDE.md 加入规则：指数科技项目不要把 Claude Code 写出来，技术细节太直白会让面试官觉得工作很简单。
5. 用更新后的 CLAUDE.md 覆盖 AGENTS.md。

## Files Changed

- 修改：
  - `cv/hkust_special_education/main.tex`（去 Claude Code + 指数科技补「两万行级」量化 + Qwen 补「准确率 70%」）
  - `cv/hkust_special_education/main_en.tex`（去 Claude Code + 补 20k-line 量化 + Qwen 补 70% accuracy）
  - `cv/nature_ai_lab_ra/main.tex`（Qwen 补「准确率 70%」；本无 Claude 提及）
  - `cv/nature_ai_lab_ra/main_en.tex`（去 Claude Code + ICMLC 补「11 event types」+ Qwen 补 70% accuracy）
  - `CLAUDE.md`（CV 内容规则新增第 3 条；Workflow 的 Important 行与 Verification Checklist 的 Claude Code 具名条目加指数科技例外）
  - `AGENTS.md`（由 CLAUDE.md 覆盖，diff 验证一致）
  - `docs/solutions/conventions/cv-content-and-symlink-policy.md`（表述约束新增 Claude Code 禁令）
- 新增：
  - `memory/2026-07-29-two-new-cv-problem2-fixes.md`

## Code Logic

1. **去 Claude Code（3 处，均在指数科技条目）**：
   - `hkust/main.tex` 指数科技条目末尾「全程以 Claude Code 三层知识工程驱动开发」→ 替换为量化结果「以中间格式转换支撑两万行级业务文件的可靠校验」（一举两得：去 Claude + 补量化）。
   - `hkust/main_en.tex` 同位置 "developed with Claude Code under a three-layer knowledge-engineering framework" → "supporting reliable rule-checking of 20k-line business files"。
   - `nature/main_en.tex` 同款 Claude Code 尾句直接删除（该条目所在公司已有 20k-line 量化要点）。
   - `nature/main.tex` 与 `cv/main_example.tex` 不在范围：前者本无 Claude 提及，后者是母版模板非这两个岗位的简历。
2. **量化结果补强**（均取自 CLAUDE.md profile 已有事实，无编造）：
   - 网易有道 Qwen-72B 条目：3 份简历补「准确率 70%」/「(70% accuracy)」。
   - nature 英文版 ICMLC 条目：补「11 attentional-interference event types」（对应 profile「11 类课堂干扰事件」）。
   - hkust 中英指数科技条目：补「两万行级」/「20k-line」（对应 profile「两万行级文件可靠输入」）。
3. **CLAUDE.md 规则消解冲突**：新增 CV 内容规则第 3 条（指数科技不提 Claude Code）后，既有两处「agentic coding 必须具名 Claude Code」（Workflow Important 行 + Quality checklist 行）与新规则矛盾，均追加「except 指数科技 project descriptions」例外指向第 3 条。
4. **编译与验证**：4 份均 xelatex（Chinese-resume-template-work 模板，ACTIVE-TEMPLATE 声明 xelatex + 恰好 1 页）。pymupdf 渲染 PNG 目检 + pdftotext 文本层 ATS 校验。注意 Bash 复合命令里 `cd` 进子目录后，后续 python 相对路径会基于最后一个 cwd——页数统计脚本要么用绝对路径要么先 cd 回仓库根。

## Key Decisions

- **量化数据只取 profile 已有事实**：SYS 方案生成系统在 profile 中无任何数字，对应条目不强行加量化（宁缺毋假）；nature/hkust 的指数科技条目复用 REVER 的「两万行级」事实。
- **指数科技条目去 Claude 时用量化结果补位**：hkust 两份简历的指数科技条目原本无量化，删除 Claude 尾句正好腾出席位给「两万行级」，一条编辑同时满足任务 2 和任务 3。
- **规则同时落在三处**：CLAUDE.md CV 内容规则（生成时约束）+ checklist 例外（验收时一致）+ docs/solutions 策略文档（跨任务复用），避免文档自相矛盾。
- **ce-compound 技能不在本会话可用列表**：docs/solutions 更新改为按既有 frontmatter/结构手工编辑该策略文档（新增禁用表述与替代表述表格行），不通过 Skill 工具调用。
- **个人主页无需改动**：grep 确认 homepage 无 Claude 提及（2026-07-27 已删过 Vibe Coding 表述）。
