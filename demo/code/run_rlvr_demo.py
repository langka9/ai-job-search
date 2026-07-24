# -*- coding: utf-8 -*-
"""MolScout-RLVR 端到端运行入口（分子优化轨道）。

用法：
    python run_rlvr_demo.py --task ../data/optimization_task.json \
        --out ../data/rlvr_sample_output.json --code-out ../data/generated_reward_egfr.py

管线（与项目提议的关键路径一一对应）：
    load_task → generate_reward_spec（LLM 生成验证程序）
              → GRPOTrainer（组采样 + 程序验证奖励 + 相对优势更新）
              → analyze_trace（事实性轨迹分析）→ OptimizationReport

默认零第三方依赖（rdkit/torch 缺失时自动降级为纯 Python 判定与 mock 推理）；
指定 --weights 且安装 PyTorch 时活性判定使用真实 DTFF 权重。
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rlvr_schemas import OptimizationTask, OptimizationReport   # noqa: E402
from reward_codegen import generate_reward_spec                 # noqa: E402
from grpo_trainer import (GRPOTrainer, select_top_candidates,   # noqa: E402
                          analyze_trace, EDIT_LIBRARY)


def main() -> None:
    ap = argparse.ArgumentParser(description="MolScout-RLVR 可验证奖励分子优化智能体")
    ap.add_argument("--task", required=True, help="优化任务 JSON（参考分子 + 目标 + GRPO 配置）")
    ap.add_argument("--weights", default=None, help="DTFF 权重路径（可选，需 torch）")
    ap.add_argument("--out", default=None, help="JSON 报告输出路径（默认仅打印）")
    ap.add_argument("--code-out", default=None,
                    help="生成的验证程序落盘路径（可审计奖励代码）")
    args = ap.parse_args()

    with open(args.task, encoding="utf-8") as f:
        task = OptimizationTask(**json.load(f))

    # 1) LLM 生成可验证奖励（demo 为确定性模板，生产接 LLM API）
    spec = generate_reward_spec(task)
    if args.code_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.code_out)), exist_ok=True)
        with open(args.code_out, "w", encoding="utf-8") as f:
            f.write(spec.generated_code)
        print(f"[验证程序已落盘] {args.code_out}", file=sys.stderr)

    # 2) GRPO 优化（程序验证奖励 + 组内相对优势）
    trainer = GRPOTrainer(task, spec, weights=args.weights)
    stats, records = trainer.train()
    top = select_top_candidates(records, trainer.suite, task.target)

    # 3) 组装报告（候选 + 证据 + 轨迹分析）
    report = OptimizationReport(
        target=task.target,
        goal=task.goal,
        reference_name=task.reference["name"],
        reference_smiles=task.reference["smiles"],
        reward_spec=spec,
        iterations=stats,
        top_candidates=top,
        policy_final=trainer.final_policy(),
        analysis=analyze_trace(stats, trainer.final_policy()),
        provenance={
            "奖励生成": spec.generated_by,
            "活性判定": "DL-FSG (ICBBB 2026) / DTFF-MambaDTI (ESWA 在审)"
            + ("（真实权重）" if args.weights else "（mock 推理）"),
            "优化算法": "GRPO（组内相对优势，无 critic；离散编辑空间小规模演示，"
                      "算法结构与 TRL/verl 生产路径同构）",
            "动作空间": f"{len(EDIT_LIBRARY)} 条片段编辑（生产环境替换为生成模型连续采样）",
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
