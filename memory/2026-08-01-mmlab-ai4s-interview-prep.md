# 2026-08-01: MMLab AI4S 面试准备（全论文/项目五维度展开）

## Task/Requirement

用户明天面试香港中文大学多媒体实验室（MMLab）远程科研助理（方向：AI/生物/化学）。根据 `Interview_Prep.md` 中的任务说明与招聘启事（必问两题：自我介绍、介绍一项工作；教授可能当场翻 paper 追问选题动机/框架构成/设计选择理由/方法边界/实验设计），把每个论文、项目按五维度展开，详细写进 `Interview_Prep_MMLab_AI4S.md`。

执行时发现：前一版 `Interview_Prep_MMLab_AI4S.md` 已被重命名为 `.bak`（旧内容保留），故以 `documents/references/*_work/` 摘要 + 论文 main.tex 原文为准，重写完整新文件。

## Files Changed

- `Interview_Prep_MMLab_AI4S.md`（新建，~1000 行；旧版在同目录 `.bak`）
- `memory/2026-08-01-mmlab-ai4s-interview-prep.md`（本记录）
- `memory/INDEX.md`（追加索引行）

## Code Logic

文件结构（17 个项目 + 必问题 + 通用策略）：
- **〇 两个必问题**：MMLab 定制自我介绍（90s/30s 双版本，港都会 RA 前置、不提深势/追光）；「介绍一项工作」首选 DL-FSG 的 3-5 分钟口头脚本（问题→思路→设计→结果→边界），备选 TSAD/ADHD/SYS
- **一 AI4S**：DL-FSG(1)、MambaDTI(2)、MolScout RLVR(3)
- **二 生成模型**：SegPainter(4)、TRDM(5)、TSAD(6 新增)、ShiftFlow(7)、LHNet(8)、AFNN(9)、PINet(10 新增)
- **三 Agent**：ADHD(11)
- **四 实习**：SYS(12)、REVER(13)、GPTSoVits(14)、智能笔(15)、manim(16 新增)
- **五 竞赛**：gene_predict(17)
- **六 通用策略**（含新增「语言准备」中英术语表，指向 MockInterview.md 12 题中英对照）
- **七 深挖概率排序**（TSAD 升至第 3：MMLab 是多媒体实验室，扩散/T2I 对齐是其主场）

每个项目按五维度展开：选题动机与挑战 → 框架组成理由 → 设计选择/trade off 表 + 最关键决策 → 方法边界 → 对照/消融实验设计意图。

事实来源核对（防止凭记忆写错）：
- TSAD 细节全部取自 `image_work/TSAD_EAAI/main.tex`：两种失效模式（时间步上升/gap 过大）、State Rollback（未混合背景轨迹缓存 + 锚点 t_m>t_{i+1} 取最近）、Multi-Step（K=⌈Δt/Δt_max⌉）、Δt_max=20 最优、compute-matched 实验（baseline 拉 130 步对齐 TSAD 132.4 次调用）、效率 8.52s/132.4 calls vs 2.84s/50、多种子 120 prompts×5 seeds、指标 BERTScore/CLIPScore/ImageReward/QwenScore、消融 Vanilla/Rollback-Only/Multi-Step-Only/Full
- ShiftFlow 修正：main.tex 含 CVLB（条件变分下界）+KL 项（eqn:cvlb），旧稿「Flow 不像扩散有 ELBO」错误，改为「整体在 CVLB 下训练，Flow 用在先验侧使先验可学习且密度精确」——教授翻 paper 必查公式，此处在旧稿中最危险
- MambaDTI 补充具体数字（AUC 0.9897/Acc 0.9924）与 DL-FSG 对比话术（AUC 略低、Acc 略高，增量价值在可解释性+大蛋白鲁棒性）及「两篇区别」预案
- SegPainter 补 ISAT+SAM 半自动标注细节（用户分割图怎么来）
- SYS/REVER 节首加 ⚠️ 口头表述提醒（CV 内容规则 1/3：概括性表述、不提 Claude Code；文档内细节仅供自己理解）

## Key Decisions

- **重写成新文件而非编辑 .bak**：旧文件已被改名保留，说明用户有意存档旧版；新内容按任务要求写入原文件名
- **TSAD 排进重点前三**：招聘方是多媒体实验室（CV/ML 会议教授能短时间抓 paper 关键点），T2I 扩散对齐正中其主场，被当场翻 paper 概率高；其 compute-matched 实验（主动回应"提升是否只因算得多"）最能体现招聘启事强调的"实验设计背后的思考"
- **自我介绍以港都会 RA 前置**：同是香港高校、同是 AI4S，直接证明远程/跨境协作能出成果；规避深势/追光计划表述
- **ShiftFlow 话术改成"CVLB + Flow 在先验侧"**：诚实且准确，反而把 KL 项变成卖点（shift 因子让 KL 真正可压小）；面试中任何与论文公式矛盾的说法都是致命的
- **PINet/manim 补全但不进重点**：二作与实习小项目按"能讲清核心思路+设计决策"标准准备，PINet 明确说清自己负责的边界（PDE 卷积实现与实验，理论推导是一作导师）
