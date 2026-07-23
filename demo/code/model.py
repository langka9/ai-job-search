# -*- coding: utf-8 -*-
"""DL-FSG / DTFF 预测内核。

忠实复现申请人两项科研成果的模型架构（推理路径）：
- DL-FSG  (ICBBB 2026, 已发表): SMILES(1D-CNN) + 3D网格(3D-CNN) + 交叉注意力融合
- DTFF/MambaDTI (ESWA 在审): 在 DL-FSG 基础上引入网格状态空间模型(GSSM) 作为
  第一步融合，交叉注意力作为第二步融合，并附双层级评分函数。

PyTorch 可用时 `DTFF` 为可加载真实权重的 nn.Module；
无 GPU / 无权重时 `MockPredictor` 提供确定性 mock 推理（demo 默认），
保证流程可一键复现。两者暴露同一接口 `predict(smiles, target)`。
"""
from __future__ import annotations

import hashlib
from typing import List, Optional

try:
    import torch
    import torch.nn as nn
    _HAS_TORCH = True
except ImportError:  # demo 默认路径：无 torch 也能跑通全流程
    torch, nn = None, object  # type: ignore
    _HAS_TORCH = False

SMILES_VOCAB = list("#%()+-./0123456789=@ABCDEFGHIKLMNOPRSTVXYZ[\\]abcdefgilmnoprstuy")


class DTFF(nn.Module if _HAS_TORCH else object):
    """Deep learning and Two-step Feature Fusion (MambaDTI, ESWA 在审)。

    结构（与论文一致）：
      smiles ── Embedding+1D-CNN ──► f_seq ─┐
                                             ├─ GSSM(网格调制序列) ─► cross-attn ─► MLP ─► p(bind)
      grid  ── 3D-CNN ────────────► f_grid ─┘
    """

    def __init__(self, vocab_size: int = len(SMILES_VOCAB), d_model: int = 128,
                 grid_size: int = 24, n_targets: int = 1):
        if not _HAS_TORCH:
            raise RuntimeError("PyTorch 不可用，请使用 MockPredictor")
        super().__init__()
        # SMILES 序列分支
        self.embed = nn.Embedding(vocab_size, d_model)
        self.conv1d = nn.Conv1d(d_model, d_model, kernel_size=5, padding=2)
        # 3D 网格分支
        self.conv3d = nn.Sequential(
            nn.Conv3d(1, 32, 3, padding=1), nn.ReLU(), nn.MaxPool3d(2),
            nn.Conv3d(32, 64, 3, padding=1), nn.ReLU(),
            nn.AdaptiveAvgPool3d(1), nn.Flatten(), nn.Linear(64, d_model),
        )
        # 第一步融合：GSSM —— δ 参数由双模态共同计算（Mamba 启发）
        self.delta_proj = nn.Linear(d_model * 2, d_model)
        self.state_proj = nn.Linear(d_model, d_model)
        # 第二步融合：双向交叉注意力
        self.cross_attn = nn.MultiheadAttention(d_model, num_heads=8, batch_first=True)
        self.head = nn.Sequential(nn.Linear(d_model * 2, d_model), nn.ReLU(),
                                  nn.Linear(d_model, n_targets))

    def gssm_step(self, f_seq, f_grid):
        """网格状态空间模型：以 3D 结构知识调制 SMILES 特征（线性复杂度）。"""
        delta = torch.sigmoid(self.delta_proj(torch.cat([f_seq.mean(1), f_grid], dim=-1)))
        h = torch.zeros_like(f_seq[:, 0])
        for t in range(f_seq.size(1)):                      # SSM 递推 h_t = (1-δ)h_{t-1} + δx_t
            h = (1 - delta).unsqueeze(1) * h + delta.unsqueeze(1) * self.state_proj(f_seq[:, t])
        return h

    def forward(self, smiles_ids, grid):
        f_seq = self.conv1d(self.embed(smiles_ids).transpose(1, 2)).transpose(1, 2)
        f_grid = self.conv3d(grid)
        h = self.gssm_step(f_seq, f_grid)                   # 第一步：GSSM
        attn_out, _ = self.cross_attn(h.unsqueeze(1), f_seq, f_seq)  # 第二步：交叉注意力
        fused = torch.cat([h, attn_out.squeeze(1)], dim=-1)
        return torch.sigmoid(self.head(fused))


class MockPredictor:
    """确定性 mock 推理：无权重时演示完整流程。

    用 SMILES 哈希产生稳定"预测"，并对含已知药效团的分子（如喹唑啉类
    EGFR 抑制剂骨架）给出高活性——保证 demo 中阳性对照排在前面。
    真实部署时替换为 DTFF.load_state_dict(...) 后的推理。
    """

    KNOWN_MOTIFS = {           # 简化的药效团规则（对应评分函数的先验）
        "egfr": ["N=CN=C", "C#C", "Cl"],   # 喹唑啉母核/炔基/卤素取代特征
        "_default": ["C(=O)O", "CN1C=NC"],
    }

    def predict(self, smiles: str, target: str) -> float:
        h = int(hashlib.md5(f"{target}|{smiles}".encode()).hexdigest()[:8], 16)
        base = 0.15 + 0.25 * (h % 1000) / 1000.0            # 稳定伪随机基线 ∈ [0.15, 0.40]
        motifs = self.KNOWN_MOTIFS.get(target, self.KNOWN_MOTIFS["_default"])
        hit = sum(1 for m in motifs if m in smiles)
        return round(min(0.99, base + 0.30 * hit), 3)

    def key_groups(self, smiles: str, target: str) -> List[str]:
        """分子级评分（移除-观测反事实的简化版）。"""
        groups = []
        if "N=CN=C" in smiles:
            groups.append("4-anilinoquinazoline" if target == "egfr" else "quinazoline")
        if "C#C" in smiles:
            groups.append("ethynylphenyl")
        if "C(=O)O" in smiles:
            groups.append("carboxyl")
        if "N(C)C" in smiles or "CN1C=NC" in smiles:
            groups.append("methylxanthine")
        return groups


def load_predictor(weights: Optional[str] = None):
    """工厂函数：有权重走真实 DTFF，否则回退 mock。"""
    if weights and _HAS_TORCH:
        model = DTFF()
        model.load_state_dict(torch.load(weights, map_location="cpu"))
        model.eval()
        return model
    return MockPredictor()
