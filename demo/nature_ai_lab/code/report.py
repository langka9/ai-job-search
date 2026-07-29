# -*- coding: utf-8 -*-
"""UrbanVision 结构化报告生成。

组装端到端报告，包含：
- 图像修复质量指标
- 语义分割像素统计
- 四维城市感知得分
- 置信度评估与拒识判断
- 证据溯源

报告格式：JSON + Markdown
"""
from __future__ import annotations

from typing import Dict, Optional

from schemas import (
    StreetImageSpec, RepairResult, SegmentationResult,
    PerceptionScores, StreetAnalysisReport, PERCEPTION_DIMENSIONS,
)
import street_analyzer


def generate_report(
    spec: StreetImageSpec,
    repair: RepairResult,
    segmentation: SegmentationResult,
    perception: PerceptionScores,
    confidence: float,
    abstain: bool,
    abstain_reason: str,
    weights: Optional[str] = None,
) -> StreetAnalysisReport:
    """组装端到端街景感知报告。"""
    # 判断是否使用 mock
    is_mock = weights is None

    # 证据溯源
    provenance: Dict[str, str] = {
        "图像修复": repair.method + ("（mock 推理）" if is_mock else "（真实权重）"),
        "语义分割": segmentation.method + ("（mock 推理）" if is_mock else "（真实权重）"),
        "感知评分": "视觉元素→感知维度映射（Place Pulse / Urban Perception 文献）",
        "置信度评估": "三因子：修复质量 × 分割覆盖度 × 感知一致性",
    }

    # 地点知识溯源
    loc_info = street_analyzer.LOCATION_KNOWLEDGE.get(spec.location)
    if loc_info:
        provenance["地点知识"] = f"内置知识库：{loc_info['description']}"
    else:
        provenance["地点知识"] = "内置知识库（未命中，使用默认场景模板）"

    return StreetAnalysisReport(
        image_id=spec.image_id,
        location=spec.location,
        degradation_type=spec.degradation_type,
        degradation_severity=spec.degradation_severity,
        repair=repair,
        segmentation=segmentation,
        perception=perception,
        confidence=confidence,
        abstain=abstain,
        abstain_reason=abstain_reason,
        provenance=provenance,
    )
