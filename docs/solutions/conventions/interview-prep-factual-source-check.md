---
title: 面试准备文档的技术声明必须与论文 main.tex 核对
date: 2026-08-01
category: conventions
module: documents
problem_type: convention
component: interview-prep
severity: high
applies_when:
  - "撰写或更新面试准备文档（Interview_Prep*.md、MockInterview.md）"
  - "面试准备中陈述论文的训练目标、损失函数、公式级技术细节"
  - "教授/面试官可能当场翻阅 paper 追问具体点的场景"
tags:
  - "interview-prep"
  - "fact-check"
  - "latex-source"
  - "shiftflow"
  - "elbo"
---

# 面试准备文档的技术声明必须与论文 main.tex 核对

## Context

面试准备文档（如 `Interview_Prep_MMLab_AI4S.md`）中关于论文方法的技术声明，如果只凭摘要文件或记忆撰写，可能写出与论文原文矛盾的说法。这类矛盾在高水平面试中是致命的——MMLab 招聘启事明确说"教授们完全有能力通过很短时间的阅读就抓出一些关键点，然后请候选人对某些具体的点进行解释"，候选人自己 prep 文档里的说法若与论文公式冲突，当场就会被抓。

**实际案例（2026-08-01 发现）：** 旧版面试 prep 中 ShiftFlow 的"为什么用 Flow 而不是扩散模型"写成"Flow 有精确的对数似然，不像 VAE 有下界、扩散有 ELBO"。但 `image_work/ShiftFlow_TCSVT/main.tex` 明确给出了条件变分下界（CVLB）公式，含 KL 项（真实后验 q(z_q|I_gt) vs 学习先验 p(z_p|I_m)）。若照此回答，教授翻到 CVLB 公式即戳破。

## Guidance

### 1. 公式级声明必须溯源

凡面试 prep 中出现以下类型声明，必须 Grep/Read 论文 `main.tex` 核对，不得凭摘要或记忆：

- 训练目标 / 损失函数（"用了/没用 ELBO、KL、对比损失"等）
- "我们的方法没有 X" 类否定声明（否定最容易被抓反例）
- 具体数字（指标、耗时、参数量、超参数）

核对方法：`Grep` 论文目录搜 `ELBO|variational|lower bound|likelihood|loss` 等关键词，直接读公式段落。

### 2. 与论文矛盾时，改话术而不是回避

发现 prep 与论文冲突后，正确做法是把该点改写为既准确又加分的版本。ShiftFlow 案例的修正话术：

> PDCNet 整体在条件变分下界（CVLB）下训练，KL 项度量真实后验与学习到的条件先验的差距；Flow 用在**先验这一侧**——标准 VAE 的固定标准正态先验无法随输入变化，KL 压不下去；Shift Flow 的可逆变换给出精确密度、shift 因子以掩码图像为条件，让每个输入有专属先验，KL 因此能真正被压小。

矛盾点由此变成卖点（KL 项正是 shift 因子存在的意义）。

### 3. 摘要文件（`*_work/*.md`）可作起点，不作终稿依据

`documents/references/*_work/` 的摘要文件是自动生成的（本案例中 ShiftFlow 摘要正确列出了 ELBO，但旧 prep 文稿与之不一致且未被发现）。写 prep 时先用摘要建立结构，再对**每个"最关键设计决策"段落**回源核对 main.tex。

### 4. 面试 prep 的项目覆盖 = 候选人 profile 全量

对照 CLAUDE.md 的 Publications 清单逐项核对 prep 覆盖度。2026-08-01 检查发现旧版漏了 TSAD（EAAI 一作在审）、PINet（TMM 二作在审）、manim（网易第三段工作）——招聘启事说"很可能就简历上的其中一项工作展开讨论"，简历上有的都必须能讲。
