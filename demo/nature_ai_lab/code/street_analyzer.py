# -*- coding: utf-8 -*-
"""UrbanVision 街景分析管线。

端到端管线：
    parse_input → repair_image → segment_scene → score_perception → confidence_gate

每个步骤对应管线中的一个节点能力：
- parse_input         输入解析（图像标识 + 退化规格 → StreetImageSpec）
- repair_image        图像修复增强（TRDM/SegPainter/ShiftFlow 内核）
- segment_scene       语义分割（Cityscapes 19 类像素统计）
- score_perception    城市感知评分（视觉元素 → 四维得分）
- confidence_gate     置信度门控（低置信拒识/回流）

设计原则：每条输出都标注证据来源（provenance），报告可审阅。
"""
from __future__ import annotations

from typing import Dict, List, Tuple

from schemas import (
    StreetImageSpec, RepairResult, SegmentationResult,
    PerceptionScores, PERCEPTION_DIMENSIONS,
)
from models import (
    load_repair_model, load_segmentation_model, load_perception_scorer,
    MockImageRepair, MockSegmentation,
)


# ── 城市场景知识库（demo 内置；生产环境接城市数据库 / GIS API） ──

LOCATION_KNOWLEDGE: Dict[str, Dict[str, object]] = {
    "Beijing-CBD": {
        "scene_type": "CBD",
        "description": "北京国贸 CBD，高层写字楼密集，车流量大，绿化带有限",
    },
    "Beijing-Gulou": {
        "scene_type": "residential",
        "description": "北京鼓楼胡同片区，低层传统民居，步行友好，绿化分散",
    },
    "Shenzhen-TechPark": {
        "scene_type": "CBD",
        "description": "深圳科技园，现代建筑与绿化带交替，科技企业形象",
    },
    "Shanghai-Lujiazui": {
        "scene_type": "CBD",
        "description": "上海陆家嘴金融区，超高层地标建筑，硬质铺装为主",
    },
    "Hangzhou-WestLake": {
        "scene_type": "park",
        "description": "杭州西湖景区，植被覆盖率高，步行与骑行为主",
    },
    "Guangzhou-Industrial": {
        "scene_type": "industrial",
        "description": "广州黄埔工业区，厂房与仓库为主，硬质界面占优",
    },
}


def parse_input(image_id: str, location: str = "",
                degradation_type: str = "noise",
                degradation_severity: float = 0.3) -> StreetImageSpec:
    """输入解析：图像标识 + 退化规格 → 结构化 StreetImageSpec。"""
    # 查询地点知识
    loc_info = LOCATION_KNOWLEDGE.get(location, {})
    metadata = {}
    if loc_info:
        metadata["scene_type"] = loc_info["scene_type"]
        metadata["location_description"] = loc_info["description"]

    return StreetImageSpec(
        image_id=image_id,
        location=location,
        degradation_type=degradation_type,
        degradation_severity=degradation_severity,
        metadata=metadata,
    )


def repair_image(spec: StreetImageSpec, weights: str = None) -> RepairResult:
    """图像修复：TRDM / SegPainter / ShiftFlow 内核，输出修复质量指标。"""
    repair_model = load_repair_model(weights)
    return repair_model.repair(
        spec.image_id, spec.degradation_type, spec.degradation_severity)


def segment_scene(spec: StreetImageSpec,
                  weights: str = None) -> SegmentationResult:
    """语义分割：Cityscapes 19 类，输出像素统计。"""
    seg_model = load_segmentation_model(weights)
    # 用 location 匹配场景模板
    location_for_seg = spec.location if spec.location else ""
    # 如果 location 不在知识库中，用 metadata 中的 scene_type
    if not location_for_seg and spec.metadata.get("scene_type"):
        location_for_seg = spec.metadata["scene_type"]
    return seg_model.segment(spec.image_id, location=location_for_seg)


def score_perception(spec: StreetImageSpec,
                     seg_result: SegmentationResult) -> PerceptionScores:
    """城市感知评分：视觉元素 → 四维得分。"""
    scorer = load_perception_scorer()
    return scorer.score(spec.image_id, seg_result)


def confidence_gate(spec: StreetImageSpec,
                    repair_result: RepairResult,
                    seg_result: SegmentationResult,
                    perception: PerceptionScores,
                    threshold: float = 0.5) -> Tuple[float, bool, str]:
    """置信度门控：修复质量 × 分割覆盖度 × 感知一致性。

    三因子置信度：
    - 修复质量：PSNR > 25 dB 且 SSIM > 0.85 视为可靠
    - 分割覆盖度：主要标签覆盖 > 80% 视为充分
    - 感知一致性：各维度得分方差不过大（无极端矛盾）
    """
    # 修复质量因子
    repair_quality = min(1.0, repair_result.psnr_db / 35.0) * repair_result.ssim

    # 分割覆盖度：前5标签占比之和
    dominant_coverage = sum(
        seg_result.label_ratios.get(l, 0.0)
        for l in seg_result.dominant_labels
    )
    seg_coverage = min(1.0, dominant_coverage / 0.85)

    # 感知一致性：各维度得分标准差 < 0.3 视为一致
    scores = [getattr(perception, dim) for dim in PERCEPTION_DIMENSIONS]
    mean_score = sum(scores) / len(scores)
    variance = sum((s - mean_score) ** 2 for s in scores) / len(scores)
    std_score = variance ** 0.5
    perception_consistency = max(0.0, 1.0 - std_score / 0.3)

    # 综合置信度
    confidence = round(
        0.4 * repair_quality + 0.3 * seg_coverage + 0.3 * perception_consistency, 3)

    abstain = confidence < threshold
    reason = ""
    if abstain:
        low_factors = []
        if repair_quality < 0.5:
            low_factors.append(f"修复质量不足(PSNR={repair_result.psnr_db:.1f})")
        if seg_coverage < 0.5:
            low_factors.append("分割覆盖度不足")
        if perception_consistency < 0.5:
            low_factors.append("感知维度矛盾")
        reason = (f"置信度 {confidence:.2f} < 阈值 {threshold:.2f}；"
                  f"可能原因：{'、'.join(low_factors) or '综合因素'}，"
                  f"建议检查输入图像质量或更换修复模型。")

    return confidence, abstain, reason
