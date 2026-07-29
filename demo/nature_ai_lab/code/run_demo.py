# -*- coding: utf-8 -*-
"""UrbanRestore 端到端运行入口。

用法：
    cd demo/nature_ai_lab/code
    python run_demo.py --scene paris_street_001326
    python run_demo.py --batch --out ../data/sample_output.json

默认零依赖运行（使用随包附带的论文结果图与预计算指标）；
指定 --weights 且安装 PyTorch 时，可切换至真实权重推理接口。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pipeline import SCENES, run_pipeline  # noqa: E402
import report  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(
        description="UrbanRestore — 城市街景图像修复/生成对比 Demo")
    ap.add_argument("--scene", default="paris_street_001326",
                    help="场景标识（默认 paris_street_001326）")
    ap.add_argument("--weights", default=None,
                    help="模型权重路径（可选，需 torch）")
    ap.add_argument("--batch", action="store_true",
                    help="批量模式：对所有内置场景运行对比")
    ap.add_argument("--out", default=None,
                    help="JSON 输出路径（默认仅打印）")
    args = ap.parse_args()

    start_time = time.time()

    if args.batch:
        results = []
        for scene_id in SCENES:
            r = run_pipeline(scene_id, weights=args.weights)
            r = report.generate_report(r)
            results.append(r)
            print(r.to_markdown())
            print("\n" + "=" * 60 + "\n")
    else:
        r = run_pipeline(args.scene, weights=args.weights)
        r = report.generate_report(r)
        results = [r]
        print(r.to_markdown())

    elapsed = time.time() - start_time

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        output_data = {
            "pipeline": "UrbanRestore",
            "version": "1.0.0",
            "scenes": [json.loads(r.to_json()) for r in results],
            "elapsed_seconds": round(elapsed, 2),
        }
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        print(f"\n[已写出 JSON] {args.out}", file=sys.stderr)

    print(f"\n[耗时] {elapsed:.2f}s", file=sys.stderr)


if __name__ == "__main__":
    main()
