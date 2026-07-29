# -*- coding: utf-8 -*-
"""UrbanVision 结构化数据定义。

将街景感知管线的任务与输出全部显式建模为结构化槽位：
- 输入侧：StreetImageSpec（图像标识 + 退化类型 + 退化程度）
- 中间态：RepairResult（修复后图像信息 + 修复质量指标）
           SegmentationResult（语义分割标签 + 像素统计）
- 输出侧：PerceptionScores（四维感知得分）
           StreetAnalysisReport（端到端报告）

设计动机（与申请人图像修复系列论文及项目提议一致）：
"理解问题" → "填充结构化槽位"，降低意图漂移；
每条结论携带证据来源，保证报告可溯源、可审阅。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import List, Optional, Dict, Any


# ── 退化类型枚举 ──

DEGRADATION_TYPES = [
    "noise",          # 噪声污染
    "blur",           # 运动模糊/失焦
    "rain",           # 雨滴遮挡
    "scratch",        # 划痕/破损
    "missing_region", # 大面积缺失
    "low_light",      # 低光照
]

# ── 城市场景语义分割标签（Cityscapes 19 类简化版） ──

URBAN_SEMANTIC_LABELS = {
    0:  "road",            # 路面
    1:  "sidewalk",        # 人行道
    2:  "building",        # 建筑立面
    3:  "wall",            # 围墙
    4:  "fence",           # 栅栏
    5:  "pole",            # 电杆/灯杆
    6:  "traffic_light",   # 交通灯
    7:  "traffic_sign",    # 交通标志
    8:  "vegetation",      # 植被/绿化
    9:  "terrain",         # 地形/裸土
    10: "sky",             # 天空
    11: "person",          # 行人
    12: "rider",           # 骑行者
    13: "car",             # 小汽车
    14: "truck",           # 卡车
    15: "bus",             # 公交车
    16: "train",           # 列车
    17: "motorcycle",      # 摩托车
    18: "bicycle",         # 自行车
}

# ── 感知维度定义 ──

PERCEPTION_DIMENSIONS = ["safe", "lively", "beautiful", "green"]


# ── 结构化槽位 ──

@dataclass
class StreetImageSpec:
    """输入街景图像规格。"""
    image_id: str                          # 图像唯一标识
    location: str = ""                     # 地点描述（如 "Beijing-CBD"）
    degradation_type: str = "noise"        # 退化类型
    degradation_severity: float = 0.3      # 退化程度 [0, 1]
    metadata: Dict[str, Any] = field(default_factory=dict)  # 附加元数据


@dataclass
class RepairResult:
    """图像修复结果。"""
    image_id: str
    method: str                            # 修复方法名
    psnr_db: float                         # 峰值信噪比（模拟）
    ssim: float                            # 结构相似度（模拟）
    repaired: bool                         # 是否完成修复
    repair_notes: str = ""                 # 修复备注


@dataclass
class SegmentationResult:
    """语义分割结果。"""
    image_id: str
    method: str                            # 分割方法名
    label_counts: Dict[str, int] = field(default_factory=dict)   # 各标签像素数
    label_ratios: Dict[str, float] = field(default_factory=dict) # 各标签像素占比
    dominant_labels: List[str] = field(default_factory=list)     # 占比前5标签
    total_pixels: int = 0


@dataclass
class PerceptionScores:
    """四维城市感知得分。"""
    image_id: str
    safe: float       # 安全感 [0, 1]
    lively: float     # 活力感 [0, 1]
    beautiful: float  # 美观度 [0, 1]
    green: float      # 绿化度 [0, 1]
    overall: float    # 综合得分 [0, 1]
    dimension_evidence: Dict[str, str] = field(default_factory=dict)  # 各维度证据溯源


@dataclass
class StreetAnalysisReport:
    """端到端街景感知报告。"""
    image_id: str
    location: str
    degradation_type: str
    degradation_severity: float
    repair: RepairResult
    segmentation: SegmentationResult
    perception: PerceptionScores
    confidence: float                     # 整体置信度
    abstain: bool                         # True = 置信度不足，显式拒识
    abstain_reason: str = ""
    provenance: Dict[str, str] = field(default_factory=dict)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=indent)

    def to_markdown(self) -> str:
        lines = [
            f"# UrbanVision 街景感知报告 — {self.image_id}",
            "",
            f"**地点**：{self.location or '（未指定）'}",
            f"**退化类型**：{self.degradation_type}（严重度 {self.degradation_severity:.1f}）",
            f"**整体置信度**：{self.confidence:.2f}"
            + (f"（低于阈值，已拒识：{self.abstain_reason}）" if self.abstain else ""),
            "",
            "## 图像修复",
            f"- 方法：{self.repair.method}",
            f"- PSNR：{self.repair.psnr_db:.1f} dB",
            f"- SSIM：{self.repair.ssim:.3f}",
            f"- 状态：{'已修复' if self.repair.repaired else '修复失败'}",
            f"- 备注：{self.repair.repair_notes or '—'}",
            "",
            "## 语义分割",
            f"- 方法：{self.segmentation.method}",
            f"- 总像素：{self.segmentation.total_pixels:,}",
            f"- 主要标签：{', '.join(self.segmentation.dominant_labels)}",
            "",
            "| 标签 | 像素数 | 占比 |",
            "|---|---|---|",
        ]
        for label, ratio in sorted(self.segmentation.label_ratios.items(),
                                    key=lambda x: -x[1]):
            count = self.segmentation.label_counts.get(label, 0)
            lines.append(f"| {label} | {count:,} | {ratio:.1%} |")

        lines += [
            "",
            "## 城市感知评分",
            "",
            "| 维度 | 得分 | 证据 |",
            "|---|---|---|",
        ]
        for dim in PERCEPTION_DIMENSIONS:
            score = getattr(self.perception, dim)
            evidence = self.perception.dimension_evidence.get(dim, "—")
            lines.append(f"| {dim} | {score:.2f} | {evidence} |")
        lines.append(f"| **overall** | **{self.perception.overall:.2f}** | 加权综合 |")

        lines += [
            "",
            "## 证据来源",
        ]
        lines += [f"- {k}：{v}" for k, v in self.provenance.items()]
        return "\n".join(lines)
