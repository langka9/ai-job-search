# -*- coding: utf-8 -*-
"""验证执行器：安全执行 LLM 生成的验证程序，并提供判定所需的 helpers。

helpers 三层能力（每层都有可降级实现，demo 无第三方依赖）：
- check_validity  SMILES 合法性：RDKit 可用时走 RDKit，否则纯 Python
                  结构检查（字符集 / 括号配平 / 成环数字配对）；
- count_rings     环数：RDKit 或纯 Python 成环数字去重计数；
- affinity        结合活性：复用 model.load_predictor —— 有权重走真实
                  DTFF，否则 MockPredictor（确定性哈希 + 药效团规则）。

生成代码在受限命名空间执行（空 __builtins__），只能调用注入的 helpers，
与"奖励 = 可审计程序"的安全要求一致。
"""
from __future__ import annotations

import re
from typing import Dict, Optional

from rlvr_schemas import RewardSpec, CandidateRecord
from model import load_predictor

try:
    from rdkit import Chem as _Chem
    _HAS_RDKIT = True
except ImportError:  # demo 默认路径：无 rdkit 也能跑通全流程
    _Chem = None
    _HAS_RDKIT = False

_SMILES_CHARS = set("#%()+-./0123456789=@ABCDEFGHIKLMNOPRSTVXYZ[]abccefgilmnoprstuy")


def check_validity(smiles: str) -> bool:
    """SMILES 合法性：RDKit 优先，纯 Python 结构检查兜底。"""
    if not smiles:
        return False
    if _HAS_RDKIT:
        return _Chem.MolFromSmiles(smiles) is not None
    if any(ch not in _SMILES_CHARS for ch in smiles):
        return False
    if smiles.count("(") != smiles.count(")") or smiles.count("[") != smiles.count("]"):
        return False
    digits = re.findall(r"%\d{2}|\d", smiles)          # 成环数字须成对出现
    return all(digits.count(d) % 2 == 0 for d in set(digits))


def count_rings(smiles: str) -> int:
    """环数估计：RDKit 精确值，或成环数字去重计数（SSSR 的粗近似）。"""
    if _HAS_RDKIT:
        mol = _Chem.MolFromSmiles(smiles)
        return mol.GetRingInfo().NumRings() if mol else 0
    return len(set(re.findall(r"%\d{2}|\d", smiles)))


def make_helpers(weights: Optional[str] = None) -> Dict:
    """组装注入生成代码的 helpers（活性判定复用 DL-FSG/DTFF 预测内核）。"""
    predictor = load_predictor(weights)
    return {
        "check_validity": check_validity,
        "count_rings": count_rings,
        "affinity": lambda smi, target: predictor.predict(smi, target),
    }


def exec_verifier(generated_code: str):
    """在受限命名空间执行生成的验证程序，取出 verify 函数。"""
    ns: Dict = {}
    exec(compile(generated_code, "<generated_reward>", "exec"),
         {"__builtins__": {}}, ns)
    return ns["verify"]


class VerifierSuite:
    """奖励判定套件：对候选执行生成的验证程序，按 all_pass 规则给二元奖励。"""

    def __init__(self, spec: RewardSpec, weights: Optional[str] = None):
        self.spec = spec
        self.helpers = make_helpers(weights)
        self.verify_fn = exec_verifier(spec.generated_code)
        self._desc = {c.cid: c.description for c in spec.constraints}

    def score(self, smiles: str, edits) -> CandidateRecord:
        checks = self.verify_fn(smiles, self.helpers)
        failed = [cid for cid, ok in checks.items() if not ok]
        reward = 1.0 if not failed else 0.0
        detail = "" if not failed else f"未通过 {failed[0]}：{self._desc[failed[0]]}"
        return CandidateRecord(smiles=smiles, edits=list(edits),
                               reward=reward, checks=checks, detail=detail)
