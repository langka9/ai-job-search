# 2026-07-24: MolScout 升级为 RLVR 分子优化智能体（proposal + demo + 主页）

## Task/Requirement
Per `Idea2ProposalDemo.md`：①用 `/pdf-converter` 把 `documents/postings/DP Technology - AI Agent.pdf` 与 `arxiv.2512.20469.pdf` 解析为同目录 .md；②以岗位要求和 `NewIdea1/2/3.md`（同事讨论想法）完善 `demo/proposal.md` 与 demo；③更新个人主页。proposal 需 ≤500 字且含 具体目标/核心价值/可行性简析 三部分；demo 需附文档、关键代码、数据集（脱敏）。

## Files Changed

### Created
- `documents/postings/DP Technology - AI Agent.md` — MinerU flash-extract（岗位要求全文）
- `documents/postings/arxiv.2512.20469.md` — 42 页，超 flash 20 页限制，按 `--pages 1-20/21-40/41-60` 分段解析后 `cat` 拼接（43-60 探测报错确认 42 页结束）
- `demo/code/rlvr_schemas.py` — 优化轨道结构化定义（OptimizationTask/RewardSpec/CandidateRecord/OptimizationReport）
- `demo/code/reward_codegen.py` — 自然语言目标 → 约束集 → 可执行验证程序（mock LLM 规则模板；LLM API 接入点预留同一 schema）
- `demo/code/verifiers.py` — 受限命名空间 exec 生成代码；helpers 三层可降级（RDKit/纯 Python；活性判定复用 model.load_predictor）
- `demo/code/grpo_trainer.py` — 纯 Python GRPO：softmax 编辑策略、组采样、组内标准化优势、REINFORCE 闭式更新；`apply_edits` 只记录实际生效编辑
- `demo/code/run_rlvr_demo.py` — 优化轨道 CLI 入口
- `demo/data/optimization_task.json`（EGFR/Gefitinib 任务）、`demo/data/generated_reward_egfr.py`（生成的验证程序落盘）、`demo/data/rlvr_sample_output.json`（实跑产物）

### Modified
- `demo/proposal.md` — 重写为「基于可验证奖励的分子优化智能体」，严格 500 字（含标题标点）
- `demo/README.md` — 保留飞书示例 7 节结构，新增能力 5-7 与原理 4-7（验证程序生成/GRPO/轨迹分析/微调与编排分工）
- `documents/homepage/index.html` — MolScout 卡片改 RLVR 叙事（标题/描述/flow 节点 parse_goal→reward_codegen→grpo_optimize→verify_gate→trace_analysis→report），meta description 同步；保留 3 图画廊、无出站链接（沿用 2026-07-23 决定）

## Code Logic

### 叙事主线（NewIdea1/2/3 的融合）
- NewIdea1（RLVR）：LLM 只做验证程序生成者、不做结果裁判（否则被训模型上限=裁判模型）；RDKit 类规则+已发表模型客观判定，all_pass=1 else 0，机制上避免 reward hacking；GRPO 原生 per-prompt 奖励 → 验证标准随任务生成。
- NewIdea3（选 optimization 而非 de novo）：有参考分子=可验证锚点；用事实统计量（通过率曲线/瓶颈约束迁移/编辑偏好漂移）把输出提升转译为推理链质量证据。
- NewIdea2（微调 vs 编排分工）：单次预测沉淀为模型权重（DL-FSG/MambaDTI），多步「生成→验证→再生成」属编排层；README 原理 7 显式写出该判断。
- 已发表模型的新角色：DL-FSG/MambaDTI 不只是被引用的成果，直接充当 RLVR 奖励中的活性验证信号（`verifiers.make_helpers` 复用 `load_predictor`）。

### GRPO demo 的"小规模但真实"设计
- 动作空间 = 7 条片段编辑（针对 Gefitinib SMILES 子串）；候选 = 策略采样 2 条编辑；纯 Python softmax + random.Random(seed=42)，CPU 秒级、确定性复现。
- 优势 = 组内 (r-mean)/(std+eps)，std≈0 时跳过更新（组内无学习信号）；更新 = onehot−probs 闭式得分函数。
- 实跑数字（README/主页引用，禁手编）：通过率 38%→100%（前 1/3 轮均值 56%→后 1/3 轮 100%），策略收敛 fluorinate 83%/dechlorinate 10%，早期瓶颈约束 c3（去氯，11 次）后期归零。
- mock 药效团先验 `["N=CN=C","C#C","Cl"]` 使脱氯损失预测活性（0.45-0.70 vs 0.5 阈值 ~80% 通过）→ 制造真实 trade-off 学习信号。

### 岗位论文（arXiv:2512.20469）对齐话术
Bohrium+SciMaster 的 validation gates / execution traces /「interpret–invoke–verify」/ flywheel（在线执行→离线改进）——README 演进方向第 3 条把 demo 的验证门与轨迹分析映射到这些概念， proposal 核心价值 (3) 直接引用。

## Key Decisions

1. **proposal 主线从"虚拟筛选"升级为"可验证奖励分子优化"**：岗位基础模型方向原文要求"可控、可评估、可迭代的生成模型与优化框架"，RLVR 想法是三份 NewIdea 的交集；筛选轨道保留为验证内核与 README 轨道一，简历无 MolScout 字样无需联动改。
2. **沿用"真实但可降级"原则**：rdkit/torch/langgraph 全部可选，零依赖一键复现；mock 路径在代码与 README 中显式标注，生产接入点（LLM API、TRL/verl、真实权重）预留同一接口。
3. **500 字按最严口径压线**：含标题与标点、逐 Latin 字符计数 = 500；计数脚本 `re.sub(r'[#*\s]','',text)` 后 len。
4. **PDF 分段解析**：flash-extract 限 20 页；arxiv 42 页分 3 段 + 拼接，无需 token 的 flash 模式即可，未走 auth 的 extract。
5. **主页验证沿用既定配方**：本地 http.server 8899 + webbridge；截图易拍到相邻节（用户浏览器位置跳变）——先 `scrollTo(el.offsetTop-60)` 再立即截图才稳。

## Pending
- 主页部署：`documents/homepage/` 是独立 git 仓库（github.io），需在部署前 push（链接见该目录 README.md）。
