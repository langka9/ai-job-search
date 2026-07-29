# -*- coding: utf-8 -*-
"""UrbanVision 端到端运行入口。

用法：
    python run_demo.py --image street_001 --location Beijing-CBD \
        --degradation noise --severity 0.3 --out ../data/sample_output.json

默认 mock 推理（无 GPU / 无第三方依赖）；
指定 --weights 且安装 PyTorch 时使用真实模型权重。

批量模式：
    python run_demo.py --batch --out ../data/sample_output.json

    对 6 个内置示例场景运行全管线，输出批量 JSON 报告。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from schemas import StreetAnalysisReport                   # noqa: E402
import street_analyzer                                     # noqa: E402
import report                                              # noqa: E402


# ── 内置示例场景 ──

DEMO_SCENES = [
    {
        "image_id": "street_beijing_cbd_001",
        "location": "Beijing-CBD",
        "degradation_type": "noise",
        "degradation_severity": 0.3,
    },
    {
        "image_id": "street_beijing_gulou_002",
        "location": "Beijing-Gulou",
        "degradation_type": "blur",
        "degradation_severity": 0.4,
    },
    {
        "image_id": "street_shenzhen_tech_003",
        "location": "Shenzhen-TechPark",
        "degradation_type": "rain",
        "degradation_severity": 0.2,
    },
    {
        "image_id": "street_shanghai_lujiazui_004",
        "location": "Shanghai-Lujiazui",
        "degradation_type": "low_light",
        "degradation_severity": 0.5,
    },
    {
        "image_id": "street_hangzhou_westlake_005",
        "location": "Hangzhou-WestLake",
        "degradation_type": "scratch",
        "degradation_severity": 0.15,
    },
    {
        "image_id": "street_guangzhou_industrial_006",
        "location": "Guangzhou-Industrial",
        "degradation_type": "missing_region",
        "degradation_severity": 0.6,
    },
]


def run_single(image_id: str, location: str, degradation_type: str,
               degradation_severity: float, weights: str = None,
               threshold: float = 0.5) -> StreetAnalysisReport:
    """运行单张街景图像的端到端管线。"""
    # 1. 输入解析
    spec = street_analyzer.parse_input(
        image_id, location, degradation_type, degradation_severity)

    # 2. 图像修复
    repair_result = street_analyzer.repair_image(spec, weights=weights)

    # 3. 语义分割
    seg_result = street_analyzer.segment_scene(spec, weights=weights)

    # 4. 感知评分
    perception = street_analyzer.score_perception(spec, seg_result)

    # 5. 置信度门控
    confidence, abstain, reason = street_analyzer.confidence_gate(
        spec, repair_result, seg_result, perception, threshold=threshold)

    # 6. 组装报告
    return report.generate_report(
        spec, repair_result, seg_result, perception,
        confidence, abstain, reason, weights=weights)


def main() -> None:
    ap = argparse.ArgumentParser(
        description="UrbanVision 街景图像感知与城市环境质量评估")
    ap.add_argument("--image", default=None,
                    help="街景图像标识（如 street_001）")
    ap.add_argument("--location", default="",
                    help="地点标识（如 Beijing-CBD）")
    ap.add_argument("--degradation", default="noise",
                    help="退化类型（noise/blur/rain/scratch/missing_region/low_light）")
    ap.add_argument("--severity", type=float, default=0.3,
                    help="退化严重度 [0, 1]")
    ap.add_argument("--weights", default=None,
                    help="模型权重路径（可选，需 torch）")
    ap.add_argument("--threshold", type=float, default=0.5,
                    help="置信度阈值")
    ap.add_argument("--batch", action="store_true",
                    help="批量模式：对内置 6 个示例场景运行全管线")
    ap.add_argument("--out", default=None,
                    help="JSON 输出路径（默认仅打印）")
    args = ap.parse_args()

    start_time = time.time()

    if args.batch:
        # 批量模式
        results = []
        for scene in DEMO_SCENES:
            r = run_single(
                scene["image_id"], scene["location"],
                scene["degradation_type"], scene["degradation_severity"],
                weights=args.weights, threshold=args.threshold)
            results.append(r)
            print(r.to_markdown())
            print("\n" + "=" * 60 + "\n")
    else:
        # 单张模式
        image_id = args.image or "street_demo_001"
        r = run_single(
            image_id, args.location, args.degradation, args.severity,
            weights=args.weights, threshold=args.threshold)
        results = [r]
        print(r.to_markdown())

    elapsed = time.time() - start_time

    # 输出 JSON
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        if len(results) == 1:
            output_data = json.loads(results[0].to_json())
        else:
            output_data = {
                "pipeline": "UrbanVision",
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
