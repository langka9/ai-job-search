# -*- coding: utf-8 -*-
"""UrbanRestore 结构化数据定义。

将图像修复/生成 Demo 的任务与输出显式建模为结构化槽位：
- 输入侧：SceneSpec（场景标识 + 图像路径 + 预计算指标）
- 输出侧：InpaintComparisonReport（修复对比报告）

设计动机（与申请人图像修复/生成系列论文一致）：
"理解问题" → "填充结构化槽位"，降低意图漂移；每条结论携带证据来源。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional


@dataclass
class SceneSpec:
    """内置城市场景规格。"""
    scene_id: str
    location: str
    description: str
    method: str
    images: Dict[str, str] = field(default_factory=dict)
    precomputed_metrics: Dict[str, float] = field(default_factory=dict)


@dataclass
class MethodResult:
    """某一修复方法的结果。"""
    method: str
    image_path: str
    psnr_db: float
    ssim: float
    note: str = ""


@dataclass
class InpaintComparisonReport:
    """端到端图像修复对比报告。"""
    scene_id: str
    location: str
    input_path: str
    truth_path: str
    ours: MethodResult
    baseline: MethodResult
    delta_psnr: float
    delta_ssim: float
    provenance: Dict[str, str] = field(default_factory=dict)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=indent)

    def to_markdown(self) -> str:
        lines = [
            f"# UrbanRestore 图像修复对比报告 — {self.scene_id}",
            "",
            f"**地点**：{self.location}",
            f"**核心方法**：{self.ours.method}",
            f"**对比基线**：{self.baseline.method}",
            "",
            "## 修复结果对比",
            "",
            "| 方法 | PSNR (dB) | SSIM | 图像 |",
            "|---|---|---|---|",
            f"| Ours | {self.ours.psnr_db:.2f} | {self.ours.ssim:.3f} | `{self.ours.image_path}` |",
            f"| Baseline | {self.baseline.psnr_db:.2f} | {self.baseline.ssim:.3f} | `{self.baseline.image_path}` |",
            "",
            f"**PSNR 提升**：{self.delta_psnr:+.2f} dB",
            f"**SSIM 提升**：{self.delta_ssim:+.3f}",
            "",
            "## 证据来源",
        ]
        for k, v in self.provenance.items():
            lines.append(f"- {k}：{v}")
        return "\n".join(lines)
