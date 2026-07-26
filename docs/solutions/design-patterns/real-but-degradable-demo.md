---
title: Real-but-Degradable Demo Pattern（真实但可降级）
date: 2026-07-24
category: design-patterns
module: demo
problem_type: design_pattern
component: development_workflow
severity: medium
applies_when:
  - "Building a code demo that reviewers will read but may never run"
  - "Demo must reproduce in any environment (no GPU / API keys / third-party deps) without faking results"
  - "Showcasing research code whose real dependencies (torch/rdkit/langgraph/LLM API) are heavy"
tags: [demo, mock, degradable, reproducibility, grpo, rlvr, job-application]
---

# Real-but-Degradable Demo Pattern（真实但可降级）

## Context

求职/评审场景下的技术 demo 有一个结构性矛盾：评审者**读代码 > 跑环境**，但 demo 又必须声称"一键可复现"。真实依赖（GPU 权重、rdkit、langgraph、LLM API）在任何评审环境都不可假设；纯 mock 又会在代码评审时露馅、损害可信度。本仓库的 MolScout demo（筛选轨道 + RLVR 优化轨道）两次使用同一套模式化解该矛盾。

## Guidance

**算法机制全部真实，重依赖全部可降级，降级路径显式标注。** 四条规则：

1. **机制不压缩，规模压缩**。核心算法按论文/生产结构完整实现，只压缩数据规模与动作空间。例：GRPO 训练器用纯 Python 在 7 条片段编辑的离散空间上实现完整的组采样 → 组内标准化优势 `(r-mean)/(std+eps)` → REINFORCE 闭式更新（`onehot - probs`）——与 TRL/verl 生产路径同构，CPU 秒级跑完。
2. **每个重依赖一个可降级接口**。`try: import torch/rdkit/langgraph except ImportError` 兜底；确定性 mock 用哈希/规则保证输出稳定且叙事正确（如 mock 预测器让阳性对照必然排前：`md5(target|smiles)` 基线 + 药效团命中加成）。langgraph 缺失时提供同逻辑串行回退。
3. **降级边界写进代码注释、README 能力边界节与输出 provenance 字段**（如"活性判定：DL-FSG（mock 推理）"）——诚实性本身是评审加分项，隐藏降级才是风险。
4. **确定性可复现**：固定随机种子（`random.Random(seed)` 注入配置），所有 README/主页引用数字必须来自实跑，禁止手编。

```python
# 模式骨架（model.py / verifiers.py 实际形态）
try:
    from rdkit import Chem as _Chem
    _HAS_RDKIT = True
except ImportError:      # demo 默认路径：无 rdkit 也能跑通全流程
    _Chem, _HAS_RDKIT = None, False

def check_validity(smiles):
    if _HAS_RDKIT:
        return _Chem.MolFromSmiles(smiles) is not None
    ...                  # 纯 Python 结构检查兜底（字符集/括号配平/成环配对）
```

## Why This Matters

评审环境中任何 `pip install` 失败都会让 demo 印象归零；而"代码真实"是区别于 PPT 型申请者的核心证据。该模式让同一份代码同时满足两种评审方式：跑的人任何机器上一键复现完整流程，读的人看到与生产同构的算法结构与清晰的生产接入点（`--weights`、LLM API 同一 schema）。两次应用（LangGraph 筛选工作流、GRPO 优化器）验证了其可迁移性。

## When to Apply

- 申请材料、技术评审、比赛答辩中的可运行 demo
- 依赖重型库但想保持仓库零依赖可跑的工具脚本
- 需要"数字必须真实"的一切展示物（README 表格、主页指标）

## Examples

- `demo/code/model.py`：`DTFF`（真实 nn.Module 架构，可加载权重）与 `MockPredictor`（确定性哈希 + 药效团规则）暴露同一 `predict(smiles, target)` 接口，`load_predictor(weights)` 工厂按环境自动选择。
- `demo/code/grpo_trainer.py`：离散编辑空间上的完整 GRPO；实跑 12 轮通过率 38%→100%，策略收敛 fluorinate 83%——README 引用此真实数字。
- 反例（曾踩坑）：初版回流逻辑 `retries` 计数不自增导致死循环——降级路径也必须按真实逻辑测试，不能假设"只是 demo"就免于验证。

## Related

- [memory/2026-07-23-dp-application-package.md](../../../memory/2026-07-23-dp-application-package.md) — 模式首次应用（筛选轨道）
- [memory/2026-07-24-molscout-rlvr-upgrade.md](../../../memory/2026-07-24-molscout-rlvr-upgrade.md) — 模式第二次应用（RLVR 优化轨道）
- [docs/solutions/best-practices/ai-built-demo-tutorial-mastery.md](../best-practices/ai-built-demo-tutorial-mastery.md) — 内化侧姊妹篇：demo 建成后的评审前教程化复盘（实跑对账 / 真值脚本 / teach-back / 蓝军自曝）
