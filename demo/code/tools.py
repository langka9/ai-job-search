# -*- coding: utf-8 -*-
"""MolScout 智能体工具层。

每个工具对应 LangGraph 工作流中的一个节点能力：
- parse_task            任务解析（自然语言 → TaskSpec 结构化槽位）
- search_literature     文献/知识检索（当前为结构化模板，预留 API 接口）
- predict_binding       配体-靶点活性预测（DL-FSG / DTFF 内核）
- score_functional_groups  双层级可解释性评分（分子级 + 靶点级）
- confidence_gate       置信度门控（低置信拒识/回流）

设计原则：每条输出都标注证据来源（provenance），报告可审阅。
"""
from __future__ import annotations

import csv
from typing import Dict, List, Tuple

from schemas import TaskSpec, Prediction, InterpretabilityReport
from model import load_predictor, MockPredictor

# ── 靶点知识库（demo 内置 2 例；生产环境接文献检索 API / 企业内部库） ──
TARGET_KNOWLEDGE: Dict[str, Dict[str, object]] = {
    "egfr": {
        "summary": (
            "EGFR（表皮生长因子受体）是非小细胞肺癌等实体瘤的关键驱动靶点；"
            "已上市抑制剂（Gefitinib、Erlotinib、Osimertinib）均以 4-苯胺基喹唑啉"
            "或类似杂环骨架占据 ATP 结合口袋。文献提示：疏水区芳香环与铰链区氢键"
            "供体/受体是活性的主要决定因素。"
        ),
        "type_I": ["4-anilinoquinazoline"],
        "type_II": ["ethynylphenyl", "morpholine"],
    },
    "hivpr": {
        "summary": (
            "HIV-1 蛋白酶（hivpr, 99 aa）是抗艾滋病药物经典靶点；已知抑制剂多含"
            "羟乙胺/脲类过渡态模拟基团，杂原子富集 motif 与结合显著相关。"
        ),
        "type_I": ["hydroxyethylamine"],
        "type_II": ["urea", "heteroatom-motif"],
    },
}


def parse_task(goal: str, target: str, molecules_csv: str,
               confidence_threshold: float = 0.6) -> TaskSpec:
    """任务解析：显式参数 + 自然语言目标 → 结构化 TaskSpec。

    生产版本中该节点由 LLM 完成槽位填充（参见 agent_graph.parse_task_node），
    demo 中靶点与分子表由 CLI 显式给出，LLM 仅补充目标描述。
    """
    molecules: List[Dict[str, str]] = []
    with open(molecules_csv, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            molecules.append({"name": row["name"], "smiles": row["smiles"]})
    return TaskSpec(target=target.lower(), molecules=molecules, goal=goal,
                    confidence_threshold=confidence_threshold)


def search_literature(target: str) -> Tuple[str, str]:
    """文献/知识检索：返回 (摘要, 证据来源)。

    当前为内置知识库模板；生产接入点：Semantic Scholar API / 内部文献库，
    配合 Uni-Parser 类多模态解析引擎处理图表与分子结构式。
    """
    kb = TARGET_KNOWLEDGE.get(target)
    if kb is None:
        return (f"未检索到靶点 {target} 的内置知识，建议接入外部文献库后重试。",
                "内置知识库（未命中）")
    return str(kb["summary"]), "内置知识库（对接文献检索 API 的占位实现）"


def predict_binding(spec: TaskSpec, weights: str = None) -> List[Prediction]:
    """活性预测：DL-FSG / DTFF 内核，输出逐分子结合概率并排名。"""
    predictor = load_predictor(weights)
    preds: List[Prediction] = []
    for mol in spec.molecules:
        p = predictor.predict(mol["smiles"], spec.target)
        key = (predictor.key_groups(mol["smiles"], spec.target)
               if isinstance(predictor, MockPredictor) else [])
        preds.append(Prediction(name=mol["name"], smiles=mol["smiles"],
                                binding_probability=p, active=p >= 0.5,
                                key_groups=key))
    preds.sort(key=lambda x: x.binding_probability, reverse=True)
    for i, p in enumerate(preds, 1):
        p.rank = i
    return preds


def score_functional_groups(target: str, preds: List[Prediction]) -> InterpretabilityReport:
    """双层级可解释性评分（MambaDTI 评分函数的 demo 版）。

    分子级：见 Prediction.key_groups（移除-观测反事实评分的简化）；
    靶点级：聚合全部活性分子的关键基团，区分 I 型（binder 独有）/ II 型（富集）。
    """
    kb = TARGET_KNOWLEDGE.get(target, {})
    actives = [p for p in preds if p.active]
    observed = {g for p in actives for g in p.key_groups}
    type_I = [g for g in kb.get("type_I", []) if not observed or g in observed]
    type_II = [g for g in kb.get("type_II", [])]
    if actives and observed:
        rationale = (f"在 {len(actives)} 个预测活性分子中观察到关键基团 "
                     f"{', '.join(sorted(observed))}，与靶点 {target} 已知 "
                     f"binder 的结构特征一致，支持预测结论的化学合理性。")
    else:
        rationale = "未在候选集中发现与已知 binder 一致的官能团，结论可信度有限。"
    return InterpretabilityReport(type_I_groups=type_I, type_II_groups=type_II,
                                  rationale=rationale)


def confidence_gate(spec: TaskSpec, preds: List[Prediction],
                    interp: InterpretabilityReport) -> Tuple[float, bool, str]:
    """置信度门控：预测强度 × 证据一致性 × 靶点覆盖度。"""
    if not preds:
        return 0.0, True, "候选分子为空"
    top = preds[0].binding_probability
    n_active = sum(p.active for p in preds)
    known = spec.target in TARGET_KNOWLEDGE
    evidence = 1.0 if interp.type_I_groups and n_active > 0 else 0.6
    coverage = 1.0 if known else 0.5
    confidence = round(0.5 * top + 0.3 * evidence + 0.2 * coverage, 3)
    abstain = confidence < spec.confidence_threshold
    reason = ""
    if abstain:
        reason = (f"置信度 {confidence:.2f} < 阈值 {spec.confidence_threshold:.2f}；"
                  f"可能原因：靶点超出已验证范围或候选集证据不足，"
                  f"建议补充该靶点已知配体重训/微调后再筛。")
    return confidence, abstain, reason
