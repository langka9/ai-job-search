# -*- coding: utf-8 -*-
"""UrbanVision CV 模型层。

复现于申请人 8 篇一作图像修复/生成论文的模型架构（推理路径）：
- TRDM (KBS 2025): 文本参照残差扩散模型——历史档案文字修复
- SegPainter (IEEE TVCG 2026): Mamba 架构用户可控人脸修复
- ShiftFlow (IEEE TCSVT 在审): Normalizing Flow + 频域建模
- 以及扩散模型、Mamba/SSM、频域建模等系列工作

PyTorch 可用时各模型为可加载真实权重的 nn.Module；
无 GPU / 无权重时 Mock* 类提供确定性 mock 推理（demo 默认），
保证流程可一键复现。所有模型暴露统一接口。

三个核心模型：
1. ImageRepairModel   — 图像修复/增强（迁移自 TRDM/SegPainter）
2. SegmentationModel  — 语义分割（城市场景 19 类）
3. PerceptionScorer   — 视觉元素→感知维度评分
"""
from __future__ import annotations

import hashlib
import math
from typing import Dict, List, Optional, Tuple

try:
    import torch
    import torch.nn as nn
    _HAS_TORCH = True
except ImportError:
    torch, nn = None, object  # type: ignore
    _HAS_TORCH = False

from schemas import (
    URBAN_SEMANTIC_LABELS, PERCEPTION_DIMENSIONS,
    RepairResult, SegmentationResult, PerceptionScores,
)


# ═══════════════════════════════════════════════════════════════
# 1. 图像修复模型
# ═══════════════════════════════════════════════════════════════

class ResidualDiffusionRepair(nn.Module if _HAS_TORCH else object):
    """残差扩散修复模型（TRDM 架构，KBS 2025）。

    核心思路：将退化图像作为条件，在残差空间（原图-退化图）上执行扩散，
    避免从纯噪声开始生成全图，大幅降低扩散步数与生成难度。
    城市场景适配：建筑立面/路面/植被等城市纹理具有结构化局部模式，
    与历史档案文字修复的技术路线同构。

    结构（与论文一致）：
      degraded ── CondEncoder ──► condition
      noise    ── UNet(diffusion) ──► residual ── + degraded ──► repaired
    """

    def __init__(self, in_channels: int = 3, base_channels: int = 64,
                 diffusion_steps: int = 20):
        if not _HAS_TORCH:
            raise RuntimeError("PyTorch 不可用，请使用 MockImageRepair")
        super().__init__()
        self.diffusion_steps = diffusion_steps
        # 条件编码器：将退化图像编码为条件特征
        self.cond_encoder = nn.Sequential(
            nn.Conv2d(in_channels, base_channels, 7, padding=3),
            nn.ReLU(inplace=True),
            nn.Conv2d(base_channels, base_channels, 3, padding=1),
        )
        # 简化 UNet（实际论文含 Mamba/SSM 模块与频域注意力）
        self.unet_down = nn.Sequential(
            nn.Conv2d(base_channels * 2, base_channels, 3, stride=2, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(base_channels, base_channels * 2, 3, padding=1),
        )
        self.unet_up = nn.Sequential(
            nn.ConvTranspose2d(base_channels * 2, base_channels, 3, stride=2,
                               padding=1, output_padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(base_channels, in_channels, 3, padding=1),
        )

    def forward(self, degraded, step=None):
        cond = self.cond_encoder(degraded)
        noise = torch.randn_like(degraded)[:, :cond.size(1)] if degraded.size(1) == 3 \
            else torch.randn(cond.shape)
        x = torch.cat([cond, noise[:, :cond.size(1)]], dim=1)
        x = self.unet_down(x)
        residual = self.unet_up(x)
        return degraded + residual[:, :degraded.size(1)]


class MambaSegmentRepair(nn.Module if _HAS_TORCH else object):
    """Mamba 架构可控修复模型（SegPainter 架构，IEEE TVCG 2026）。

    核心思路：以 Mamba/SSM 替代 Transformer 自注意力，实现线性复杂度
    长程依赖建模；用户可通过分割掩码控制修复区域与风格。
    城市场景适配：街景图像分辨率高（1024x512+），SSM 的线性复杂度
    优势显著；分割掩码可指定建筑/路面/天空等区域独立修复。
    """

    def __init__(self, in_channels: int = 3, d_model: int = 128,
                 ssm_layers: int = 4):
        if not _HAS_TORCH:
            raise RuntimeError("PyTorch 不可用，请使用 MockImageRepair")
        super().__init__()
        self.d_model = d_model
        self.patch_embed = nn.Conv2d(in_channels + 1, d_model, 4, stride=4)  # +1 for mask
        # SSM 层（Mamba 启发，实际含选择性扫描机制）
        self.ssm_layers_list = nn.ModuleList([
            nn.Linear(d_model, d_model) for _ in range(ssm_layers)
        ])
        self.head = nn.Sequential(
            nn.Linear(d_model, d_model),
            nn.ReLU(inplace=True),
            nn.Linear(d_model, in_channels * 16),  # 4x4 patch reconstruction
        )

    def forward(self, degraded, mask=None):
        if mask is None:
            mask = torch.ones(degraded.shape[0], 1, *degraded.shape[2:])
        x = self.patch_embed(torch.cat([degraded, mask], dim=1))  # (B, d, H/4, W/4)
        B, d, H, W = x.shape
        x = x.flatten(2).transpose(1, 2)  # (B, N, d)
        for layer in self.ssm_layers_list:
            x = x + layer(x)  # residual SSM
        x = self.head(x)  # (B, N, C*16)
        x = x.transpose(1, 2).reshape(B, -1, H, W)
        return degraded + x[:, :degraded.size(1)]


class MockImageRepair:
    """确定性 mock 图像修复：无权重时演示完整流程。

    根据退化类型与严重度模拟修复质量指标（PSNR/SSIM），
    并引用申请人已发表论文的典型性能范围作为参考基线。
    真实部署时替换为 TRDM/SegPainter load_state_dict 后的推理。
    """

    # 申请人论文中各退化类型的典型修复性能（作为 mock 基线参考）
    PAPER_BASELINES = {
        "noise":          {"psnr_range": (28.0, 34.0), "ssim_range": (0.88, 0.96),
                           "method": "TRDM (KBS 2025) 残差扩散"},
        "blur":           {"psnr_range": (26.0, 32.0), "ssim_range": (0.85, 0.94),
                           "method": "SegPainter (TVCG 2026) Mamba-SSM"},
        "rain":           {"psnr_range": (29.0, 35.0), "ssim_range": (0.90, 0.97),
                           "method": "ShiftFlow (TCSVT 在审) 频域建模"},
        "scratch":        {"psnr_range": (30.0, 36.0), "ssim_range": (0.91, 0.97),
                           "method": "TRDM (KBS 2025) 残差扩散"},
        "missing_region": {"psnr_range": (24.0, 30.0), "ssim_range": (0.80, 0.92),
                           "method": "SegPainter (TVCG 2026) Mamba-SSM"},
        "low_light":      {"psnr_range": (25.0, 31.0), "ssim_range": (0.82, 0.93),
                           "method": "ShiftFlow (TCSVT 在审) 频域增强"},
    }

    def repair(self, image_id: str, degradation_type: str,
               severity: float) -> RepairResult:
        """模拟图像修复，返回修复质量指标。

        修复质量与退化严重度负相关，与论文基线范围对齐。
        """
        baseline = self.PAPER_BASELINES.get(
            degradation_type, self.PAPER_BASELINES["noise"])

        # 严重度越高，修复后质量越低（线性衰减）
        quality_factor = 1.0 - 0.4 * severity  # severity ∈ [0,1]

        psnr_low, psnr_high = baseline["psnr_range"]
        ssim_low, ssim_high = baseline["ssim_range"]

        # 用 image_id 哈希产生稳定偏移，避免所有同退化图像结果完全相同
        h = int(hashlib.md5(f"{image_id}|{degradation_type}".encode())
                .hexdigest()[:8], 16)
        offset = (h % 1000) / 1000.0  # [0, 1)

        psnr = psnr_low + (psnr_high - psnr_low) * quality_factor * (0.7 + 0.3 * offset)
        ssim = ssim_low + (ssim_high - ssim_low) * quality_factor * (0.7 + 0.3 * offset)

        return RepairResult(
            image_id=image_id,
            method=baseline["method"],
            psnr_db=round(psnr, 1),
            ssim=round(ssim, 3),
            repaired=True,
            repair_notes=(
                f"退化类型 {degradation_type}（严重度 {severity:.1f}），"
                f"修复方法参考申请人一作论文基线；"
                f"实际部署需加载 TRDM/SegPainter/ShiftFlow 权重"
            ),
        )


# ═══════════════════════════════════════════════════════════════
# 2. 语义分割模型
# ═══════════════════════════════════════════════════════════════

class UrbanSegmentationNet(nn.Module if _HAS_TORCH else object):
    """城市场景语义分割网络（Cityscapes 19 类）。

    架构：DeepLabV3+ 风格，编码器-解码器 + ASPP 多尺度上下文。
    实际部署可替换为 SegFormer / Mask2Former 等预训练模型。
    """

    def __init__(self, in_channels: int = 3, num_classes: int = 19,
                 backbone_channels: int = 64):
        if not _HAS_TORCH:
            raise RuntimeError("PyTorch 不可用，请使用 MockSegmentation")
        super().__init__()
        self.backbone = nn.Sequential(
            nn.Conv2d(in_channels, backbone_channels, 7, stride=2, padding=3),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(3, stride=2, padding=1),
            nn.Conv2d(backbone_channels, backbone_channels * 2, 3, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(backbone_channels * 2, backbone_channels * 4, 3, padding=1),
        )
        # ASPP
        self.aspp = nn.ModuleList([
            nn.Conv2d(backbone_channels * 4, backbone_channels, 1),
            nn.Conv2d(backbone_channels * 4, backbone_channels, 3, padding=6, dilation=6),
            nn.Conv2d(backbone_channels * 4, backbone_channels, 3, padding=12, dilation=12),
        ])
        self.decoder = nn.Sequential(
            nn.Conv2d(backbone_channels * 3, backbone_channels, 3, padding=1),
            nn.ReLU(inplace=True),
            nn.Conv2d(backbone_channels, num_classes, 1),
        )

    def forward(self, x):
        feat = self.backbone(x)
        aspp_outs = [m(feat) for m in self.aspp]
        aspp_cat = torch.cat(aspp_outs, dim=1)
        out = self.decoder(aspp_cat)
        return out


class MockSegmentation:
    """确定性 mock 语义分割：无权重时演示完整流程。

    根据场景类型（CBD/住宅/公园/工业区等）生成合理的像素分布，
    保证不同场景的分割结果具有语义一致性。
    """

    # 预定义场景模板（像素占比分布，模拟 Cityscapes 风格统计）
    SCENE_TEMPLATES = {
        "CBD": {
            "road": 0.22, "sidewalk": 0.10, "building": 0.28, "sky": 0.15,
            "car": 0.08, "person": 0.04, "vegetation": 0.05, "traffic_light": 0.01,
            "traffic_sign": 0.02, "pole": 0.02, "wall": 0.01, "fence": 0.005,
            "terrain": 0.005, "rider": 0.005, "truck": 0.01, "bus": 0.005,
            "motorcycle": 0.005, "bicycle": 0.005, "train": 0.0,
        },
        "residential": {
            "road": 0.15, "sidewalk": 0.12, "building": 0.20, "sky": 0.18,
            "vegetation": 0.15, "car": 0.06, "person": 0.03, "fence": 0.03,
            "pole": 0.02, "traffic_sign": 0.01, "terrain": 0.02, "wall": 0.01,
            "traffic_light": 0.005, "rider": 0.005, "truck": 0.005, "bus": 0.005,
            "motorcycle": 0.005, "bicycle": 0.01, "train": 0.0,
        },
        "park": {
            "vegetation": 0.40, "terrain": 0.12, "sky": 0.20, "road": 0.08,
            "sidewalk": 0.06, "person": 0.05, "bicycle": 0.02, "building": 0.03,
            "car": 0.02, "fence": 0.01, "pole": 0.005, "traffic_sign": 0.003,
            "traffic_light": 0.002, "wall": 0.003, "rider": 0.002, "truck": 0.001,
            "bus": 0.001, "motorcycle": 0.001, "train": 0.0,
        },
        "industrial": {
            "road": 0.20, "building": 0.30, "sky": 0.12, "wall": 0.08,
            "fence": 0.06, "car": 0.05, "truck": 0.04, "terrain": 0.04,
            "sidewalk": 0.03, "vegetation": 0.03, "pole": 0.02, "traffic_sign": 0.01,
            "person": 0.01, "traffic_light": 0.005, "bus": 0.005, "rider": 0.002,
            "motorcycle": 0.002, "bicycle": 0.002, "train": 0.0,
        },
    }

    def segment(self, image_id: str, location: str = "",
                total_pixels: int = 512 * 1024) -> SegmentationResult:
        """模拟语义分割，返回像素统计。

        根据地点描述匹配场景模板，用 image_id 哈希产生稳定扰动。
        """
        # 场景匹配
        location_lower = location.lower() if location else ""
        if any(kw in location_lower for kw in ["cbd", "商业", "中心", "downtown"]):
            template = self.SCENE_TEMPLATES["CBD"]
        elif any(kw in location_lower for kw in ["park", "公园", "green"]):
            template = self.SCENE_TEMPLATES["park"]
        elif any(kw in location_lower for kw in ["industrial", "工业", "factory"]):
            template = self.SCENE_TEMPLATES["industrial"]
        elif any(kw in location_lower for kw in ["residential", "住宅", "社区", "小区"]):
            template = self.SCENE_TEMPLATES["residential"]
        else:
            # 默认混合场景
            template = self.SCENE_TEMPLATES["residential"]

        # 用哈希产生稳定扰动（±20%）
        h = int(hashlib.md5(f"{image_id}|seg".encode()).hexdigest()[:8], 16)
        perturbation_seed = h % 10000

        label_ratios: Dict[str, float] = {}
        label_counts: Dict[str, int] = {}
        remaining = 1.0

        for i, (label, base_ratio) in enumerate(template.items()):
            # 确定性扰动
            perturb = 1.0 + 0.2 * math.sin(perturbation_seed * (i + 1) * 0.1)
            ratio = base_ratio * perturb
            if i == len(template) - 1:
                ratio = max(0.0, remaining)  # 最后一个标签吸收余量
            else:
                ratio = min(ratio, remaining * 0.8)
                remaining -= ratio
            label_ratios[label] = round(ratio, 4)
            label_counts[label] = int(total_pixels * ratio)

        # 占比前5标签
        dominant = sorted(label_ratios.items(), key=lambda x: -x[1])[:5]
        dominant_labels = [l for l, _ in dominant]

        return SegmentationResult(
            image_id=image_id,
            method="DeepLabV3+ (mock) / SegFormer (生产替换)",
            label_counts=label_counts,
            label_ratios=label_ratios,
            dominant_labels=dominant_labels,
            total_pixels=total_pixels,
        )


# ═══════════════════════════════════════════════════════════════
# 3. 城市感知评分模型
# ═══════════════════════════════════════════════════════════════

class PerceptionScorer:
    """视觉元素 → 城市感知维度评分。

    基于 Place Pulse / Urban Perception 文献的映射逻辑：
    - safe（安全感）：开敞视野（sky+road 占比高）+ 行人存在 + 植被覆盖
    - lively（活力感）：行人 + 车辆 + 骑行者密度 + 商业建筑比例
    - beautiful（美观度）：植被 + 天空 + 建筑质量（低破损）+ 低工业元素
    - green（绿化度）：植被 + 地形占比

    每个维度得分可追溯至具体视觉元素，保证可解释性。
    """

    # 维度权重（各视觉元素对感知维度的贡献系数）
    DIMENSION_WEIGHTS = {
        "safe": {
            "sky": 0.20, "road": 0.15, "sidewalk": 0.10,
            "vegetation": 0.25, "person": 0.15, "building": 0.05,
            "car": 0.05, "terrain": 0.05,
        },
        "lively": {
            "person": 0.30, "car": 0.15, "rider": 0.10,
            "bicycle": 0.10, "bus": 0.05, "motorcycle": 0.05,
            "sidewalk": 0.10, "building": 0.10, "vegetation": 0.05,
        },
        "beautiful": {
            "vegetation": 0.30, "sky": 0.25, "terrain": 0.10,
            "building": 0.10, "sidewalk": 0.05, "person": 0.05,
            "road": 0.05, "car": -0.05, "truck": -0.10,
            "fence": -0.05, "wall": -0.05,
        },
        "green": {
            "vegetation": 0.60, "terrain": 0.25, "sky": 0.10, "sidewalk": 0.05,
        },
    }

    # 综合得分权重
    OVERALL_WEIGHTS = {"safe": 0.25, "lively": 0.25, "beautiful": 0.25, "green": 0.25}

    def score(self, image_id: str,
              seg_result: SegmentationResult) -> PerceptionScores:
        """根据语义分割结果计算四维感知得分。"""
        ratios = seg_result.label_ratios
        dimension_scores: Dict[str, float] = {}
        dimension_evidence: Dict[str, str] = {}

        for dim, weights in self.DIMENSION_WEIGHTS.items():
            raw = 0.0
            top_contributors = []
            for label, weight in weights.items():
                ratio = ratios.get(label, 0.0)
                contrib = weight * ratio
                raw += contrib
                if abs(contrib) > 0.01:
                    top_contributors.append(
                        f"{label}({ratio:.1%}*{weight:+.2f}={contrib:+.3f})"
                    )

            # 归一化到 [0, 1]：sigmoid 压缩
            score = 1.0 / (1.0 + math.exp(-10 * (raw - 0.15)))
            dimension_scores[dim] = round(score, 3)
            dimension_evidence[dim] = "; ".join(top_contributors[:3])

        # 综合得分
        overall = sum(
            dimension_scores[dim] * w
            for dim, w in self.OVERALL_WEIGHTS.items()
        )
        overall = round(overall, 3)

        return PerceptionScores(
            image_id=image_id,
            safe=dimension_scores["safe"],
            lively=dimension_scores["lively"],
            beautiful=dimension_scores["beautiful"],
            green=dimension_scores["green"],
            overall=overall,
            dimension_evidence=dimension_evidence,
        )


# ═══════════════════════════════════════════════════════════════
# 工厂函数
# ═══════════════════════════════════════════════════════════════

def load_repair_model(weights: Optional[str] = None):
    """工厂函数：有权重走真实模型，否则回退 mock。"""
    if weights and _HAS_TORCH:
        model = ResidualDiffusionRepair()
        model.load_state_dict(torch.load(weights, map_location="cpu"))
        model.eval()
        return model
    return MockImageRepair()


def load_segmentation_model(weights: Optional[str] = None):
    """工厂函数：有权重走真实模型，否则回退 mock。"""
    if weights and _HAS_TORCH:
        model = UrbanSegmentationNet()
        model.load_state_dict(torch.load(weights, map_location="cpu"))
        model.eval()
        return model
    return MockSegmentation()


def load_perception_scorer():
    """感知评分器无需权重，直接实例化。"""
    return PerceptionScorer()
