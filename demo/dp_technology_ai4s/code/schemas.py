# -*- coding: utf-8 -*-
"""MolScout 结构化数据定义。

将智能体的任务与输出全部显式建模为结构化槽位：
- 输入侧：TaskSpec（靶点 + 分子集合 + 置信度阈值）
- 输出侧：Prediction / InterpretabilityReport / ScreeningReport

设计动机（与 MambaDTI 论文及项目提议一致）：
"理解问题" → "填充结构化槽位"，降低意图漂移；
每条结论携带证据来源，保证报告可溯源、可审阅。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any


@dataclass
class TaskSpec:
    """解析后的结构化筛选任务。"""
    target: str                       # 靶点蛋白名（DUD-E 命名，如 egfr）
    molecules: List[Dict[str, str]]   # [{"name": ..., "smiles": ...}]
    goal: str = ""                    # 自然语言研究目标（可选）
    confidence_threshold: float = 0.6  # 低于该置信度触发拒识/回流


@dataclass
class Prediction:
    """单个分子的结合活性预测。"""
    name: str
    smiles: str
    binding_probability: float
    active: bool
    rank: int = 0
    key_groups: List[str] = field(default_factory=list)  # 分子级关键官能团


@dataclass
class InterpretabilityReport:
    """靶点级可解释性结论（跨分子聚合）。"""
    type_I_groups: List[str] = field(default_factory=list)   # binder 独有
    type_II_groups: List[str] = field(default_factory=list)  # binder 富集
    rationale: str = ""


@dataclass
class ScreeningReport:
    """智能体最终产出：预测 + 证据 + 置信度 三位一体。"""
    target: str
    goal: str
    literature_summary: str
    predictions: List[Prediction]
    interpretability: InterpretabilityReport
    confidence: float
    abstain: bool                      # True = 置信度不足，显式拒识
    abstain_reason: str = ""
    provenance: Dict[str, str] = field(default_factory=dict)  # 各字段证据来源

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=indent)

    def to_markdown(self) -> str:
        lines = [
            f"# MolScout 虚拟筛选报告 — 靶点 {self.target}",
            "",
            f"**研究目标**：{self.goal or '（未指定）'}",
            f"**整体置信度**：{self.confidence:.2f}"
            + (f"（低于阈值，已拒识：{self.abstain_reason}）" if self.abstain else ""),
            "",
            "## 靶点背景（文献检索摘要）",
            self.literature_summary,
            "",
            "## 预测结果",
            "",
            "| 排名 | 分子 | 结合概率 | 判定 | 关键官能团 |",
            "|---|---|---|---|---|",
        ]
        for p in self.predictions:
            lines.append(
                f"| {p.rank} | {p.name} | {p.binding_probability:.3f} | "
                f"{'活性' if p.active else '非活性'} | {', '.join(p.key_groups) or '—'} |"
            )
        lines += [
            "",
            "## 可解释性分析（靶点级）",
            f"- I 型官能团（binder 独有）：{', '.join(self.interpretability.type_I_groups) or '—'}",
            f"- II 型官能团（binder 富集）：{', '.join(self.interpretability.type_II_groups) or '—'}",
            f"- 结论：{self.interpretability.rationale}",
            "",
            "## 证据来源",
        ]
        lines += [f"- {k}：{v}" for k, v in self.provenance.items()]
        return "\n".join(lines)
