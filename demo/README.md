# MolScout —— 药物虚拟筛选与可解释性分析智能体 · Demo 说明

> 申请人：柯熔基 ｜ 目标方向：智能体赋能科学发现（AI for Science）
> 本 Demo 聚焦核心思路与关键技术路径，附关键代码（`code/`）、示例数据（`data/`）与端到端运行示例，证明提案的初步可行性。

---

## 一、任务目标、定位与价值

MolScout 旨在构建一个**药物虚拟筛选智能体的 baseline 实现**：在给定靶点蛋白与候选分子（SMILES 列表）的条件下，自动完成「任务解析 → 文献/知识检索 → 配体-靶点结合活性预测 → 官能团级可解释性分析 → 置信度门控 → 结构化调研报告」的端到端闭环。

该 baseline 定位于**计算药物发现流程的"控制与执行入口层"**，其核心价值在于验证三件事：

1. **科研成果可直接转化为智能体工具**：预测内核 DL-FSG / DTFF（MambaDTI）是申请人第一作者发表/在审的模型，在 DUD-E 基准（102 个靶点）上达到 AUC 0.99、准确率 0.99 的 SOTA 水平，且仅需配体信息（无需蛋白序列），覆盖蛋白信息缺失的真实研发场景；
2. **可解释性可以约束智能体幻觉**：分子级 + 靶点级双层级评分函数为每条预测提供官能团级化学依据，智能体报告中的每个结论都可溯源到具体的子结构证据；
3. **智能体工作流可以压缩科学发现周期**：将原本需要人工串联的"查文献 → 跑模型 → 看机理 → 写报告"流程，压缩为分钟级自动执行，且每一步可验证、可复现。

## 二、已完成的核心能力

当前 baseline 已完成端到端的虚拟筛选闭环，主要能力包括：

### 1. 任务解析与结构化能力
将用户的自然语言研究目标（如"帮我筛一批 EGFR 的潜在抑制剂"）解析为结构化任务规格（靶点、分子集合、输出要求、置信度阈值），将"理解问题"转化为"填充结构化槽位"，降低意图漂移。

### 2. 配体-靶点活性预测能力
以 DL-FSG / DTFF 模型为预测内核：SMILES 序列（1D-CNN）与 3D 分子网格（3D-CNN）双模态表示，经**网格状态空间模型（GSSM，Mamba 启发）+ 交叉注意力**两步融合，输出结合活性概率。模型不依赖蛋白输入，对 500+ 氨基酸的大蛋白靶点性能退化最小。

### 3. 官能团级可解释性分析能力
- **分子级评分**：通过移除单一官能团并观测预测变化，定位该分子中对结合贡献最大的关键基团（如 EGFR 抑制剂的芳香环、酰胺/脲结构）；
- **靶点级评分**：在靶点全部已知配体上聚合，区分 I 型（binder 独有）与 II 型（binder 富集）官能团，为分子优化提供方向。

### 4. 置信度门控与报告生成能力
综合预测概率、模型集成一致性与检索证据充分度输出**解析置信度**；低置信结果显式标注并拒识（建议补实验或扩数据），避免错误结论放大到下游。最终产出结构化 Markdown 调研报告 + JSON 结果。

## 三、Demo 输出示例说明

**输入：**
- 靶点蛋白（必填，如 `egfr`）
- 候选分子 SMILES 列表（必填，`data/sample_molecules.csv`）
- 自然语言研究目标（可选）

**输出：** 每次筛选包含三类信息——
- **结构化预测结果**：每个分子的结合概率、活性判定、排名
- **可解释性证据**：关键官能团列表（含 I/II 型标注）与逐分子基团贡献
- **置信度与解析说明**：整体置信度、各字段证据来源、拒识建议

示例（节选，完整见 `data/sample_output.json`）：

```json
{
  "target": "egfr",
  "predictions": [
    {"name": "Gefitinib", "binding_probability": 0.973, "active": true, "rank": 1}
  ],
  "interpretability": {
    "type_I_groups": ["4-anilinoquinazoline"],
    "rationale": "苯胺基喹唑啉骨架为 EGFR binder 独有特征，与已知抑制剂一致"
  },
  "confidence": 0.91,
  "abstain": false
}
```

## 四、核心原理（模型训练与能力构建）

### 1. 预测内核：双表示 + 两步特征融合（DL-FSG / DTFF）
- **双分子表示**：SMILES 捕获序列/拓扑信息（分词 + 1D-CNN），3D 分子网格捕获空间/结构信息（3D-CNN）；
- **第一步融合 GSSM**：Mamba 启发的状态空间模型以 3D 网格结构知识调制 SMILES 特征（δ 参数由双模态共同计算），实现线性复杂度长程依赖建模；
- **第二步融合交叉注意力**：双向交换更新后的两类特征，消融实验验证两步融合 > 任一步单独使用。

![DTFF 模型架构：SMILES 与 3D 网格双表示，经 GSSM 与交叉注意力两步融合后预测](images/dtff-architecture.png)

<p align="center"><sub>图 1 ｜ DTFF（MambaDTI，ESWA 在审）网络架构：SMILES 序列 + 3D 分子网格双表示，GSSM 第一步融合，跨模态注意力第二步融合</sub></p>

![DL-FSG 模型架构：(a) 分子表示与特征编码 (b) 交叉注意力机制 (c) 化合物-蛋白相互作用预测](images/dl-fsg-architecture.png)

<p align="center"><sub>图 2 ｜ DL-FSG（ICBBB 2026）网络架构：(a) 分子表示与特征编码 → (b) 交叉注意力融合 → (c) 活性预测</sub></p>

### 2. 可解释性：双层级评分函数
对官能团执行"移除-观测"反事实评分，分子级定位关键基团，靶点级归纳跨分子规律——这为智能体提供了**可验证的证据链**，而非依赖 LLM 的自由发挥。

![评分函数高亮 EGFR 靶向药物分子的关键官能团](images/egfr-functional-groups.jpg)

<p align="center"><sub>图 3 ｜ 分子级评分函数在 EGFR 靶向分子上高亮的关键官能团（青框）——智能体报告中每条结论的化学证据</sub></p>

### 3. 智能体工作流：LangGraph 状态图
工作流以 LangGraph `StateGraph` 实现（`code/agent_graph.py`）：`parse_task → retrieve → predict → interpret → confidence_gate → report`，其中 `confidence_gate` 为条件边——低置信时回流补充检索或直接拒识。框架源自申请人已发表的多智能体仿真工作（ICMLC 2026）：「掌握度 × Bloom 认知层级 × 置信度」三维结构化知识表示，以及滑动窗口压缩驱动的增量知识更新机制。

### 4. 数据构建
- 模型训练：DUD-E 基准（102 个靶点，binders/decoys 不平衡分类），5 折交叉验证；
- Demo 演示：`data/sample_molecules.csv` 含 2 个已知 EGFR 抑制剂（Gefitinib、Erlotinib，阳性对照）与 3 个日常化合物（阴性对照），用于端到端冒烟验证。

## 五、当前 Baseline 的能力边界

- 当前 Demo 以 mock 权重演示完整流程（`--mock` 默认模式）；真实权重来自 MambaDTI 训练管线，部署时需按靶点加载对应 checkpoint；
- 模型对训练集（DUD-E 102 靶点）之外的全新靶点家族需重新微调，当前通过置信度门控显式拒识；
- 文献检索节点当前为结构化模板占位，预留 Semantic Scholar / 企业内部库接口；
- 不承担分子生成与 ADMET 全流程预测职责，仅聚焦"活性预测 + 可解释性"单一环节的智能化。

这些限制是当前阶段的有意取舍：优先保证**每条输出可验证**，再逐步扩展能力面。

## 六、Baseline 的价值与验证结论

- 已验证「已发表科研模型 → 智能体工具」的转化路径可行，端到端流程在本仓库可一键复现（`python code/run_demo.py`）；
- 已验证双层级可解释性评分可嵌入智能体报告，使结论可溯源、可审阅；
- 已验证置信度门控可将低质量预测拦截在下游之前——"意图/结果理解"可以作为独立、可复用的系统组件从通用大模型中拆解出来。

![DL-FSG 在 DUD-E 102 个靶点上 AUC/AUPR 与基线模型对比](images/dl-fsg-dud-e-auc-aupr.png)

<p align="center"><sub>图 4 ｜ DL-FSG 在 DUD-E 全部 102 个靶点上的 AUC / AUPR 表现（紫线），稳定位于各基线模型上方</sub></p>

## 七、下一步可演进方向（简要）

- 接入真实文献检索（Semantic Scholar API）与分子性质工具（RDKit）形成干湿闭环；
- 引入分子生成模型（扩散/Flow，申请人另有 5 篇生成模型论文积累）实现"筛选 → 生成 → 再筛选"迭代；
- 多智能体分工：检索 Agent、预测 Agent、评审 Agent 协同，对齐 BohrClaw 长周期自主科研链路；
- 按靶点家族留一验证 + 主动学习选样，系统性提升泛化边界。

---

## 附：目录结构与运行方式

```
demo/
├── proposal.md              # 项目提议（≤500 字）
├── README.md                # 本说明文档
├── code/
│   ├── schemas.py           # 结构化任务/输出定义
│   ├── model.py             # DL-FSG / DTFF 模型架构（PyTorch，含 mock 推理）
│   ├── tools.py             # 智能体工具层（预测/可解释性/检索/置信度）
│   ├── agent_graph.py       # LangGraph 工作流定义
│   └── run_demo.py          # 端到端运行入口（无第三方依赖，mock 模式默认可跑）
├── data/
│   ├── sample_molecules.csv # 示例分子（SMILES 取自 PubChem）
│   └── sample_output.json   # 端到端示例输出
└── images/                  # 论文关键图表（架构 / 结果 / 可解释性）
```

运行：

```bash
cd demo/code
python run_demo.py --target egfr --molecules ../data/sample_molecules.csv --out ../data/sample_output.json
```

默认使用 mock 推理（无需 GPU / 无需第三方依赖）；加载真实权重需 `pip install torch` 并指定 `--weights`。
