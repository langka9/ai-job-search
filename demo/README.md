# MolScout —— 基于可验证奖励的分子优化智能体 · Demo 说明

> 申请人：柯熔基 ｜ 目标方向：智能体赋能科学发现（AI for Science）
> 本 Demo 聚焦核心思路与关键技术路径，附关键代码（`code/`）、示例数据（`data/`）与端到端运行示例，证明提案的初步可行性。

---

## 一、任务目标、定位与价值

MolScout 构建**药物研发「筛选 → 优化」闭环的可验证智能体 baseline**，包含两条相互支撑的轨道：

- **虚拟筛选轨道**：给定靶点与候选分子（SMILES），自动完成「任务解析 → 文献/知识检索 → 配体-靶点结合活性预测 → 官能团级可解释性分析 → 置信度门控 → 结构化报告」；
- **分子优化轨道**：给定已结合靶点的参考分子（先导）与自然语言优化目标，自动完成「目标解析 → **LLM 生成可执行验证程序** → **GRPO 可验证奖励优化** → 优化轨迹分析」，产出全部通过程序化验证的候选分子与可审计轨迹。

分子优化是药物研发中试错成本最高的环节。直接套用 LLM 生成存在两个公认痛点：SFT 能生成合法结构但常常"合法却无用"（活性/性质不达标）；RLHF 依赖可被打分的连续奖励，存在 reward hacking——分子在奖励函数上拿高分、化学上却不合理。MolScout 的价值主张是：

1. **可靠性：奖励 = 可执行的客观验证程序**。LLM 从自然语言目标中提取靶点特异性约束并生成验证代码（RDKit 类规则 + 申请人一作活性预测模型 DL-FSG/MambaDTI，DUD-E 102 靶点 AUC 0.99），每个候选必须逐项通过才得奖励 1，否则为 0——验证不通过的生成分子根本拿不到奖励，从机制上避免 reward hacking；
2. **定制化：验证标准随任务逐条生成**。现有 RLHF/DPO 类方法对生成分子只能套用一套统一评分，而 GRPO 原生支持按 prompt 定制奖励条件——不同靶点、不同优化目标挂不同的验证程序；
3. **可解释：优化全程产出可审计证据链**。每个候选携带得到它的编辑推理链与逐项验证结果；轨迹分析用事实统计量（通过率曲线、瓶颈约束、编辑偏好漂移）而非人工或 LLM 主观判断评估推理质量——与 BohrClaw/SciMaster 的「interpret–invoke–verify」验证门（validation gate）范式一致。

## 二、已完成的核心能力

### 1. 任务解析与结构化能力
将自然语言研究目标解析为结构化任务规格（靶点、分子集合、输出要求、置信度阈值），将"理解问题"转化为"填充结构化槽位"，降低意图漂移。

### 2. 配体-靶点活性预测能力
以 DL-FSG / DTFF 模型为预测内核：SMILES 序列（1D-CNN）与 3D 分子网格（3D-CNN）双模态表示，经**网格状态空间模型（GSSM，Mamba 启发）+ 交叉注意力**两步融合，输出结合活性概率。模型不依赖蛋白输入，对 500+ 氨基酸的大蛋白靶点性能退化最小。**在优化轨道中，该内核同时承担奖励中的"活性验证"职责**——已发表模型直接成为 RLVR 的可验证信号源。

### 3. 官能团级可解释性分析能力
- **分子级评分**：通过移除单一官能团并观测预测变化，定位该分子中对结合贡献最大的关键基团（如 EGFR 抑制剂的芳香环、酰胺/脲结构）；
- **靶点级评分**：在靶点全部已知配体上聚合，区分 I 型（binder 独有）与 II 型（binder 富集）官能团，为分子优化提供方向。

### 4. 置信度门控与报告生成能力
综合预测概率、模型集成一致性与检索证据充分度输出**解析置信度**；低置信结果显式标注并拒识（建议补实验或扩数据），避免错误结论放大到下游。

### 5. 可验证奖励生成能力
将自然语言优化目标（如"保持 EGFR 活性，去除氯取代并缩短吗啉侧链"）提取为**靶点特异性约束集**（骨架保持、去氯、环数上限、预测活性下限等），并渲染为一段**独立可执行的 Python 验证程序**（`data/generated_reward_egfr.py`）。奖励从"黑箱打分"变为"可落盘、可审计、可复算的代码"。

### 6. GRPO 可验证奖励优化能力
在验证程序的 0/1 奖励下运行 GRPO：组内采样候选 → 程序验证 → 组内相对优势（无 critic）→ 策略更新。GRPO 的组相对结构天然支持**按任务挂不同验证程序**（per-prompt 奖励），且省去了 RL 流程中的奖励预测网络——没有把另一个可被 hack 的模型加回来。

### 7. 优化轨迹事实性分析能力
逐轮记录通过率、各约束未通过次数、策略高概率编辑，训练结束后输出可复算的分析结论：通过率是否爬升、瓶颈约束如何迁移、编辑偏好（=推理链组成）是否向目标化学意图收敛——**用事实指标把"输出提升"转译为"推理链质量提升"的证据**。

## 三、Demo 输出示例说明

**筛选轨道**（`run_demo.py`）：输入靶点 + 候选分子 CSV，输出逐分子结合概率排名、I/II 型官能团证据、整体置信度与拒识建议（示例见 `data/sample_output.json`）。

**优化轨道**（`run_rlvr_demo.py`）：输入优化任务 JSON（参考分子 + 自然语言目标），输出三类信息——

- **奖励规格**：LLM 生成的约束集 + 可执行验证程序（落盘可审计）；
- **优化轨迹**：逐轮平均奖励 / 通过率 / 策略快照；
- **最优候选与推理链**：通过全部验证的分子 + 得到它的编辑序列。

示例（实跑节选，完整见 `data/rlvr_sample_output.json`）：

```json
{
  "target": "egfr",
  "reward_spec": {
    "reward_rule": "all_pass",
    "constraints": [
      {"cid": "c3", "kind": "motif_absent", "description": "去除氯取代（目标明确要求脱氯）"},
      {"cid": "c5", "kind": "affinity_min", "description": "预测结合活性不低于阈值（DL-FSG/DTFF 内核打分 ≥ 0.5）"}
    ]
  },
  "iterations": [
    {"iteration": 1, "mean_reward": 0.38, "pass_rate": 0.38},
    {"iteration": 12, "mean_reward": 1.0, "pass_rate": 1.0}
  ],
  "top_candidates": [
    {"smiles": "COC1=CC2=C(N=CN=C2C=C1OCCN)NC4=CC(=C(C=C4))F",
     "edits": ["shorten_tail", "dechlorinate"], "reward": 1.0}
  ]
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
筛选工作流以 LangGraph `StateGraph` 实现（`code/agent_graph.py`）：`parse_task → retrieve → predict → interpret → confidence_gate → report`，其中 `confidence_gate` 为条件边——低置信时回流补充检索或直接拒识。框架源自申请人已发表的多智能体仿真工作（ICMLC 2026）：「掌握度 × Bloom 认知层级 × 置信度」三维结构化知识表示，以及滑动窗口压缩驱动的增量知识更新机制。

### 4. 可验证奖励：LLM 生成验证程序
关键设计是**让 LLM 做"验证程序的生成者"而非"结果的裁判"**（`code/reward_codegen.py`）：
- 若让 LLM 直接当裁判给奖励，被训模型的能力上限就是裁判模型，且引入主观偏差与算力开销；
- 让 LLM 把优化目标翻译为**可执行验证代码**，判定由程序客观完成——RDKit 类规则保证化学合法性/子结构/拓扑约束，申请人已发表预测模型保证活性约束；
- 验证标准**随任务逐条生成**：同一优化器，不同靶点/目标挂不同验证程序（GRPO 的 per-prompt 奖励原生支持），突破"一套统一评分"的限制；
- 生成代码在受限命名空间执行（空 `__builtins__`），只调用注入的 helpers——奖励函数本身可落盘、可审计、可复算（示例：`data/generated_reward_egfr.py`）。

### 5. GRPO：组内相对优势的可验证奖励优化
`code/grpo_trainer.py` 实现了完整的 GRPO 机制：
- **组采样**：每个优化任务（prompt）采样 G 个候选，候选 = 策略（片段编辑上的 softmax 分布）抽取的编辑序列；
- **程序验证奖励**：验证程序逐项判定，全通过 = 1，否则 = 0——二元可验证奖励不存在可 hack 的连续打分面；
- **相对优势**：A_i = (r_i − mean(r)) / (std(r) + ε)，与 GRPO 论文公式一致，无 critic 网络；
- **策略更新**：REINFORCE 得分函数估计（分类分布闭式梯度）。

demo 在单参考分子、离散编辑空间上小规模运行（CPU 秒级），但组采样、相对优势、无 critic 的算法结构与生产路径（TRL/verl + 生成模型连续采样）完全同构。

### 6. 优化轨迹的事实性分析
选择分子优化而非从零生成的另一原因：**有参考分子就有可验证的锚点**（参考分子通常已能结合靶点）。轨迹分析不依赖人工或 LLM 主观判断，只用可复算统计量（`grpo_trainer.analyze_trace`）：
- 通过率曲线：本 demo 实跑前 1/3 轮平均 56% → 后 1/3 轮 100%；
- 瓶颈约束迁移：早期失败集中在"去氯"约束（c3，11 次），后期归零；
- 编辑偏好漂移：策略从均匀探索收敛为「fluorinate 83% / dechlorinate 10%」——即模型稳定学会"去氯且保持喹唑啉母核"的编辑组合，与优化目标的化学意图一致。

这组指标与"输出提升"存在正向关系，可把候选分子的改进转译为推理链质量的证据；规模化后即以事实指标策展推理数据，替代昂贵人工验证或有偏 LLM 评判。

### 7. 工程判断：微调与编排的分工
本 Demo 的技术选型遵循一条明确判断：**单次预测用微调保障（已发表模型），多步流程用工作流编排（LangGraph/GRPO 循环）**——分子属性预测是单一操作，值得沉淀为模型权重；而"生成 → 验证 → 再生成"是跨上下游的多步任务，属于编排层（harness）的职责，奖励信号经 GRPO 回流改进生成策略。框架负责上下文与流程，微调负责把验证信号固化进模型行为。

### 8. 数据构建
- 模型训练：DUD-E 基准（102 个靶点，binders/decoys 不平衡分类），5 折交叉验证；
- 筛选演示：`data/sample_molecules.csv` 含 2 个已知 EGFR 抑制剂（Gefitinib、Erlotinib，阳性对照）与 3 个日常化合物（阴性对照）；
- 优化演示：`data/optimization_task.json` 以 Gefitinib 为参考分子（已上市 EGFR 抑制剂，PubChem CID 123631），优化目标含去氯、侧链缩短、骨架保持与活性保持。

## 五、当前 Baseline 的能力边界

- 两个轨道均以 mock 权重演示完整流程（mock 为默认模式，无需任何标志）；真实权重来自 MambaDTI 训练管线，部署时按靶点加载 checkpoint（`--weights`）；
- 奖励生成当前为确定性规则模板（mock LLM），生产替换为 LLM API（输出同一 RewardSpec schema，接入点已预留）；RDKit 缺失时验证降级为纯 Python 结构检查（代码中显式标注）；
- GRPO 在离散片段编辑空间小规模演示，验证算法机制；生产动作为生成模型（LLM/扩散）在连续化学空间的采样，训练基建对应 TRL/verl；
- 模型对训练集（DUD-E 102 靶点）之外的全新靶点家族需重新微调，当前通过置信度门控显式拒识；
- 文献检索节点当前为结构化模板占位，预留 Semantic Scholar / 企业内部库接口；
- 不承担 ADMET 全流程预测与合成路线规划职责，聚焦"活性预测 + 可解释性 + 可验证优化"环节的智能化。

这些限制是当前阶段的有意取舍：优先保证**每条输出可验证**，再逐步扩展能力面。

## 六、Baseline 的价值与验证结论

- 已验证「已发表科研模型 → 智能体工具」的转化路径可行，两个轨道在本仓库均可一键复现（`python code/run_demo.py` / `python code/run_rlvr_demo.py`）；
- 已验证**已发表预测模型可直接充当 RLVR 的活性验证信号**——科研成果不只是报告里的引用，而是奖励函数的一部分；
- 已验证 GRPO + 程序验证奖励的优化闭环：实跑 12 轮内通过率 38% → 100%，策略收敛到符合化学意图的编辑组合，全程无人工干预、无 LLM 主观打分；
- 已验证双层级可解释性评分与置信度门控可嵌入智能体报告，使结论可溯源、可审阅——"意图/结果理解"可以作为独立、可复用的系统组件从通用大模型中拆解出来。

![DL-FSG 在 DUD-E 102 个靶点上 AUC/AUPR 与基线模型对比](images/dl-fsg-dud-e-auc-aupr.png)

<p align="center"><sub>图 4 ｜ DL-FSG 在 DUD-E 全部 102 个靶点上的 AUC / AUPR 表现（紫线），稳定位于各基线模型上方</sub></p>

## 七、下一步可演进方向（简要）

- 验证程序生产化：接入 LLM API 生成约束（schema 已定义），引入 RDKit 精确描述符与 ADMET 预测，对接 Bohrium 的分子性质计算能力形成"agent-ready"验证套件；
- 优化器规模化：动作空间替换为生成模型连续采样（申请人另有 5 篇生成模型论文积累），训练基建迁移 TRL/verl，实现"筛选 → 生成 → 验证 → 再生成"迭代；
- 对齐 Bohrium+SciMaster 飞轮（arXiv:2512.20469）：本 demo 的验证门与轨迹分析对应其 validation gates 与 execution traces——优化轨迹可作为 offline refinement 信号回流改进模型，形成"在线执行 → 离线改进"的闭环；
- 推理链策展规模化：以事实指标（通过率、约束迁移、编辑偏好）批量筛选高质量推理轨迹，作为后续 SFT/继续训练的数据；
- 多智能体分工：检索 Agent、预测 Agent、优化 Agent、评审 Agent 协同，对齐 BohrClaw 长周期自主科研链路。

---

## 附：目录结构与运行方式

```
demo/
├── proposal.md              # 项目提议（≤500 字）
├── README.md                # 本说明文档
├── code/
│   ├── schemas.py           # 筛选轨道：结构化任务/输出定义
│   ├── model.py             # DL-FSG / DTFF 模型架构（PyTorch，含 mock 推理）
│   ├── tools.py             # 筛选工具层（预测/可解释性/检索/置信度）
│   ├── agent_graph.py       # LangGraph 筛选工作流定义
│   ├── run_demo.py          # 筛选轨道运行入口（无第三方依赖，mock 默认）
│   ├── rlvr_schemas.py      # 优化轨道：任务/奖励规格/候选/报告定义
│   ├── reward_codegen.py    # 可验证奖励生成（目标 → 约束 → 可执行验证程序）
│   ├── verifiers.py         # 验证执行器（受限命名空间 + RDKit/纯 Python 双路径）
│   ├── grpo_trainer.py      # GRPO 优化器（组采样/相对优势/策略更新/轨迹分析）
│   └── run_rlvr_demo.py     # 优化轨道运行入口（无第三方依赖，mock 默认）
├── data/
│   ├── sample_molecules.csv       # 筛选示例分子（SMILES 取自 PubChem）
│   ├── sample_output.json         # 筛选端到端示例输出
│   ├── optimization_task.json     # 优化任务（参考分子 + 自然语言目标 + GRPO 配置）
│   ├── generated_reward_egfr.py   # 生成的验证程序（奖励 = 可审计代码的证据）
│   └── rlvr_sample_output.json    # 优化端到端示例输出（实跑生成）
└── images/                        # 论文关键图表（架构 / 结果 / 可解释性）
```

运行（两个轨道均默认 mock，无需 GPU / 无需第三方依赖）：

```bash
cd demo/code
# 轨道一：虚拟筛选
python run_demo.py --target egfr --molecules ../data/sample_molecules.csv --out ../data/sample_output.json
# 轨道二：可验证奖励分子优化
python run_rlvr_demo.py --task ../data/optimization_task.json \
    --out ../data/rlvr_sample_output.json --code-out ../data/generated_reward_egfr.py
```

加载真实权重需 `pip install torch` 并指定 `--weights`；安装 rdkit 后验证自动切换精确描述符。
