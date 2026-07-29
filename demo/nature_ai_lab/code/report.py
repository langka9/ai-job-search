# -*- coding: utf-8 -*-
"""UrbanRestore 结构化报告生成。

将对比管线的结果组装为 JSON + Markdown 报告，便于审阅与下游对接。
"""
from __future__ import annotations

from schemas import InpaintComparisonReport


def generate_report(report: InpaintComparisonReport) -> InpaintComparisonReport:
    """报告生成入口（当前为透传，可扩展模板渲染）。"""
    return report
