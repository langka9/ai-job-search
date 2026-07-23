# -*- coding: utf-8 -*-
"""MolScout LangGraph 工作流定义。

状态图（与申请人 ICMLC 2026 多智能体仿真框架同源的图计算范式）：

    parse_task → retrieve → predict → interpret → confidence_gate
                                                       │        │
                                              (低置信, 回流)  (通过/拒识)
                                                       ↓        ↓
                                                   retrieve   report

- confidence_gate 为条件边：低置信且未重试过 → 回流 retrieve 补充证据；
  已重试或置信达标 → report（拒识时也出报告，显式标注原因）。
- 未安装 langgraph 时，run_demo.py 使用同逻辑的串行回退实现，
  保证 demo 在任何环境可复现。
"""
from __future__ import annotations

from typing import TypedDict, List, Optional

from schemas import TaskSpec, Prediction, InterpretabilityReport
import tools


class ScreeningState(TypedDict, total=False):
    spec: TaskSpec
    literature_summary: str
    literature_source: str
    predictions: List[Prediction]
    interpretability: InterpretabilityReport
    confidence: float
    abstain: bool
    abstain_reason: str
    retries: int
    weights: Optional[str]


# ── 节点函数（图模式与串行模式共用同一套实现） ──

def parse_task_node(state: ScreeningState) -> ScreeningState:
    return state  # TaskSpec 已在入口处结构化（tools.parse_task）


def retrieve_node(state: ScreeningState) -> ScreeningState:
    summary, source = tools.search_literature(state["spec"].target)
    return {**state, "literature_summary": summary, "literature_source": source}


def predict_node(state: ScreeningState) -> ScreeningState:
    preds = tools.predict_binding(state["spec"], weights=state.get("weights"))
    return {**state, "predictions": preds}


def interpret_node(state: ScreeningState) -> ScreeningState:
    interp = tools.score_functional_groups(state["spec"].target, state["predictions"])
    return {**state, "interpretability": interp}


def confidence_gate_node(state: ScreeningState) -> ScreeningState:
    conf, abstain, reason = tools.confidence_gate(
        state["spec"], state["predictions"], state["interpretability"])
    retries = state.get("retries", 0) + (1 if abstain else 0)
    return {**state, "confidence": conf, "abstain": abstain,
            "abstain_reason": reason, "retries": retries}


def route_after_gate(state: ScreeningState) -> str:
    # 低置信且只回流过一次以内 → 回 retrieve 补充证据；否则进 report（含拒识）
    if state["abstain"] and state.get("retries", 0) <= 1:
        return "retrieve"
    return "report"


def build_graph():
    """构建 LangGraph StateGraph（需 pip install langgraph）。"""
    from langgraph.graph import StateGraph, END

    g = StateGraph(ScreeningState)
    g.add_node("parse_task", parse_task_node)
    g.add_node("retrieve", retrieve_node)
    g.add_node("predict", predict_node)
    g.add_node("interpret", interpret_node)
    g.add_node("confidence_gate", confidence_gate_node)
    g.add_node("report", lambda s: s)  # 报告组装在 run_demo 中完成

    g.set_entry_point("parse_task")
    g.add_edge("parse_task", "retrieve")
    g.add_edge("retrieve", "predict")
    g.add_edge("predict", "interpret")
    g.add_edge("interpret", "confidence_gate")
    g.add_conditional_edges("confidence_gate", route_after_gate,
                            {"retrieve": "retrieve", "report": "report"})
    g.add_edge("report", END)
    return g.compile()


def run_sequential(state: ScreeningState) -> ScreeningState:
    """无 langgraph 依赖的串行回退：与状态图同逻辑。

    低置信 → 回流 retrieve 一次补充证据；再次低置信 → 出拒识报告（终止）。
    """
    state = parse_task_node(state)
    state.setdefault("retries", 0)
    while True:
        state = retrieve_node(state)
        state = predict_node(state)
        state = interpret_node(state)
        state = confidence_gate_node(state)   # 低置信时 retries +1
        if not state["abstain"]:
            break
        if state.get("retries", 0) > 1:       # 已回流一次仍低置信 → 终止
            break
    return state
