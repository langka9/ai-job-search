---
title: 教程化复盘法：AI 共建 Demo 的评审前全知识点内化
date: 2026-07-26
category: best-practices
module: demo
problem_type: best_practice
component: documentation
severity: medium
applies_when:
  - "需要为 AI 共建的代码/Demo 写教程或做深度复盘,目标是达到能脱稿讲解、白板推导的掌握度"
  - "面试或答辩前需要把项目每行代码讲透,消除挂名但讲不透的风险"
  - "文档引用的任何数字都必须来自可复现的实跑结果,不允许凭记忆或构造数据"
  - "核心算法需要手算示例,且手算必须与真实运行轨迹逐位对账"
  - "需要用 teach-back 验收掌握效果,并主动收录实现瑕疵与修法作为面试加分项"
tags: [tutorial-writing, interview-prep, teach-back, ground-truth-verification, grpo, ai-pair-programming, self-disclosure, documentation]
---

# 教程化复盘法：AI 共建 Demo 的评审前全知识点内化

## Context

本次要解决的问题不是"写一个 demo"，而是"把 AI 共建的 demo 内化成自己的东西"。具体情境：候选人（AI 博士在读）与 Claude Code 共建了一个 AI4S 分子优化 demo（GRPO 强化学习驱动的分子编辑），代码能跑、结果好看，但存在一个典型的面试风险——**挂名但讲不透每行代码**。简历上写了这个项目，面试官一旦现场代码走查（code walkthrough）或逐行追问"这一行为什么这么写""这个常数怎么来的"，只跑过 demo、没拆过实现的人立刻露馅。

候选人明确提出了两条硬要求：

1. **"完全熟悉"**——不是"知道大概流程"，而是能脱离代码口述设计决策、能手算核心算法的一步更新；
2. **点名 GRPO 要讲透**——这是 demo 里候选人最弱的环节（其技术栈强项在扩散模型/Mamba/CNN/attention，RL 是短板），而 GRPO 恰恰是这类"LLM/RL 驱动分子优化"项目最可能被深挖的算法。

此外还有一个已知的场景压力：即将到来的评审/面试会包含**现场代码走查**，不是 PPT 汇报。这意味着任何"我以为是这样"的模糊地带都会被戳穿——讲错一个数字、讲不出一个分支的存在理由，可信度就整体崩塌。

由此催生了一套方法：把"复盘一个 AI 共建产物"当作"编写一份给自己的教程"来做，用教学文档的标准（每个数字可复算、每个设计决策有据可查、每个瑕疵先自曝）倒逼真正内化。我们称之为**「教程化复盘法」**。

## Guidance

「教程化复盘法」共五步，按顺序执行，每步都有可操作的验收标准。

### 第一步：先实跑验证再落笔

**原则：未跑不写。** 引用任何数字（奖励值、AUC、迭代轨迹）之前，必须先重跑 demo 并与存档产物对账。

具体做法：

```bash
# Windows Git Bash 下先解决中文乱码,否则输出全是乱码
export PYTHONIOENCODING=utf-8

# 重跑 demo,注意 CLI 参数必须与存档产物生成时一致
python run_demo.py --goal "筛选 EGFR 潜在抑制剂"

# 与存档输出逐文件 diff 对账
diff data/run_output.json data/run_output.archived.json
```

**踩过的坑（务必记录进教程）**：`run_demo.py` 的 `--goal` 参数默认值是 `""`，而存档输出是用 `--goal "筛选 EGFR 潜在抑制剂"` 生成的。第一次复现时漏传 `--goal`，导致 diff 非空、一度怀疑代码被改过——实际上这个用法就写在 `run_demo.py` 的文件 docstring 里。教训：**复现产物前，先核对生成时的完整 CLI 参数，入口脚本的 docstring 是第一手依据。**

只有 diff 全空（或差异可完全解释）之后，教程里才允许引用该次运行的数字。

### 第二步：教程体例——用教学文档的结构倒逼完整覆盖

教程不是流水账，每章固定五段式结构：

1. **教学目标**：本章学完能做什么（动词开头，可检验，如"能手算一次 GRPO 优势归一化"）；
2. **代码精读**：`file:line` 锚点 + ≤8 行的短引用（不整段贴代码，迫使自己去定位"真正关键的那几行"）；
3. **概念展开**：从代码引出的概念讲解，只讲读者不懂的；
4. **「面试追问」框**：每章一个高压问题 + 答案锚点（指向具体 file:line）+ 2-3 句口头答法——这一框后来直接被 `/interview` 备战包整体复用；
5. **自测勾选项**：可打勾的检查清单（"能说出为什么 X 先于 Y 执行"之类）。

**深度校准到读者水平**：读者（候选人本人）精通 CNN/attention/SSM，这些基础一章不讲；RL/GRPO 是弱项，全部篇幅压上去。单章篇幅设上限，防止在某章无限展开而挤压弱项章节。

### 第三步：核心算法 ground truth 用临时脚本取真值（本方法的技术核心）

手算例题最大的陷阱是**用构造数据**——自己编的采样组、自己编的奖励，算出来的结果无法和真实运行对账，教学价值减半且容易算错了都不知道。正确做法是写一个一次性 trace 脚本，**import demo 自己的训练器，用同一个 seed 把真实轨迹打印出来**：

```python
# grpo_trace.py —— 一次性脚本,用完即删(在 demo/code/ 下运行)
import sys, json, math, os
sys.path.insert(0, os.getcwd())
from rlvr_schemas import OptimizationTask
from reward_codegen import generate_reward_spec
from grpo_trainer import GRPOTrainer, apply_edits, EDIT_LIBRARY, _softmax

task = OptimizationTask(**json.load(open('../data/optimization_task.json', encoding='utf-8')))
spec = generate_reward_spec(task)
tr = GRPOTrainer(task, spec)          # seed 来自任务 JSON(seed=42),不重写训练逻辑
ref = task.reference['smiles']
for it in (1, 2):
    group = tr._sample_group()        # 真实采样组(与 demo 同一代码路径)
    rewards = []
    for seq in group:
        smi, edits = apply_edits(ref, seq)
        rewards.append(tr.suite.score(smi, edits).reward)
    mean = sum(rewards) / len(rewards)
    std = math.sqrt(sum((r - mean) ** 2 for r in rewards) / len(rewards))
    tr._update(group, rewards)
    print(f"it{it}: mean={mean} std={std:.4f} logits={tr.logits}")
```

要点：

- **不重写训练逻辑**，直接 import `grpo_trainer`，保证 trace 的就是线上跑的那套代码；
- **同一 seed（42）**，保证教程里的数字和任何人复跑的结果逐位一致；
- 教程里的手算例**全部使用真实轨迹**（真实采样组、真实奖励），不用任何构造数据；
- 手算结果与脚本输出**逐位对账**（见 Examples 的具体数字）；
- 脚本**用完即删**——它是取真值的脚手架，不进仓库、不进教程，教程只保留它产出的数字。

### 第四步：teach-back 验收——让用户（候选人）讲回来

教程写完不代表学会了。验收方式是 teach-back：

1. 用户先复述 **2 分钟口述版**（不看稿讲清 GRPO 在 demo 里怎么工作）；
2. 再**独立手算一格更新**（给定一组真实奖励，手算优势与一次 logits 更新量）。

**关键纪律：用户算错时不直接给答案。** 改为提供两件东西让其自诊断：

- **全量数据**：该次迭代的 16 次抽取全表（每个候选被抽中几次、各自奖励），让用户有完整的重算原料；
- **高频错点清单**：本次总结出的三个——(a) `−π` 项的次数数错（按候选数而非按抽取次数）；(b) 按"抽取"还是按"候选"聚合搞混；(c) 负优势对应的 `−π` 项符号为正（负负得正）漏处理。

用户拿着全量数据对照错点清单自己找到错误，比被直接告知答案的记忆强度高得多。

### 第五步：蓝军式自曝——把实现陷阱与瑕疵主动写进教程

最后一道工序是扮演蓝军攻击自己的实现，把"面试官如果够毒辣会问什么"提前写进教程并备好答法。本次收录的自曝项：

- **`grpo_trainer.py:145-146` 的执行顺序陷阱**：`_update` 先于 `_stat` 执行，因此 `top_edits` 反映的是**更新后**的策略偏好，不是本次采样时的策略——讲演进趋势时必须说清楚这个时间差（且"top_edits 自第 3 轮稳定"不等于"第 3 轮起冻结"：3-8 轮更新仍在发生，9-12 轮才是 std≈0 的真冻结）；
- **信用归属问题**：GRPO 的信用归**采样动作**而非**生效编辑**——`noop`（空操作）因为在优势高的组里被反复采样而进了 it1 的 top3，表面看像"什么都不做反而被奖励"，必须能解释这是采样信用与编辑效果的区别；
- **rationale 对未知靶点过度声明**：demo 会给没在训练靶点集合里的蛋白也生成很确定的优化理由——属于过度声明，教程里给出修法（对 out-of-distribution 靶点降级措辞/加不确定性提示）；
- **空 `__builtins__` ≠ 完整沙箱**：demo 的代码执行隔离只是清了 `__builtins__`，挡不住 `().__class__.__mro__` 这类逃逸，诚实标注"这是 demo 级隔离，不是生产沙箱"；
- **demo 版 GRPO 省略了 KL 散度项与 ratio clip**：相对论文原版做了简化，教程里明确标注"教学简化版"，避免面试时把简化当原创或被发现讲不出 KL 项的作用。

**红线（贯穿全程）**：

- **mock 与真实数字永不混写**——预测/演示用数值一律标注"（mock 推理）"；真实论文结果（如 DUD-E 基准 AUC 0.99）标注来源为真实论文。两类数字在同一段落出现时，标注各自归属；
- **未跑不写**——任何没在当前环境重跑验证过的数字，不进入教程。

## Why This Matters

**为什么有效：**

1. **ground truth 取自真实 trace，使手算可验证。** 教学里最常见的失败是"例题是自洽的虚构"——算错了无外部参照。用同一 seed 从 demo 自己的训练器里取真值，手算就有了裁判：算完和 trace 逐位对账，对不上就是算错了，没有含糊空间。这一步把"我觉得我会了"变成了可证伪的命题。
2. **teach-back 暴露的是"以为会了"的错觉。** 看懂教程和能独立复算之间隔着真实的鸿沟——本次用户首算结果是 0.2223，与真值 0.433 差了一倍多，正是"看的时候都懂、动手才发现聚合方式搞错了"的典型。不给答案、给全量数据和错点清单的自诊断方式，让用户自己走完"错→定位→修正"的闭环，这一遍比读十遍教程都牢。
3. **蓝军自曝把瑕疵变成加分项。** 面试里被问出一个你不知道的瑕疵是减分；主动讲出"这个 demo 有三处教学简化、一处信用归属的 subtleties，我是这么理解的"则是强烈的加分信号——它证明你真的逐行读过、并且有能力批判性审视自己的代码。自曝不是示弱，是把攻击面提前转化为展示深度的机会。

**不做的后果：** 最直接的后果是面试被逐行追问时露馅——"这个 top3 里为什么有 noop""你的优势归一化用总体标准差还是组内标准差""这 0.99 是你跑的还是引用的"——任何一问答错，简历上整个项目的可信度连带受损。对 AI 共建产物而言，"能跑"与"能讲透"之间的缺口不会自动弥合，只会越拖越大；没有一套强制对账与 teach-back 的流程，人很容易停在"跑通过 + 大概懂"的舒适区，直到在评审现场付出代价。

## When to Apply

- **AI 共建产物的面试/答辩/评审前内化**：代码大部分由 AI（如 Claude Code）生成、自己挂名或要讲授的场景，尤其是已知会有现场代码走查的场合；
- **需要把算法讲到能手算的教学场景**：给自己写教程、给团队写 onboarding 材料、准备技术分享——凡是"听众/面试官可能要求你当场推一遍"的内容；
- **任何"数字必须可复算"的教学文档**：文档中引用的每个实验数字都必须能被任何人在同一环境下重跑得到；做不到这一点的文档，其数字一概按不可信处理；
- 反向判断：纯一次性脚本、不向外展示、无复盘价值的代码，不必动用这套流程——它的成本（trace 脚本 + teach-back + 蓝军清单）是为"要讲给别人听且经得起追问"准备的。

## Examples

本次实例：AI4S 分子优化 demo（MolScout，GRPO 强化学习驱动分子编辑，目标"筛选 EGFR 潜在抑制剂"）的教程化复盘，产出 `docs/tutorials.md`。

**规模与产出**：961 行教程，13 章 + GRPO 手算附录；teach-back 两轮通过；教程中的「面试追问」框被 `/interview` 备战包直接复用，无需改写。

**复现对账（第一步）**：`run_demo.py --goal "筛选 EGFR 潜在抑制剂"` 重跑后与存档 `data/*.json` diff 全空（三个对账：筛选输出/优化输出/生成的验证程序）；期间发现并记录 `--goal` 默认值坑与 `PYTHONIOENCODING=utf-8` 乱码坑。

**GRPO 手算与真值对账（第三、四步）**，临时 trace 脚本（seed=42，import `grpo_trainer`）打印真实轨迹，教程手算例全部取自该轨迹：

- **第 1 次迭代（it1）**：组内奖励 mean = 0.375，std ≈ 0.4841；优势两值 A_pass ≈ +1.291 / A_fail ≈ −0.775；`fluorinate` 动作的 logit 更新量 Δz_fluorinate = +0.4648。手算与脚本输出逐位一致。
- **第 2 次迭代（it2）**：优势为 A_pass = +√3 ≈ +1.732 与 A_fail = −1/√3 ≈ −0.577；Δz_fluorinate ≈ +0.433，更新后 z = 0.8978。

**teach-back 实战（第四步）**：用户独立手算 it2 的一格更新，首算得 0.2223（错）。不告知答案，提供 16 次抽取全表 + 三条高频错点（−π 项次数、按抽取 vs 按候选聚合、负优势的 −π 项符号）。用户自诊断为"采中/未采中项配错"（即把按抽取计数错配成按候选计数），重算得 ≈0.433，与实跑 trace 一致——teach-back 第二轮通过。

**蓝军自曝清单落位（第五步）**：`grpo_trainer.py:145-146` 的 `_update` 先于 `_stat`（top_edits 是更新后策略）、noop 因采样信用进 it1 top3、未知靶点 rationale 过度声明及修法、空 `__builtins__` 沙箱局限、demo 版 GRPO 省略 KL/clip 的诚实标注——五项全部写入教程对应章节的「面试追问」框。

**红线执行示例**：教程中出现的 DUD-E 基准 AUC 0.99 明确标注为真实论文结果（ICBBB 2026 一作工作）；demo 内的预测性数值一律带"（mock 推理）"后缀，两类数字全文无一处混写。

## Related

- [docs/solutions/design-patterns/real-but-degradable-demo.md](../design-patterns/real-but-degradable-demo.md) — 建设侧姊妹篇：该模式定义 demo 怎么**建**（机制全真、依赖可降级、边界声明、数字出自实跑）；本文定义建完之后怎么**内化**（实跑对账、教程体例、真值脚本、teach-back、蓝军自曝）。本文的 mock/真实数字红线直接延伸其规则 4。
- [memory/2026-07-24-molscout-rlvr-upgrade.md](../../../memory/2026-07-24-molscout-rlvr-upgrade.md) — GRPO/RLVR 轨道的实现记录（实跑数字的原始出处）。
- [memory/2026-07-26-demo-tutorial-interview-prep.md](../../../memory/2026-07-26-demo-tutorial-interview-prep.md) — 本方法的首次应用记录。
- CONCEPTS.md 条目：MolScout、Real-but-Degradable Demo、教程化复盘法。
