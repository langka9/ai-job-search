# 2026-07-31: MockInterview.md 全量英文化（12 题中文回答下补 EN 对照）

## Task/Requirement
用户要求：`MockInterview.md`（DP 追光计划面试备战稿，12 个问答：自我介绍/MolScout 架构/GRPO critic/协作/玩具质疑/SYS/REVER/DL-FSG/ADHD/TTS/智能笔/MolScout RLVR）每个中文回答下方插入英文翻译，问题保持中文不动。

## Files Changed
- `MockInterview.md` — 每个中文回答块末尾追加 `**EN:**` 英文对照块（12 处；STAR 回答保留 S/T/A/R 标记；回答 3 的首句加粗与中文同步）
- `memory/2026-07-31-mockinterview-en-translations.md`（本文件）
- `memory/INDEX.md`（追加本行）

## Code Logic
1. **插入格式约定**：`**EN:**` 起始 + 与中文相同的段落结构；不改中文原文、不翻译问题行。后续修改此文件任一回答必须中英双语同步。
2. **Edit 锚点坑（重要）**：该文件标点全角/半角混用——题 1-7 用全角（，。（）），题 8-12 用半角（,()）。复制 Read 输出做 old_string 时按原样保留；题 8 首次因全角括号不匹配失败。
3. **子串锚点副作用**：题 4 中文回答以 `上。"` 结尾，用不含尾引号的子串 `上。` 做锚点导致闭合引号漂移到 EN 块末尾——两次补编辑归位（中文行尾补回 `"`、EN 末尾删多余 `"`）。**教训：锚点必须覆盖到行尾最后一个字符，含引号。**
4. **术语译法（后续英文材料复用）**：深圳指数科技 = Shenzhen Index Technology (Co.)（与 `cv/main_example.tex`、`nature_ai_lab_ra/main_en.tex` 一致）；组内相对优势 = group-relative advantage；模式坍塌 = mode collapse；拒识 = abstain/abstention；中间格式转换 = intermediate formats（numerical/topological 多角度压缩）；破音 = cracking；塑料感 = "plastic" synthetic feel；断点续传 = resumable (multi-threaded) downloads；追光计划 = the Zhiguang Program；港都会 = Hong Kong Metropolitan University；联培 = joint research program。
5. **风格**：口语面试语域（第一人称短句）；英文不用 em-dash（仓库英文写作约定），破折改冒号/逗号；数字、模型名、公式（Δz_j 更新式、std < 1e-8）原样保留。

## Key Decisions
- **只译回答不译问题**：按用户字面要求；问题 2/3/5 为中文面试官提问，保持原样便于对照练习。
- **块级对照而非逐段交错**：每个中文回答整体下方一个 EN 块，中文/英文各自成篇，适合整段背诵演练。
- **忠实翻译不纠错**：题 1「博二在读」按原文译 second-year（不擅自更新年级）；所有量化数字与中文一致。
- **ce-compound 判定**：纯内容翻译任务，无可复用工程模式（术语译法已记录在本文件第 4 条），不写 docs/solutions 条目。
