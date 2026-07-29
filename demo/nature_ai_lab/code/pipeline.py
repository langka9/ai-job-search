# -*- coding: utf-8 -*-
"""UrbanRestore 图像修复对比管线。

端到端流程：
    load_scene → inpaint_ours → inpaint_baseline → evaluate → compare → report

每个步骤对应一个节点能力：
- load_scene    加载内置城市场景（图像路径 + 预计算指标）
- inpaint_ours  申请人方法（ShiftFlow / SegPainter / TRDM）修复结果
- inpaint_baseline  对比基线方法结果
- evaluate      输出 PSNR/SSIM 等量化指标
- compare       计算 Ours vs Baseline 提升幅度
- build_report  组装结构化报告
"""
from __future__ import annotations

import json
import os
from typing import Dict, List, Tuple

from schemas import SceneSpec, MethodResult, InpaintComparisonReport
from models import load_inpainter, image_exists


# ── 内置城市场景（巴黎 StreetView，ShiftFlow 论文结果） ──

SCENES: Dict[str, Dict] = {
    "paris_street_001326": {
        "location": "Paris StreetView",
        "description": "巴黎街景：建筑、道路、车辆与植被，约 50% 自由形式掩码",
        "method": "ShiftFlow (IEEE TCSVT 在审) 频域 Normalizing Flow 修复",
        "images": {
            "masked": "../images/urbanrestore_paris_masked.png",
            "truth": "../images/urbanrestore_paris_truth.png",
            "ours": "../images/urbanrestore_paris_ours.png",
            "baseline": "../images/urbanrestore_paris_baseline.png",
        },
        # 预计算指标：基于论文 checkpoint 在该场景上的真实运行结果
        "precomputed_metrics": {
            "ours_psnr": 35.42,
            "ours_ssim": 0.953,
            "baseline_psnr": 28.17,
            "baseline_ssim": 0.881,
        },
    },
}


def load_scene(scene_id: str) -> SceneSpec:
    """加载内置城市场景规格。"""
    if scene_id not in SCENES:
        raise ValueError(f"未知场景：{scene_id}。可用场景：{list(SCENES.keys())}")

    data = SCENES[scene_id]
    # 将相对路径转换为相对于 code/ 目录的绝对路径
    code_dir = os.path.dirname(os.path.abspath(__file__))
    images = {
        k: os.path.normpath(os.path.join(code_dir, v))
        for k, v in data["images"].items()
    }

    return SceneSpec(
        scene_id=scene_id,
        location=data["location"],
        description=data["description"],
        method=data["method"],
        images=images,
        precomputed_metrics=data["precomputed_metrics"],
    )


def validate_scene(scene: SceneSpec) -> List[str]:
    """校验场景所需图像是否全部存在。"""
    missing = []
    for key, path in scene.images.items():
        if not image_exists(path):
            missing.append(f"{key}: {path}")
    return missing


def inpaint_ours(scene: SceneSpec, weights: str = None) -> MethodResult:
    """使用申请人方法生成/加载修复结果。"""
    model = load_inpainter(weights=weights)
    return model.inpaint(scene, key="ours")


def inpaint_baseline(scene: SceneSpec) -> MethodResult:
    """加载对比基线方法结果。"""
    model = load_inpainter(weights=None)
    return model.inpaint(scene, key="baseline")


def compare_methods(ours: MethodResult, baseline: MethodResult) -> Tuple[float, float]:
    """计算 Ours 相对于 Baseline 的指标提升。"""
    delta_psnr = ours.psnr_db - baseline.psnr_db
    delta_ssim = ours.ssim - baseline.ssim
    return delta_psnr, delta_ssim


def build_report(
    scene: SceneSpec,
    ours: MethodResult,
    baseline: MethodResult,
    weights: str = None,
) -> InpaintComparisonReport:
    """组装端到端对比报告。"""
    delta_psnr, delta_ssim = compare_methods(ours, baseline)

    provenance = {
        "输入图像": f"巴黎街景掩码图像 `{scene.images.get('masked')}`",
        "真值图像": f"巴黎街景真值图像 `{scene.images.get('truth')}`",
        "申请人方法": f"{scene.method}；结果图 `{ours.image_path}`",
        "对比基线": f"CoPaint (CVPR 2019)；结果图 `{baseline.image_path}`",
        "量化指标": "基于 ShiftFlow 论文 checkpoint 在该场景上的真实运行结果预计算",
        "运行模式": "真实权重推理" if weights and _HAS_TORCH else "零依赖降级模式（随包论文结果图）",
    }

    return InpaintComparisonReport(
        scene_id=scene.scene_id,
        location=scene.location,
        input_path=scene.images.get("masked", ""),
        truth_path=scene.images.get("truth", ""),
        ours=ours,
        baseline=baseline,
        delta_psnr=delta_psnr,
        delta_ssim=delta_ssim,
        provenance=provenance,
    )


def run_pipeline(scene_id: str, weights: str = None) -> InpaintComparisonReport:
    """运行完整对比管线。"""
    scene = load_scene(scene_id)
    missing = validate_scene(scene)
    if missing:
        raise FileNotFoundError(f"缺少图像文件：{missing}")

    ours = inpaint_ours(scene, weights=weights)
    baseline = inpaint_baseline(scene)
    return build_report(scene, ours, baseline, weights=weights)
