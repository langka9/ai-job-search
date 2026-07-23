# -*- coding: utf-8 -*-
"""MolScout 端到端运行入口。

用法：
    python run_demo.py --target egfr --molecules ../data/sample_molecules.csv \
        --goal "筛选 EGFR 潜在抑制剂" --out ../data/sample_output.json

默认 mock 推理（无 GPU / 无第三方依赖）；安装 langgraph 后自动切换图执行；
指定 --weights 且安装 PyTorch 时使用真实 DTFF 权重。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from schemas import ScreeningReport          # noqa: E402
from tools import parse_task                 # noqa: E402
import agent_graph                           # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description="MolScout 药物虚拟筛选智能体")
    ap.add_argument("--target", required=True, help="靶点名（如 egfr / hivpr）")
    ap.add_argument("--molecules", required=True, help="候选分子 CSV（name,smiles）")
    ap.add_argument("--goal", default="", help="自然语言研究目标（可选）")
    ap.add_argument("--weights", default=None, help="DTFF 权重路径（可选，需 torch）")
    ap.add_argument("--threshold", type=float, default=0.6, help="置信度阈值")
    ap.add_argument("--out", default=None, help="JSON 输出路径（默认仅打印）")
    args = ap.parse_args()

    spec = parse_task(args.goal, args.target, args.molecules, args.threshold)
    state = {"spec": spec, "retries": 0, "weights": args.weights}

    try:
        graph = agent_graph.build_graph()
        final = graph.invoke(state)
        engine = "LangGraph StateGraph"
    except ImportError:
        final = agent_graph.run_sequential(state)
        engine = "串行回退（未安装 langgraph）"

    report = ScreeningReport(
        target=spec.target,
        goal=spec.goal,
        literature_summary=final["literature_summary"],
        predictions=final["predictions"],
        interpretability=final["interpretability"],
        confidence=final["confidence"],
        abstain=final["abstain"],
        abstain_reason=final["abstain_reason"],
        provenance={
            "预测内核": "DL-FSG (ICBBB 2026) / DTFF-MambaDTI (ESWA 在审)"
            + ("（真实权重）" if args.weights else "（mock 推理）"),
            "可解释性": "双层级评分函数（分子级移除-观测 + 靶点级 I/II 型归纳）",
            "文献背景": final["literature_source"],
            "执行引擎": engine,
        },
    )

    print(report.to_markdown())
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report.to_json())
        print(f"\n[已写出 JSON] {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
