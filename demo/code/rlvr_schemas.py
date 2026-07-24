# -*- coding: utf-8 -*-
"""MolScout-RLVR 结构化数据定义（分子优化轨道）。

与 schemas.py（虚拟筛选轨道）平行，将「可验证奖励分子优化」的全部中间产物
显式建模为结构化槽位：

- 输入侧：OptimizationTask（参考分子 + 自然语言优化目标 + GRPO 配置）
- 奖励侧：RewardSpec / Constraint（LLM 从目标中提取的靶点特异性约束，
  并渲染为可执行验证代码 —— 奖励是"可审计的程序"，不是黑箱打分）
- 过程侧：CandidateRecord（候选分子 + 编辑推理链 + 逐项验证结果）
- 输出侧：OptimizationReport（最优候选 + 优化轨迹的事实性分析）

设计动机（与项目提议一致）：
奖励函数 = LLM 生成的验证程序（RDKit 类规则 + 已发表活性预测模型），
每个候选必须逐项通过客观检查才获得奖励 1，否则为 0 —— 从机制上
避免 RLHF 的 reward hacking，且验证标准随任务逐条生成（per-prompt），
突破现有方法"一套统一评分"的限制。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional


@dataclass
class OptimizationTask:
    """分子优化任务：参考分子（已结合靶点的先导）+ 自然语言优化目标。"""
    target: str                          # 靶点蛋白名（DUD-E 命名，如 egfr）
    reference: Dict[str, str]            # {"name": ..., "smiles": ..., "note": ...}
    goal: str                            # 自然语言优化目标（含靶点特异性约束）
    grpo: Dict[str, Any] = field(default_factory=dict)  # iterations/group_size/lr/seed


@dataclass
class Constraint:
    """单条可程序化验证的约束（RewardSpec 的组成单元）。

    kind 取值（demo 内置 5 类，与 reward_codegen 的模板一一对应）：
      validity        SMILES 合法性
      motif_keep      必须保留的子结构（如药效骨架）
      motif_absent    必须去除的子结构（如特定卤素）
      ring_count_max  环数上限（拓扑复杂度约束）
      affinity_min    预测结合活性下限（DL-FSG/DTFF 内核）
    """
    cid: str                             # 约束编号（c1, c2, ...）
    kind: str
    description: str                     # 人类可读的约束来源（对齐自然语言目标）
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RewardSpec:
    """LLM 从优化目标中提取并生成的奖励规格：约束集 + 判定规则。

    reward_rule = "all_pass"：全部约束通过 → reward 1，否则 0（RLVR 二元奖励）。
    generated_code：渲染出的可执行验证程序文本（可落盘审计）。
    """
    task_summary: str
    constraints: List[Constraint]
    reward_rule: str = "all_pass"
    generated_by: str = ""               # 生成路径标注（mock 模板 / LLM API）
    generated_code: str = ""             # 可执行验证程序（verify(smiles, helpers)）


@dataclass
class CandidateRecord:
    """一个优化候选：SMILES + 得到它的编辑推理链 + 逐项验证结果。"""
    smiles: str
    edits: List[str]                     # 编辑序列 = 该候选的"推理链"
    reward: float                        # all_pass → 1.0 else 0.0
    checks: Dict[str, bool] = field(default_factory=dict)   # cid → 是否通过
    detail: str = ""                     # 首条未通过约束的说明（拒识证据）


@dataclass
class IterationStat:
    """一轮 GRPO 迭代的组统计（优化轨迹的事实性度量）。"""
    iteration: int
    mean_reward: float
    pass_rate: float                     # 组内 all_pass 比例
    fail_counts: Dict[str, int]          # 各约束未通过次数（定位瓶颈约束）
    top_edits: List[str]                 # 当前策略下概率最高的编辑（策略快照）


@dataclass
class OptimizationReport:
    """优化智能体最终产出：候选 + 证据 + 轨迹分析 三位一体。"""
    target: str
    goal: str
    reference_name: str
    reference_smiles: str
    reward_spec: RewardSpec
    iterations: List[IterationStat]
    top_candidates: List[CandidateRecord]
    policy_final: Dict[str, float]       # 训练后各编辑的最终概率（推理偏好变化）
    analysis: str                        # 轨迹分析结论（事实指标，非 LLM 主观判断）
    provenance: Dict[str, str] = field(default_factory=dict)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=indent)

    def to_markdown(self) -> str:
        lines = [
            f"# MolScout-RLVR 分子优化报告 — 靶点 {self.target}",
            "",
            f"**参考分子**：{self.reference_name}",
            f"**优化目标**：{self.goal}",
            f"**奖励规则**：{self.reward_spec.reward_rule}"
            f"（{len(self.reward_spec.constraints)} 条程序验证约束，全部通过才得奖励）",
            "",
            "## 奖励规格（LLM 生成的验证程序所编码的约束）",
            "",
            "| 编号 | 类型 | 说明 |",
            "|---|---|---|",
        ]
        for c in self.reward_spec.constraints:
            lines.append(f"| {c.cid} | {c.kind} | {c.description} |")
        lines += [
            "",
            "## 优化轨迹（GRPO 组内相对优势，逐轮统计）",
            "",
            "| 迭代 | 平均奖励 | 通过率 | 高概率编辑（策略快照） |",
            "|---|---|---|---|",
        ]
        for it in self.iterations:
            lines.append(
                f"| {it.iteration} | {it.mean_reward:.2f} | {it.pass_rate:.0%} | "
                f"{', '.join(it.top_edits)} |"
            )
        lines += [
            "",
            "## 最优候选（通过全部程序验证）",
            "",
            "| 候选 SMILES | 编辑推理链 | 奖励 |",
            "|---|---|---|",
        ]
        for c in self.top_candidates:
            lines.append(f"| `{c.smiles}` | {' → '.join(c.edits) or '（无编辑）'} | {c.reward:.0f} |")
        lines += [
            "",
            "## 轨迹分析（事实性指标，非主观判断）",
            self.analysis,
            "",
            "## 证据来源",
        ]
        lines += [f"- {k}：{v}" for k, v in self.provenance.items()]
        return "\n".join(lines)
