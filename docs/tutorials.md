# MolScout 完全教程：从每一行代码到面试走查

> 读者：柯熔基 ｜ 目标岗位：DP Technology（深势科技）追光计划二期 · 智能体赋能科学发现
> 对象：`demo/dp_technology_ai4s/`（MolScout —— 基于可验证奖励的分子优化智能体）
> 撰写日期：2026-07-25 ｜ 本教程全部数字均来自 `demo/dp_technology_ai4s/data/*.json` 实跑或撰写时的当场重跑（命令随文给出），未跑不写。

---

## 第 0 章 · 导读：怎么用这份教程达到"完全熟悉"

### 0.1 为什么有这份教程

MolScout 是你与 Claude Code 共建的（简历上写的就是"以 Claude Code 为核心开发工具"——口径一致，不伪装独立手写）。评审/面试官读这份代码时，**任何一行都可能被追问设计动机**。"是我挂名的"和"我能脱稿讲清每一行"之间，就是这份教程要补的距离。

### 0.2 学习契约

- 每章末尾有「自测勾选」，**不看资料能讲清才打勾**；第 12 章有总清单和现场走查动线。
- GRPO 是 demo 的灵魂考点（你自己点名要搞清楚），教程给它三个位置：第 6 章（RL 前置）、第 7 章（原理推导）、第 8 章（真实数据手算实战）+ 附录 A（手算练习册）。验收标准：**能白板推导、能手算一轮更新、能 2 分钟脱稿口述**。
- 数字红线：本教程引用的每个数字都可复算——要么在 `demo/dp_technology_ai4s/data/*.json` 里，要么给出了重跑命令。引用预测数值时带"（mock 推理）"限定；**DUD-E 102 靶点 AUC 0.99 是真实论文结果**（ICBBB 2026），两者永不混写。

### 0.3 Demo 文件地图

```
demo/dp_technology_ai4s/
├── proposal.md            # ≤500 字项目提议（价值主张的唯一权威表述）
├── README.md              # Demo 说明（七章，投递物的门面）
├── code/
│   ├── schemas.py         # 筛选轨道：TaskSpec/Prediction/ScreeningReport 数据结构
│   ├── model.py           # DL-FSG/DTFF 真实架构(nn.Module) + MockPredictor + load_predictor 工厂
│   ├── tools.py           # 工具层：parse_task/search_literature/predict_binding/score_functional_groups/confidence_gate
│   ├── agent_graph.py     # LangGraph 状态图 + 零依赖串行回退
│   ├── run_demo.py        # 筛选轨道 CLI 入口
│   ├── rlvr_schemas.py    # 优化轨道：OptimizationTask/RewardSpec/CandidateRecord 等
│   ├── reward_codegen.py  # 自然语言目标 → 约束集 → 可执行验证程序
│   ├── verifiers.py       # 受限命名空间执行生成代码；helpers 注入；all_pass 二元奖励
│   ├── grpo_trainer.py    # 纯 Python GRPO：组采样/相对优势/闭式更新/轨迹分析
│   └── run_rlvr_demo.py   # 优化轨道 CLI 入口
└── data/
    ├── sample_molecules.csv       # 2 阳性对照 + 3 阴性对照
    ├── sample_output.json         # 筛选实跑输出
    ├── optimization_task.json     # 优化任务（Gefitinib + NL 目标 + GRPO 配置）
    ├── generated_reward_egfr.py   # 生成的验证程序（落盘可审计的奖励本体）
    └── rlvr_sample_output.json    # 优化实跑输出（12 轮轨迹）
```

### 0.4 贯穿全 demo 的设计模式：「真实但可降级」

四条规则（出自 `docs/solutions/design-patterns/real-but-degradable-demo.md`，面试可直接引用）：

1. **机制不压缩，规模压缩**——GRPO 训练器在 7 条离散编辑上实现完整的组采样 → 组内标准化优势 → REINFORCE 闭式更新，与 TRL/verl 生产路径**算法同构**，只是规模小、CPU 秒级跑完；
2. **每个重依赖一个可降级接口**——torch（`model.py:18-24`）、rdkit（`verifiers.py:22-27`）、langgraph（`run_demo.py:38-44`）全部 `try/except ImportError`，mock 确定性输出保证叙事正确；
3. **降级边界三处声明**——代码注释、README 能力边界节、输出 JSON 的 `provenance` 字段。诚实性本身是加分项，隐藏降级才是风险；
4. **确定性可复现**——seed 注入（`grpo_trainer.py:79`），所有对外数字必须来自实跑，禁止手编。

> ⚠️ 反例（曾被踩过的坑，面试可主动讲）：初版回流逻辑 `retries` 计数不自增导致**死循环**——降级路径也必须按真实逻辑同等测试，"只是 demo"不是免测理由。

### 0.5 推荐路径

顺序读第 1→5 章（筛选轨道），第 6→8 章重点啃（RL→GRPO），第 9→10 章（奖励生成与执行），第 11 章考前串讲，第 12 章 + 附录 A 考前冲刺自测。

---

## 第 1 章 · Demo 全景：筛选—优化闭环的架构地图

> 教学目标：3 分钟脱稿讲清两条轨道各自做什么、怎么交接、为什么这样设计。

### 1.1 两条轨道一张图

```
轨道一：虚拟筛选（run_demo.py）
  靶点 + 分子 CSV + NL 目标
    → parse_task(结构化槽位) → retrieve(知识检索) → predict(活性预测)
    → interpret(官能团可解释性) → confidence_gate(置信度门控)
                                    ├─ 低置信且未重试 → 回流 retrieve(最多 1 次)
                                    └─ 通过/拒识 → report(显式标注)
                                    │
轨道二：分子优化 RLVR（run_rlvr_demo.py）
  参考分子 + NL 优化目标
    → generate_reward_spec(约束集 + 可执行验证程序,落盘)
    → GRPO(组采样 → 程序验证 0/1 奖励 → 组内相对优势 → 策略更新)
    → analyze_trace(通过率曲线/瓶颈约束/编辑偏好漂移)
                                    │
交接点：轨道一的 DL-FSG/DTFF 预测内核 = 轨道二 c5 约束的活性判定信号
        （verifiers.py:60 的 affinity helper 直接复用 model.load_predictor）
```

### 1.2 三个价值主张（proposal.md 的骨架，面试必背）

1. **可靠**：奖励 = 可执行的客观验证程序，逐项全过才得 1——没有可被打分的连续面，**从机制上避免 reward hacking**；
2. **定制**：验证标准随任务逐条生成（GRPO 原生支持 per-prompt 奖励），突破 RLHF/DPO "一套统一评分"的限制；
3. **可解释**：全程产出编辑推理链与逐项验证结果，用事实统计量而非人工/LLM 主观判断评估——契合 SciMaster「interpret–invoke–verify」验证门范式。

### 1.3 为什么做"先导优化"而不是"从头生成"（de novo）

两个理由（README 四.6）：① 有参考分子就有**可验证的锚点**——参考分子（Gefitinib）已上市、已知结合靶点，优化目标的合理性可由它背书；② 优化轨迹天然携带"推理链质量"的事实证据（通过率、瓶颈迁移），比 de novo 的开放式生成更容易客观评估。

### 1.4 两个入口对照

| | `run_demo.py`（筛选） | `run_rlvr_demo.py`（优化） |
|---|---|---|
| 输入 | `--target --molecules [--goal --threshold --weights]` | `--task [--weights --out --code-out]` |
| 核心链路 | `agent_graph` 状态图/串行回退 | `generate_reward_spec → GRPOTrainer.train → analyze_trace` |
| 降级设计 | langgraph 缺失→`run_sequential`；无权重→MockPredictor | rdkit 缺失→纯 Python 校验；无权重→MockPredictor |
| provenance | 预测内核/可解释性/文献背景/执行引擎（`run_demo.py:55-61`） | 奖励生成/活性判定/优化算法/动作空间（`run_rlvr_demo.py:67-74`） |

**面试追问**

- Q：两条轨道怎么闭环？A：筛选轨道证明"我有可信的活性预测能力"（已发表模型），优化轨道把这份能力用作 RLVR 奖励里的 c5 活性验证信号——**科研成果直接成为奖励函数的一部分**，这是全 demo 最核心的一个句子。
- Q：只能保留一个设计，保哪个？A：保留"奖励 = LLM 生成的可执行验证程序"。它是 anti-reward-hacking 的机制根基，也是 per-prompt 定制和可审计性的来源；其他组件（LangGraph、mock、甚至 GRPO 实现本身）都有替代方案。
- Q：demo 里哪些是真的哪些是 mock？A：机制全真（GRPO 数学、模型架构、工作流语义），重依赖全可降级（torch 权重/rdkit/langgraph/LLM API），降级点逐一写进 provenance。数字上：轨迹统计、通过率、策略概率全部真实；逐分子活性数值是 mock（标注），DUD-E AUC 0.99 是真实论文结果。

**自测勾选**

- [ ] 不看图能画出 1.1 的双轨道流程，标出交接点代码位置（`verifiers.py:60`）
- [ ] 背出三个价值主张，且每条能给一个代码证据
- [ ] 说清"为什么不 de novo"的两个理由

---

## 第 2 章 · 化学信息学最小基础：SMILES、药效团与可降级校验

> 教学目标：读懂 demo 用到的 SMILES 子集，讲清纯 Python 校验能做什么、不能做什么。

### 2.1 SMILES 三十秒版

SMILES = 用一行字符串编码分子结构：原子写字母（C/N/O/F/Cl），键默认单键（`=` 双键、`#` 三键），分支用括号 `()`，环用数字标记开/合位点（`C1...C1` 成一个环），芳香原子小写（`c`、`n`）。Demo 只用这个子集，不需要更深的化学。

### 2.2 Gefitinib 逐段解剖（参考分子，必须能指着讲）

```
COC1=CC2=C(N=CN=C2C=C1OCCCN3CCOCC3)NC4=CC(=C(C=C4)Cl)F
└┬┘└──────┬──────┘└┬┘└────┬────┘└──────────┬──────────┘
 甲氧基   稠合双环   喹唑啉  丙基吗啉侧链      3-氯-4-氟苯胺
         (苯环+含氮环) 母核   (N3CCOCC3)      (4-苯胺基)
```

- **喹唑啉母核**：`N=CN=C` 是其特征子串，也是 c2 约束要保的药效骨架（`reward_codegen.py:47-51`）；
- **吗啉侧链**：`N3CCOCC3`——优化目标"缩短吗啉侧链"指的就是它（`shorten_tail` 编辑把 `OCCCN3CCOCC3` 换成 `OCCN`，直接拆掉这个环）；
- **氯取代**：苯胺环上的 `Cl`——c3 约束要去除的对象；
- **环数字**：1、2、3、4 四个 → 参考分子 4 个环，这就是 c4 `max_rings=4` 的出处（`reward_codegen.py:61` 对参考分子的环数字去重计数）。

### 2.3 纯 Python 校验：三个检查 + 明确的能力边界

`verifiers.py:32-43` 的 `check_validity`（无 rdkit 时）：① 字符集合法（`_SMILES_CHARS`，29 行）；② 括号/方括号配平（40 行）；③ 成环数字成对出现（42-43 行，`re.findall(r"%\d{2}|\d", ...)` 后每个数字出现次数为偶数）。

`verifiers.py:46-51` 的 `count_rings`：无 rdkit 时 = 环数字**去重个数**（51 行），是 SSSR（最小环集）的粗近似——对 demo 这类常规小分子够用；稠环/螺环的精确环数只有 RDKit `GetRingInfo().NumRings()`（49-50 行）能给。

> 诚实声明（面试直接说）：纯 Python 路径是**结构粗检**，不查价态、芳香性、键级合理性——那些需要 RDKit 的 sanitization。这正是"降级边界显式标注"的意义：代码注释（`verifiers.py:5-7`）和 README 能力边界都写明了。

### 2.4 五个示例分子与"阳性必然排前"的 mock 设计

`data/sample_molecules.csv`：Gefitinib、Erlotinib（已知 EGFR 抑制剂，阳性对照）+ Aspirin、Caffeine、Paracetamol（日常化合物，阴性对照），SMILES 取自 PubChem。

mock 预测器对 egfr 的药效团规则（`model.py:85-88`）：`["N=CN=C", "C#C", "Cl"]`——喹唑啉母核/炔基/卤素。Erlotinib 命中 2 个（N=CN=C、C#C）、Gefitinib 命中 2 个（N=CN=C、Cl）、三个阴性对照命中 0 个 → **阳性对照必然排在前面**，demo 叙事在任何机器上稳定成立。注意 Erlotinib 不含 Cl——所以"Cl"这个 motif 是 Gefitinib 独有的，这是第 8 章 c3×c5 权衡的伏笔。

### 2.5 DUD-E 基准（真实论文结果，非 mock）

DL-FSG 的训练/评测基准：DUD-E 含 102 个蛋白靶点，每个靶点有已知活性分子（binders）与性质相似但无活性的诱饵（decoys），构成不平衡分类任务；5 折交叉验证，DL-FSG 取得 AUC 0.991（ICBBB 2026，一作）。demo 里所有"102 靶点 / DUD-E / AUC 0.99"的表述都指向这个**真实结果**；demo 运行中的逐分子概率数值才是 mock。

**面试追问**

- Q：没有 RDKit，你的校验可靠吗？A：分两层答——结构层面（字符/配平/成环配对）可靠且确定性；化学层面（价态/芳香性）不可靠，所以显式声明降级边界，生产环境装 rdkit 即自动切换精确路径（`verifiers.py:36-37,48-50`）。
- Q：c4 环数上限 4 是怎么来的？A：对参考分子 SMILES 的成环数字去重计数（`reward_codegen.py:61`），Gefitinib 有 1/2/3/4 四个环数字。"缩短侧链"类目标触发该约束，鼓励拓扑简化。
- Q：mock 让阳性排前，是不是作弊？A：这是**为演示叙事设计的确定性先验**，且在 provenance 里写明"mock 推理"——它不假装真实性能；真实性能声明全部指向论文的 DUD-E 结果。隐藏才是作弊，标注就是工程。

**自测勾选**

- [ ] 能指着 Gefitinib SMILES 说出四个结构分区及对应约束（c2/c3/c4）
- [ ] 背出纯 Python 校验的三个检查和它不能查的两件事（价态、芳香性）
- [ ] 说清 DUD-E 的构成（102 靶点、binders/decoys、不平衡分类）和哪部分是真、哪部分是 mock

---

## 第 3 章 · 预测内核精读：DL-FSG / DTFF 双模态两步融合

> 教学目标：逐行讲清 `model.py` 的真实架构与 mock 数学；CNN/注意力/SSM 基础不展开（你是专家），笔墨全在**设计意图与答辩话术**。

### 3.1 架构总览（`model.py:29-74`，与论文一致）

```
smiles ── Embedding+1D-CNN ──► f_seq ─┐
                                       ├─ GSSM(网格调制序列) ─► cross-attn ─► MLP ─► sigmoid ─► p(bind)
grid  ── 3D-CNN ────────────► f_grid ─┘
```

- SMILES 分支：`nn.Embedding` + `Conv1d(kernel=5)`（`model.py:44-45`）捕获序列/拓扑局部模式；
- 3D 网格分支：两层 `Conv3d` + 自适应池化 + 线性层（`model.py:47-51`）捕获空间结构；
- **第一步融合 GSSM**（网格状态空间模型，Mamba 启发）：`model.py:52-54,60-66`；
- **第二步融合交叉注意力**：`nn.MultiheadAttention`（`model.py:56,72`）；
- 预测头：`MLP + sigmoid` 输出结合概率（`model.py:57-58,74`）。

### 3.2 GSSM 的两个设计意图（面试深挖点）

```python
delta = torch.sigmoid(self.delta_proj(torch.cat([f_seq.mean(1), f_grid], dim=-1)))
h = torch.zeros_like(f_seq[:, 0])
for t in range(f_seq.size(1)):                      # h_t = (1-δ)h_{t-1} + δx_t
    h = (1 - delta).unsqueeze(1) * h + delta.unsqueeze(1) * self.state_proj(f_seq[:, t])
```

1. **δ 由双模态共同计算**（`model.py:62`）：δ 是门控/选择信号——对应 Mamba 的 input-dependent selection（Δ、B、C 随输入变化）这一核心机制。让 3D 网格（空间结构知识）参与决定"每个 SMILES 位置该写入多少、遗忘多少"，就是"用 3D 结构知识调制序列特征"的实现方式；
2. **δ 用 `f_seq.mean(1)` 全局池化而非逐位**：网格特征是分子级全局信息（整个 3D 结构的池化表示），用它调制时序列分支也应给全局上下文，而不是某个局部位置。递推本身是线性复杂度 O(L·d)，相对注意力的 O(L²) 是长序列卖点——和你 Mamba 工作的卖点一致。

### 3.3 交叉注意力的接法（`model.py:72`）

```python
attn_out, _ = self.cross_attn(h.unsqueeze(1), f_seq, f_seq)  # query=h, k/v=f_seq
```

GSSM 输出 `h` 是"被网格调制后的全局状态"，把它作为**单个 query** 回去查询原始序列特征 `f_seq`——让全局状态有选择地回看序列细节，完成双向信息交换。`h` 与 `attn_out` 拼接后进 MLP（73-74 行）。

**消融结论**（README 四.1，真实论文结论）：两步融合 > 任一步单独使用。**无蛋白输入卖点**（README 二.2）：模型只用配体双表示，不依赖蛋白结构/序列输入，对 500+ 氨基酸的大蛋白靶点性能退化最小——这是泛化性的核心叙事。

### 3.4 MockPredictor 数学：必须能手算（`model.py:90-95`）

```python
h = int(hashlib.md5(f"{target}|{smiles}".encode()).hexdigest()[:8], 16)
base = 0.15 + 0.25 * (h % 1000) / 1000.0      # 稳定伪随机基线 ∈ [0.15, 0.40]
hit = sum(1 for m in motifs if m in smiles)   # 每命中一个药效团 +0.30
return round(min(0.99, base + 0.30 * hit), 3)
```

三个**已验证**的手算例（撰写时用同一公式重算，与 `data/sample_output.json` 一致）：

| 分子 | h%1000 | base | 命中 motif | 最终 |
|---|---|---|---|---|
| Erlotinib@egfr | 231 | 0.208 | N=CN=C、C#C → 2 | 0.208+0.60 = **0.808** |
| Gefitinib@egfr | 78 | 0.169 | N=CN=C、Cl → 2 | 0.169+0.60 = **0.769** |
| Aspirin@egfrxxx（未知靶点走 `_default` motif） | 687 | 0.322 | C(=O)O → 1 | 0.322+0.30 = **0.622** |

`key_groups`（`model.py:97-108`）是分子级"移除-观测反事实评分"的 demo 简化：不真的逐个移除官能团重算，而是按 motif 命中直接标注关键基团——降级边界，注释里写明（92-93 行注释在 `tools.py`，此处见 `model.py:98`）。

### 3.5 工厂 = 单一降级开关（`model.py:111-118`）

`load_predictor(weights)`：有权重且有 torch → 加载真实 DTFF；否则 → MockPredictor。两者暴露**同一接口** `predict(smiles, target)`，调用方（`tools.py:74`、`verifiers.py:56`）完全无感。一个函数守住整个 demo 的最重依赖。

**面试追问**

- Q：GSSM 和你发表的 Mamba 工作什么关系？A：DTFF 就是 MambaDTI（ESWA 在审）的架构复现——GSSM 是把 Mamba 的 input-dependent selection 思想用到"3D 网格调制 SMILES 序列"的跨模态场景；递推线性复杂度的性质一致。
- Q：交叉注意力的 q/k/v 各是什么、为什么这么接？A：q = GSSM 调制后的全局状态 h（升维成单 token 序列），k/v = 原始序列特征 f_seq——全局状态主动回看局部细节，双向交换后再拼接。
- Q：mock 预测会不会在评审面前露馅？A：不会，因为它从不假装真实：provenance 写明"mock 推理"，公式简单可手算（我刚手算了三个），设计目标是流程可复现而非性能声明。
- Q：真权重路径怎么走？A：`--weights` 传入 checkpoint，`load_predictor` 加载 `DTFF.load_state_dict`（`model.py:113-117`），接口不变；权重来自 MambaDTI 训练管线。

**自测勾选**

- [ ] 能默画 3.1 的架构图并讲出 GSSM 两个设计意图
- [ ] 手算 MockPredictor 对 Erlotinib 的 0.808（md5→231→0.208→+0.60）
- [ ] 说清 `load_predictor` 为什么是"单一降级开关"

---

## 第 4 章 · 工具层：结构化槽位、双层级可解释性、置信度门控

> 教学目标：掌握 `tools.py` 五个工具的输入输出与生产接入点；手算置信度；讲清两次拒识实跑。

### 4.1 五工具对照（`tools.py`）

| 工具 | 行号 | 输入 → 输出 | 生产接入点 |
|---|---|---|---|
| `parse_task` | 44-56 | CLI 参数 + CSV → `TaskSpec` | LLM 槽位填充（48-49 行注释） |
| `search_literature` | 59-69 | 靶点 → (摘要, 来源) | Semantic Scholar API / 内部库 + Uni-Parser（62-63 行注释） |
| `predict_binding` | 72-86 | TaskSpec → 排序的 `Prediction` 列表 | `--weights` 真实 DTFF |
| `score_functional_groups` | 89-107 | 靶点 + 预测 → 靶点级 I/II 型报告 | 论文版评分函数（真实反事实移除） |
| `confidence_gate` | 110-127 | 三者 → (置信度, 拒识?, 原因) | 校准集上学习权重 |

"理解问题 → 填充结构化槽位"的动机写在 `schemas.py:8-10`：显式槽位降低意图漂移，每条结论携带证据来源。

### 4.2 双层级可解释性（`tools.py:89-107`）

- **分子级**：`Prediction.key_groups`（mock 版见第 3.4 节）；
- **靶点级**：聚合全部活性分子的关键基团 `observed`（96-97 行），对照知识库给出 I 型（binder 独有）/II 型（binder 富集）。
- **细读点 1（type_I 兜底）**：`type_I = [g for g in kb.get("type_I", []) if not observed or g in observed]`（98 行）——候选集中**没有**活性分子时（`observed` 为空），返回知识库全量 type_I 列表；有活性分子时只保留实际观察到的。
- **细读点 2（蓝军发现，面试主动讲 = 加分）**：`rationale` 的生成条件（100-103 行）只检查 `actives and observed`，**不检查靶点是否在知识库**。未知靶点（如 egfrxxx）时仍会生成"与已知 binder 结构特征一致"的过度声明文本。救场的是门控（见 4.3：evidence 因 type_I 为空降为 0.6）——但严格说这是 rationale 文案的瑕疵，改进方向是让 rationale 对 `known` 分支。**能自己发现这种瑕疵并讲清后果与修法，比背结论值钱得多。**

### 4.3 置信度门控：公式、手算与两次拒识实跑（`tools.py:110-127`）

```python
evidence = 1.0 if interp.type_I_groups and n_active > 0 else 0.6
coverage = 1.0 if known else 0.5
confidence = round(0.5 * top + 0.3 * evidence + 0.2 * coverage, 3)
```

三分量语义：**预测强度**（top 概率）× **证据一致性**（可解释性是否支持）× **靶点覆盖度**（是否在已验证范围）。这是选择性预测（selective prediction）思想：**拒识优于强答**——低置信结论显式标注并给出建议，不静默放大到下游。

手算例 1（egfr 正常路径，`data/sample_output.json`）：top=0.808，evidence=1.0（type_I 非空且 2 个活性），coverage=1.0 → 0.5×0.808+0.3×1.0+0.2×1.0 = **0.904** ≥ 0.6 → 不拒识。✅ 与 JSON 的 `"confidence": 0.904` 一致。

手算例 2（未知靶点，撰写时实跑 `python run_demo.py --target egfrxxx --molecules ../data/sample_molecules.csv`）：mock 走 `_default` motif，Aspirin 凭 C(=O)O 命中排到第一（0.622，mock 推理）——**对未知靶点把阿司匹林排第一，正是必须拒识的胡说八道**；evidence=0.6（type_I 空），coverage=0.5 → 0.5×0.622+0.3×0.6+0.2×0.5 = **0.591** < 0.6 → 拒识，报告显式标注原因与建议（"补充该靶点已知配体重训/微调后再筛"）。✅ 实跑打印 0.59。

实跑例 3（强制拒识，撰写时实跑 `--threshold 0.95`）：置信度 0.90 < 0.95 → 触发回流一次（retrieve 再跑一遍），因工具是确定性的，二次门控结论不变，retries 用尽 → 出拒识报告。教学点：**回流机制在确定性工具下改变不了结果，但证明了回路结构正确**；生产环境检索/LLM 非确定时回流才有实际意义。

阈值来自 CLI（`run_demo.py:31`，默认 0.6）。

**面试追问**

- Q：置信度三个系数（0.5/0.3/0.2）怎么定的？A：诚实答——demo 级启发式，人工设定；生产应在**校准集**上学习（Platt scaling / isotonic regression），关键是公式结构（强度×证据×覆盖）而非具体权重。能讲"怎么把它做对"比假装系数有出处重要。
- Q：拒识之后系统做什么？A：条件边回流 retrieve 一次补充证据（`agent_graph.py:67-71`），仍低则出**显式拒识报告**（含原因与建议），不静默失败。
- Q：type_I 兜底的语义？A：无活性分子时返回知识库全量 type_I（信息退化为先验），有活性时只保留实际观察到的交集——见 4.2 细读点。
- Q：文献检索是真检索吗？A：内置知识库占位（egfr/hivpr 两条），生产接 Semantic Scholar/内部库 + Uni-Parser 解析图表与分子式——接入点在注释里写明（`tools.py:62-63`），与 DP 的 Uni-Parser 方向直接呼应。

**自测勾选**

- [ ] 默写置信度公式并指出三个分量在 `tools.py:115-120` 的行号；手算 0.904 与 0.591
- [ ] 讲清两次拒识实跑各自的触发原因（自然低覆盖 vs 强制高阈值）与回流行程
- [ ] 复述 rationale 过度声明瑕疵 + 修法（蓝军发现）

---

## 第 5 章 · 智能体工作流：LangGraph 状态图与条件边

> 教学目标：默画状态图，讲清条件边语义、retry 预算、图与串行回退的等价性。（你有 ICMLC 2026 LangGraph 多智能体工作，本章只讲 demo 特有的工程判断。）

### 5.1 状态图（`agent_graph.py` docstring 6-10 行）

```
parse_task → retrieve → predict → interpret → confidence_gate
                                                   │        │
                                            (低置信,回流)  (通过/拒识)
                                                   ↓        ↓
                                               retrieve   report → END
```

### 5.2 状态槽位与节点（`agent_graph.py:25-64`）

`ScreeningState`（`TypedDict, total=False`，25-35 行）：spec / literature_summary / literature_source / predictions / interpretability / confidence / abstain / abstain_reason / retries / weights。`total=False` = 槽位随流程逐步填充，不必初始化全量。

节点逐一：

- `parse_task_node`（40-41 行）是 **no-op**——TaskSpec 已在入口处由 `tools.parse_task` 结构化。保留它的两个理由：图的对称性（每个能力一个节点）；生产环境这个位置换成 LLM 槽位填充节点，图结构不变。**陷阱考点：别被问住"这个节点为什么是空的"。**
- `confidence_gate_node`（59-64 行）：**`retries` 仅在 abstain 时 +1**（62 行）——通过门控不消耗重试预算。
- `route_after_gate`（67-71 行）：`abstain and retries <= 1` → 回 retrieve。**最多回流一次**：第一次拒识 retries 0→1，路由回 retrieve；第二次拒识 retries 1→2，`2 <= 1` 不成立 → 进 report（含拒识）。

### 5.3 图与串行回退的等价性（`agent_graph.py:74-113`）

`build_graph`（74-94 行）：`add_conditional_edges("confidence_gate", route_after_gate, {"retrieve": "retrieve", "report": "report"})`。注意 `report` 节点是**恒等 lambda**（84 行）——报告组装不在图内，而在 `run_demo.py:46-62`（图负责状态流转，报告是展示层，职责分离）。

`run_sequential`（97-113 行）：同一套节点函数 + while 循环复刻同一逻辑——`if not abstain: break` / `if retries > 1: break`。**图模式与串行模式共用节点函数**（38 行注释），这是"降级 ≠ 换逻辑"的关键：降级路径的行为差异为零。

切换机制（`run_demo.py:38-44`）：`try: build_graph() except ImportError: run_sequential(...)`，执行引擎写进 provenance（"串行回退（未安装 langgraph）"）。

> ⚠️ 反例（design-pattern 文档 59 行）：初版串行回退里 retries 不自增 → 死循环。教训：**降级路径要按真实逻辑同等测试**。另外诚实点：这里只 catch `ImportError`——langgraph 装了但 API 大变时会报错而非静默降级，这是可讲的后续加固点。

### 5.4 图 vs 手写循环：什么时候值得上 LangGraph

| 维度 | LangGraph 状态图 | 手写循环 |
|---|---|---|
| 控制流 | 声明式（节点+边+条件边），结构即文档 | 命令式，逻辑埋在循环里 |
| 可观测 | 每节点状态快照，天然接 trace | 自己加日志 |
| 长周期能力 | checkpoint/中断续跑/human-in-the-loop（生产特性） | 自己造 |
| 依赖 | 需要 langgraph | 零依赖 |

Demo 的取舍：两者都要——图模式展示生产形态，串行模式保证任何环境可复现。生产映射：BohrClaw 式长周期自主科研链路（多 Agent、checkpoint、人机回环）正是 LangGraph 的主场。

**面试追问**

- Q：为什么用 LangGraph 而不是 for 循环？A：控制流声明式化 + 状态可观测 + 生产可升级到 checkpoint/HITL；同时保留同逻辑零依赖回退，评审环境无依赖可跑。
- Q：回流会不会死循环？A：不会——retry 预算硬上限 1（`retries <= 1` 才允许回流），且 retries 只在 abstain 时自增；历史上真踩过不自增的死循环坑，修好后降级路径纳入同等测试。
- Q：`total=False` 为什么？A：槽位随节点逐步填充（retrieve 之后才有多数字段），强制全量初始化会引入无意义的 None 噪音。

**自测勾选**

- [ ] 默画状态图标出条件边函数名（`route_after_gate`）与 retry 上限代码位置（67-71 行）
- [ ] 讲清 `parse_task_node` 为什么是 no-op、`report` 为什么是恒等 lambda
- [ ] 复述死循环反例与教训

---

## 第 6 章 · RL 基础速成：从策略梯度到 GRPO 的谱系

> 教学目标：为 GRPO 双章铺齐前置——策略梯度、baseline、actor-critic、PPO 各讲"理解 GRPO 省略了什么"所需的最小集；四类训练范式对比；三个必讲概念。

### 6.1 把分子优化写成 RL 问题（single-state bandit）

五要素：状态 s、动作 a、策略 π(a|s)、奖励 r、目标 J(θ)=E_{a~π_θ}[r]。本 demo 是最简形态——**单状态 bandit**：状态 = 优化任务（参考分子+目标），动作 = 从编辑库采样的编辑序列，奖励 = 程序验证的 0/1。没有多步转移，恰好把"环境动力学"剥离，让 GRPO 的算法结构赤裸裸地露出来。

### 6.2 策略梯度定理与 REINFORCE

目标 J(θ) = E_{a~π_θ}[r(a)]。对 θ 求导，用 log-derivative trick（∇π = π·∇log π）：

```
∇J(θ) = E_{a~π_θ}[ ∇log π_θ(a|s) · r(a) ]
```

直觉：把"采样到的动作的对数概率"往奖励方向推——好动作概率拉高，坏动作概率压低。REINFORCE 直接用采样奖励；问题在于**方差大**（同一动作不同次采样奖励抖动，梯度方向噪声大）。

### 6.3 Baseline：减一个基准，无偏但降方差

```
∇J(θ) = E[ ∇log π(a|s) · (r(a) − b(s)) ]
```

引入 baseline b(s) 在期望意义下不改变梯度（E[∇logπ] = 0，减常数项期望为零），但能显著降方差：只奖励"比预期好"的部分。A(a,s) = r − b 就是**优势（advantage）**。问题变成：baseline 从哪来？

### 6.4 Actor-Critic 与 PPO：baseline 的工业化答案及其代价

- **Actor-Critic**：学一个价值网络 V(s)（critic）当 baseline——critic 自己也要训练，LLM 场景下 critic 与 policy 同量级，**显存与算力近似翻倍**，且奖励稀疏时 critic 很难学准；
- **PPO**：在 actor-critic 上加两个稳定器——clip（截断重要性采样比，限制单步更新幅度）与 KL 约束（别偏离参考策略太远），优势用 GAE 估计。工业界默认答案，但整套机器很重。

### 6.5 四类训练范式对比（面试高频表）

| 范式 | 监督信号 | 在线探索 | 奖励来源 | 可被 hack？ | 在本 demo 的位置 |
|---|---|---|---|---|---|
| SFT | 人工标注的正确答案 | 无 | — | — | "合法却无用"：能模仿合法结构，不保证活性/性质达标 |
| RLHF | 人类偏好 | 有 | **学习出来的奖励模型** | 有——奖励模型是近似，policy 会钻它的漏洞 | 被替代对象 |
| DPO | 离线偏好对 | 无 | 偏好对直接建模 | 无法表达"逐项程序约束全过才得分" | 被替代对象 |
| **RLVR** | 程序化验证 | 有 | **可执行验证程序**（客观） | 机制上避免——0/1 判定没有连续打分面 | **本 demo** |

### 6.6 三个必讲概念

1. **Reward hacking**：奖励是真实目标的代理，代理越可学习，越容易被钻空子。分子实例就在本 demo：只最大化预测活性，策略会选中 `shorten_tail`（保氯缩短侧链，mock 活性 0.956，全场最高）——但它没脱氯，化学意图完全不符。连续可打分的奖励面就是攻击面。
2. **LLM-as-judge 上限**：若让另一个 LLM 当裁判给奖励，被训模型的能力上限就是裁判模型，还引入主观偏差与算力开销（README 四.4）。出路：LLM 只做"验证程序的生成者"，判定交给程序。
3. **Per-prompt 奖励的结构性需求**：不同靶点、不同优化目标的合格标准根本不同（脱氯 vs 增溶 vs 降毒），"一套统一评分"在分子优化里行不通——需要每个任务挂自己的验证程序。GRPO 的组采样结构天然支持这一点（每个 prompt 独立采组、独立算优势）。

**面试追问**

- Q：baseline 为什么无偏？A：E_{a~π}[∇logπ(a|s)·b(s)] = b(s)·∇Σπ = b(s)·∇1 = 0——减去的项期望为零，只降方差不改方向。
- Q：DPO 为什么不适合这里？A：DPO 用离线偏好对，没有在线探索，也无法表达"五条程序约束全过才得 1、差一条就是 0"的硬验证语义。
- Q：SFT "合法却无用"在分子上具体指什么？A：SFT 学会的是"像训练集里的分子"，生成结构合法但活性/性质不达标——优化目标（脱氯保活）不是模仿能表达的，需要奖励信号。

**自测勾选**

- [ ] 默写策略梯度与带 baseline 的形式，解释 baseline 无偏
- [ ] 背出四类范式对比表
- [ ] 用 shorten_tail 0.956 的例子讲清 reward hacking

---

## 第 7 章 · GRPO 原理篇：从零讲透（用户点名章）

> 教学目标：不看资料能完成——① 从 REINFORCE 三步推出 GRPO；② 默写优势公式并逐项解释；③ 白板推导闭式梯度；④ 讲清退化情形。GRPO = Group Relative Policy Optimization，出自 DeepSeekMath（2024），经 DeepSeek-R1 广为人知，是本 demo 的优化器。

### 7.1 动机三连问（建立直觉）

1. **critic 为什么贵/难？** LLM 场景 critic 与 policy 同规模，显存算力翻倍；奖励稀疏（大多数分子不过验证）时价值函数学不准，烂 critic 反过来污染 policy。
2. **二元可验证奖励下，critic 还想学什么？** 奖励只有 0/1，"预期奖励"就是**通过率**——这东西不需要神经网络学，同一道题多采几次直接数出来。
3. **为什么"同题多答比一比"就够了？** 对同一个 prompt 采 G 个回答：比同组平均好的就是真好（正优势），比平均差的就是真差（负优势）。**组内均值就是免费的 baseline**——不需要 critic，不需要跨 prompt 泛化。

### 7.2 三步演化：REINFORCE → Actor-Critic → GRPO

```
REINFORCE:     A = r − b(s)，b 是手工/启发式基准
Actor-Critic:  A = r − V_φ(s)，V 是要训练的 critic 网络（贵、可能学不准）
GRPO:          A_i = (r_i − mean(r_1..r_G)) / (std(r_1..r_G) + ε)
               对同一 prompt 采 G 个输出，组内均值当 baseline，组内 std 做尺度归一
```

GRPO 的两个"扔掉"：**扔掉 critic**（组内均值替代）、**扔掉跨样本比较**（每个 prompt 自成一个参照系——这正是 per-prompt 定制奖励能成立的结构基础）。

### 7.3 完整算法（demo 版，`grpo_trainer.py:130-148`）

```
对每轮迭代：
  1. 组采样：从当前策略 π_θ 采 G=8 个候选，每个候选 = k=2 次独立编辑抽取（_sample_group, 84-100 行）
  2. 程序验证：每个候选跑生成的验证程序，r_i = 1 当且仅当五条约束全过（verifiers.py:84）
  3. 相对优势：A_i = (r_i − mean) / (std + 1e-8)（_update, 105-112 行）
  4. 策略更新：z_j += lr · A_i · (1[e=j] − π_j) / k_edits（113-116 行）
```

### 7.4 与 DeepSeekMath 原版对照：demo 省略了什么（诚实标注）

原版 GRPO 目标函数在 REINFORCE 项外还有两件套：

- **PPO-style clip**：截断新旧策略概率比，限制单步更新幅度；
- **KL 正则**：−β·KL(π_θ ‖ π_ref)，防止策略漂移离参考模型太远（LLM 场景防"reward 上去了但模型废了"）。

demo 版**两者都省略**——理由：离散 7 编辑小动作空间、12 轮短训练、无预训练参考模型要守护。这是"规模压缩"的一部分，**面试被问必须答得出**：① 知道原版有；② 知道各自作用；③ 知道生产版（TRL/verl + LLM）必须加回，尤其 KL——LLM RL 没有 KL 约束会把模型训成只钻奖励空子的废模型。

### 7.5 闭式推导：softmax 分类分布的 ∇logπ（白板必考）

策略 = 7 个编辑上的 softmax：π_j = e^{z_j} / Σ_m e^{z_m}。对 logit z_j 求导（链式法则两步）：

```
log π_e = z_e − log Σ_m e^{z_m}
∂log π_e/∂z_j = 1[e=j] − e^{z_j}/Σ_m e^{z_m} = 1[e=j] − π_j
```

于是 REINFORCE 更新有闭式解（无需自动微分，纯 Python 可写）：

```
Δz_j = lr · A · (1[e=j] − π_j) / k_edits        ← grpo_trainer.py:113-116
```

逐项解读：采样到的编辑（e=j）梯度为 (1−π_j) > 0 → logit 上升；其余编辑梯度为 (−π_j) < 0 → logit 下降，幅度正比于自身概率——**概率越高的未采样动作被压得越狠**，softmax 归一性自动保持。`/k_edits` 把一条链的优势均摊给 k 次抽取（每步抽取对最终候选"贡献相等"的独立假设；更细粒度可按位置赋不同优势——可讲的改进方向）。`_softmax` 的 max 减法（46-50 行）是标准数值稳定技巧（e^{z−max} 防溢出，不改变分布）。

### 7.6 退化情形：std → 0（数学 + 实跑证据）

组内奖励全同时分两种：全过（都会了，没有可比较的优劣）或全错（没有正样本可学）。此时 mean = r，分子为 0、std ≈ 0——优势要么全零要么 0/0 未定义，**学习信号消失**。代码处理：`if std < 1e-8: return`（`grpo_trainer.py:108-109`），该轮跳过更新。

**实跑证据**：本 demo 第 9-12 轮组内 8/8 全过（`data/rlvr_sample_output.json` 的 `fail_counts: {}`、pass_rate 1.0）→ 连续四轮触发该分支，策略真正冻结（logits 不再变化）。注意区分：`top_edits` 自第 3 轮起就稳定不变，但第 3-8 轮 std>0、**更新仍在发生**（只是没改变前三排序），第 9-12 轮才是 std≈0 的真冻结——面试别把这段因果讲混。工程含义：① 这是天然的收敛/早停信号；② 若长期全错（std=0 且 mean=0），说明任务对当前策略太难——需要奖励 shaping、更大 G 或课程式约束渐进。

### 7.7 为什么除以 std？（以及反方观点）

- **正方**：尺度归一——不同 prompt 的奖励分布宽度不同（有的组 7 过 1 错、有的 4 过 4 错），除以 std 让每个 prompt 的更新幅度可比，超参数（lr）跨任务通用；优势无量纲。
- **反方（Dr. GRPO 等讨论，点到为止）**：std 归一会给"极端组"（如 7 过 1 错，std 很小）的少数派样本放大的优势，引入难度相关的偏置；有工作主张只减均值不除 std。
- **面试安全答**：知道除 std 的动机（尺度不变），知道存在争议与变体，demo 与 GRPO 原式保持一致。

### 7.8 无 critic 的代价（不能只讲优点）

① 依赖组规模 G——G 太小则 mean/std 估计噪声大（demo G=8 是教学规模，生产常见 16-64）；② 奖励离散度低时（接近全过/全错）信号弱；③ 单状态 bandit 下无所谓，多步场景没有 V(s) 做信用分配会更难——生产 LLM 场景答案是"组内相对 + 更长轨迹按 token/步共享 outcome 优势"。

### 7.9 为什么二元 RLVR 奖励特别适合 GRPO

二元奖励下优势**只有两个取值**（A_pass、A_fail），baseline = 组内通过率——不需要任何函数逼近；判定是程序执行，没有可学习的打分面；per-prompt 验证程序与组采样结构天然对齐。**RLVR × GRPO 是结构性匹配，不是偶然选择。**

### 7.10 两分钟口述版（背这个，teach-back 用）

"GRPO 解决一个问题：不用 critic 怎么做策略优化。它对同一道题让模型采 G 个回答，用程序验证给每个回答 0 或 1 的奖励，然后**组内比较**——奖励减去组均值、除以组标准差得到优势，比同组好的回答概率拉高、差的压低，不需要任何价值网络。我的 demo 里 G=8、每个候选是 2 次编辑采样，softmax 策略下 ∇logπ 有闭式解 onehot 减 probs，所以整个训练器是纯 Python 的。组内奖励全同时优势退化，代码里 std 小于 1e-8 就跳过更新——实跑第 9 到 12 轮真的触发了，策略收敛冻结。12 轮内通过率从 38% 爬到 100%，策略从均匀探索收敛到'氟代 83%、脱氯 10%'，和'脱氯保骨架'的化学意图一致。生产版对应 TRL/verl，动作换成生成模型的连续采样，加回 KL 正则——算法结构同构。"

**面试追问**

- Q：白板推 ∇logπ = onehot − probs。A：见 7.5，从 log π_e = z_e − log Σe^{z_m} 两步链式法则。
- Q：std≈0 时发生什么、你的实跑里出现过吗？A：优势退化、跳过更新（`grpo_trainer.py:108-109`）；出现过——第 9-12 轮全过，策略冻结，top_edits 从第 3 轮起不变可为证。
- Q：为什么 advantage 除以 std？A：尺度归一、跨 prompt 可比、lr 通用；知道 Dr. GRPO 的偏置争议，demo 与原式一致。
- Q：GRPO 相比 PPO 省掉 critic 的代价？A：见 7.8——G 要够、奖励离散度低时信号弱、多步信用分配能力让渡。
- Q：/k_edits 合理吗？A：各步抽取对候选贡献相等的独立假设下的均摊；改进方向是按位置/效果细分优势。

**自测勾选**

- [ ] 不看稿完成 7.2 三步演化推导
- [ ] 默写 A_i 公式并指出代码行号（105-112）
- [ ] 白板推出 onehot − probs（7.5 全程）
- [ ] 讲清 std≈0 的两种情形、代码处理、实跑证据（108-109；it9-12）
- [ ] 流畅背出 7.10 两分钟版

---

## 第 8 章 · GRPO 实战篇：真实数据手算（用户点名章）

> 教学目标：用 seed=42 的真实轨迹，手算 it1 完整更新；讲清两个实现陷阱、c3×c5 权衡、轨迹三段与生产映射。**本章全部数字来自 `data/rlvr_sample_output.json` 与撰写时的当场重跑（seed=42 确定性复现）。**

### 8.1 配置与代码地图

`data/optimization_task.json`：iterations=12、group_size=8、k_edits=2、lr=0.3、seed=42——完全确定，任何人重跑必然复现同一轨迹。

| 函数 | 行号 | 职责 |
|---|---|---|
| `_softmax` | 46-50 | max 减法数值稳定的 softmax |
| `apply_edits` | 53-66 | 应用编辑序列；**只记录真实生效的编辑** |
| `GRPOTrainer._sample_group` | 84-100 | 按当前策略采 G 组、每组 k 次（累积分布逆变换采样） |
| `GRPOTrainer._update` | 102-116 | GRPO 更新（优势 + 闭式梯度） |
| `GRPOTrainer._stat` | 118-128 | 组统计（mean/pass/fail_counts/top_edits） |
| `GRPOTrainer.train` | 130-148 | 主循环：采样→验证→更新→统计 |
| `final_policy` / `select_top_candidates` / `analyze_trace` | 150-197 | 最终策略 / 选优 / 事实性轨迹分析 |

7 条编辑（`grpo_trainer.py:35-43`）：noop（恒等）/ fluorinate（Cl→F）/ dechlorinate（去 Cl）/ shorten_tail（吗啉长链→OCCN）/ demethylate（脱甲基）/ morph_to_piperidine（吗啉→哌啶）/ open_morpholine（吗啉开环）。

### 8.2 it1 全程手算（真实组，非构造）

撰写时以 seed=42 复现的第 1 轮**真实采样组**（可用第 12 章的命令自行重跑验证）：

| # | 采样序列 | 生效编辑 | 奖励 | 失败约束 |
|---|---|---|---|---|
| 1 | demethylate, noop | demethylate | 0 | c3 |
| 2 | fluorinate, fluorinate | fluorinate | **1** | — |
| 3 | morph_to_piperidine, demethylate | 两者 | 0 | c3 |
| 4 | open_morpholine, noop | open_morpholine | 0 | c3 |
| 5 | dechlorinate, noop | dechlorinate | **1** | — |
| 6 | fluorinate, shorten_tail | 两者 | 0 | c5 |
| 7 | noop, fluorinate | fluorinate | **1** | — |
| 8 | demethylate, shorten_tail | 两者 | 0 | c3 |

（fail_counts：c3×4、c5×1——与 JSON 第 1 轮完全一致。）

**Step 1 优势**：3 过 5 败 → mean = 0.375；var = [3×0.625² + 5×0.375²]/8 = 0.234375；std ≈ 0.4841。

```
A_pass = (1 − 0.375)/0.4841 ≈ +1.291      A_fail = (0 − 0.375)/0.4841 ≈ −0.775
检验：3×1.291 + 5×(−0.775) ≈ 0   ← 组内优势加权和恒为 0（标准化的自洽性）
```

**Step 2 逐 logit 更新（以 fluorinate 为例）**：初始均匀策略 π = 1/7 ≈ 0.1429，lr/k = 0.15。每个候选对其采样序列中的**每一次抽取**贡献 `0.15 × A × (1[e=fluor] − 0.1429)`：

| 候选 | A | fluor 被采次数 | 贡献 |
|---|---|---|---|
| 1 [demethylate,noop] | −0.775 | 0 | 2×0.15×(−0.775)×(−0.1429) = +0.0332 |
| 2 [fluor,fluor] | +1.291 | 2 | 2×0.15×1.291×0.8571 = +0.3320 |
| 3 [morph2pip,demethyl] | −0.775 | 0 | +0.0332 |
| 4 [open_morph,noop] | −0.775 | 0 | +0.0332 |
| 5 [dechlor,noop] | +1.291 | 0 | 2×0.15×1.291×(−0.1429) = −0.0553 |
| 6 [fluor,shorten] | −0.775 | 1 | 0.15×(−0.775)×0.8571 + 0.15×(−0.775)×(−0.1429) = −0.0830 |
| 7 [noop,fluor] | +1.291 | 1 | 0.15×1.291×(−0.1429) + 0.15×1.291×0.8571 = +0.1383 |
| 8 [demethyl,shorten] | −0.775 | 0 | +0.0332 |
| **合计 Δz_fluorinate** | | | **+0.4648** |

✅ 与实跑逐位一致：it1 更新后 logits = `[0.1549, 0.4648, 0.1936, −0.2324, −0.3486, −0.1162, −0.1162]`（noop, fluorinate, dechlorinate, shorten_tail, demethylate, morph_to_piperidine, open_morpholine），新策略 fluorinate 0.2195 / dechlorinate 0.1674 / noop 0.161 / 其余 ≈0.10-0.12。

> 注意表中一个反直觉细节：**失败的候选也会推高 fluorinate 的 logit**（候选 1/3/4/8 各 +0.0332）——因为更新项里的 −π_j 部分与优势异号时乘积为正。这正是"概率越高的未采样动作被压得越狠"的另一面：低概率动作的 −π 项很小。能讲清这层的面试官会知道你真的算过。

### 8.3 两个实现陷阱（面试官的区分度问题）

**陷阱一：`_update` 先于 `_stat`（`grpo_trainer.py:145-146`）**——第 i 轮的 `top_edits` 快照反映的是**更新后**的策略。证据：第 1 轮 top_edits = [fluorinate, dechlorinate, noop]，若按更新前的均匀策略应是索引序前三个 [noop, fluorinate, dechlorinate]。所以"第 1 轮 fluorinate 就排第一"不是先验偏好，是**第 1 轮学习的结果**——这恰恰说明一轮更新就学到了东西。

**陷阱二：信用归"采样动作"而非"生效编辑"**——`apply_edits` 只把生效编辑写进记录（53-66 行，保证推理链诚实），但 `_update` 按**采样序列**归因（111 行 `for seq, r in zip(group, rewards)`）。两个推论：① [fluorinate, fluorinate] 的第二次抽取不生效（Cl 已被换掉）仍拿正优势；② noop 出现在两条过关链（候选 5、7）→ logit +0.1549 → **noop 挤进第 1 轮 top_edits 第三名**。RL 语义上这是对的（动作被采取了，效果属于环境动力学），但被问"noop 凭什么概率涨"必须答得出。

### 8.4 c3×c5：设计出来的权衡，机制级 anti-hacking 演示

mock 药效团含 "Cl"（+0.30），于是**脱氯满足 c3 但拉低 mock 活性**——真实的优化冲突。撰写时实算的关键活性值（mock 推理）：

| 分子 | mock 活性 | 说明 |
|---|---|---|
| Gefitinib（参考） | 0.769 | 含 Cl |
| **shorten_tail（保 Cl 缩短）** | **0.956** | ⚠️ 全场最高活性，但 c3 不过 → **reward = 0** |
| fluorinate（Cl→F） | 0.635 | c3 过（Cl 没了），保留卤素几何 |
| dechlorinate（去 Cl） | 0.633 | c3 过 |
| **shorten_tail + dechlorinate** | **0.685** | 全过候选中活性最高 = top 1 |
| fluorinate + shorten_tail | 0.458 | <0.5，c5 失败（it1 候选 6 的真实死因） |

**这张表就是 anti-reward-hacking 的实跑演示**：若奖励是"活性最大化"（连续可打分），策略会直奔 0.956 的保氯分子——化学意图（脱氯）完全落空，这就是 reward hacking；而 all_pass 程序验证直接判它 0 分，策略只能去解"脱氯且保活"的真问题，最终 top 1 落在 0.685 的 shorten+dechlor 上。**奖励定义目标，程序定义边界。**

### 8.5 轨迹三段复盘（`data/rlvr_sample_output.json` 逐轮指认）

| 阶段 | 轮次 | 通过率 | 瓶颈 | 解读 |
|---|---|---|---|---|
| 早期 | 1-4 | 0.375→0.25→0.75→0.875 | c3（累计 11 次） | 学会"必须脱氯" |
| 中期 | 5-8 | 稳定 0.875 | c3 偶发 1 次 | 策略收敛中 |
| 后期 | 9-12 | 1.0 | 无 | 组内全过 → std≈0 → 冻结 |

`analyze_trace`（167-197 行）的事实结论：前 1/3 轮均值 56% → 后 1/3 轮 100%；早期瓶颈 c3（11 次）→ 后期归零；策略收敛 **fluorinate 83% / dechlorinate 10% / open_morpholine 3%**——从均匀探索（1/7≈14%）转向"去氯且保持母核"的编辑组合，与化学意图一致。fluorinate 压倒 dechlorinate 的原因也能从 8.4 的表读出：两者都过 c3，但 fluorinate 在更多组合里保持 c5（保留卤素几何）。

### 8.6 选优与分析函数逐行

- `select_top_candidates`（155-164 行）：reward==1 过滤 → SMILES 去重 → 按 affinity helper 降序取前 5。JSON 里 top 1 = shorten_tail+dechlorinate（0.685）正是活性排序结果。
- `analyze_trace`（167-197 行）：前/后 1/3 段均通过率、`_dominant_fail` 聚合 fail_counts 找各段瓶颈、top3 编辑漂移——**全部是可复算统计量，没有一个字来自 LLM 主观判断**。

### 8.7 生产映射（规模化故事，必考）

| demo | 生产 | 同构性 |
|---|---|---|
| 7 条离散编辑 | 生成模型（LLM/扩散）在连续化学空间采样 | 动作空间替换，策略仍是"生成候选的分布" |
| 纯 Python 训练器 | TRL GRPOTrainer / verl | 组采样→程序验证→组内优势→更新，链路逐环对应 |
| 无 KL 无 clip | 加回 β·KL(π‖π_ref) + clip | 防漂移，LLM 场景必需（见 7.4） |
| 单 prompt | per-prompt 批量任务，各挂验证程序 | GRPO 原生结构 |
| mock 活性 | 真实 DL-FSG/DTFF 权重（`--weights`） | 接口同一 |

**面试追问**

- Q：第 1 轮 top_edits 里 fluorinate 第一，是不是你预设的偏好？A：不是——`_update` 先于 `_stat`，top_edits 是更新后策略；初始策略是严格均匀的，这是陷阱一。
- Q：noop 凭什么概率涨到 16%？A：陷阱二——noop 在两条过关链里被采样，按采样动作归因拿到正优势；它不产生化学效果，但 k=2 的链里相当于"单编辑候选"的实现方式。
- Q：83% 收敛到 fluorinate，会不会是过拟合单一编辑？A：结合 8.4——fluorinate 同时满足 c3 与最稳健的 c5；且 k=2 的组里 dechlorinate/open_morpholine 仍占 13%，最终选优看的是分子级结果（top 1 是 shorten+dechlor）。demo 的 G=8、k=2、12 轮是规模压缩点，生产要更大组与更长训练。
- Q：什么时候该停训？A：本实跑给了现成答案——连续多轮 std≈0（全过）即信号枯竭，第 9 轮后策略已冻结；生产上还可加通过率平台期与 KL 预算双判据。

**自测勾选**

- [ ] 独立手算 it1 的 mean/std/A（0.375 / 0.4841 / ±1.291、∓0.775）
- [ ] 独立复算 Δz_fluorinate = +0.4648 的全部 8 行贡献
- [ ] 讲清两个陷阱（更新先于统计；信用归采样动作）及各自证据
- [ ] 用 8.4 的表讲 anti-reward-hacking（0.956 诱饵 vs 0.685 真优）
- [ ] 背出轨迹三段数字（56%→100%、c3 11 次→0、83/10/3）及 JSON 位置

---

## 第 9 章 · 可验证奖励生成：LLM 做"验证程序的生成者"

> 教学目标：讲清 NL 目标 → 约束集 → 可执行代码的两步；c1-c5 逐条回指目标原文；schema 同一性论点。

### 9.1 核心论点（module docstring，`reward_codegen.py:1-19`）

**LLM 不做"结果裁判"（否则被训模型上限 = 裁判模型），只做"验证程序的生成者"**——从自然语言目标提取靶点特异性约束，渲染为可执行、可审计、可复算的 Python 验证代码；判定由程序（RDKit 类规则 + 已发表预测模型）客观完成。

### 9.2 四条关键词→约束映射（`reward_codegen.py:33-74`）

| 目标原文用词 | 正则位置 | 生成约束 |
|---|---|---|
| "保持…骨架/喹唑啉" | 46 行 | c2 `motif_keep`：保留 `N=CN=C` 母核（从参考分子取，47 行） |
| "去除氯/脱氯" | 54 行 | c3 `motif_absent`：`"Cl" not in smiles` |
| "缩短…侧链" | 60 行 | c4 `ring_count_max`：≤ 参考分子环数（61 行算出 4） |
| "保持…活性" | 68 行 | c5 `affinity_min`：预测活性 ≥ 0.5 |
| （兜底，恒有） | 42 行 | c1 `validity`：合法 SMILES |

约束类型枚举 `_KINDS`（30 行）与 helpers 能力一一对应——**枚举即生产 LLM 输出 schema 的 kind 合法值**。

### 9.3 生成物即证据（`data/generated_reward_egfr.py` 全文 24 行）

渲染（`render_verifier_code`，77-113 行）把每条 Constraint 翻译成一行判定，产物落盘：

```python
def verify(smiles, helpers):
    results = {}
    results["c1"] = helpers["check_validity"](smiles)
    results["c2"] = "N=CN=C" in smiles
    results["c3"] = "Cl" not in smiles
    results["c4"] = helpers["count_rings"](smiles) <= 4
    results["c5"] = helpers["affinity"](smiles, "egfr") >= 0.5
    return results
```

**奖励从"黑箱打分"变成"可落盘、可审计、可复算的代码"**——评审可以直接打开这个文件逐行核对奖励语义，这是 RLHF 奖励模型永远给不了的透明度。

### 9.4 Schema 同一性：mock 与生产可互换（`reward_codegen.py:116-130`）

`generate_reward_spec(task, use_llm_api=False)`：生产路径调 LLM API 按**同一 RewardSpec schema** 输出约束（121 行的 `NotImplementedError` 是显式预留接入点）；demo 路径用确定性规则模板。两条路径输出同构 → 生产替换时下游（verifiers/trainer/报告）零改动。`generated_by` 字段如实标注生成路径，写进报告 provenance。

**面试追问**

- Q：mock LLM 是不是作弊？A：两条路径同一 schema 可互换，接入点显式（116-121 行）；demo 路径为确定性复现服务——这正是"真实但可降级"规则 2 的教科书应用。
- Q：约束覆盖不了目标语义怎么办（如"改善代谢稳定性"）？A：承认这是**主要风险**（proposal 可行性简析里写明）：化学覆盖度受限于约束枚举与 helpers 能力；缓解 = 扩充约束类型库、生产 LLM 更细提取、骨架保持率/ADMET 对比/推理链抽检做后验验证。
- Q：生成的代码本身出错怎么办？A：三层防线——受限 exec（第 10 章）、helpers 白名单、代码落盘人审；且渲染是模板化的（每 kind 一行），出错面远小于自由生成。

**自测勾选**

- [ ] 给出任一 NL 目标，说出会触发哪几条约束及对应正则位置
- [ ] 默写 generated_reward_egfr.py 的 5 行判定
- [ ] 讲清 schema 同一性为什么让生产替换零成本

---

## 第 10 章 · 验证执行与安全：受限 exec、helpers 注入、二元奖励

> 教学目标：讲透 `verifiers.py` 的安全模型与 all_pass 语义；诚实划清"命名空间隔离 vs 完整沙箱"的边界。

### 10.1 受限执行（`verifiers.py:64-69`）

```python
ns: Dict = {}
exec(compile(generated_code, "<generated_reward>", "exec"),
     {"__builtins__": {}}, ns)
return ns["verify"]
```

生成的代码在**空 `__builtins__`** 的命名空间里编译执行——没有 open/eval/import/__import__，只能调用显式注入的 helpers。`compile` 的文件名标注 `<generated_reward>` 让 traceback 可溯源。

> 诚实声明（必须主动讲）：这是**命名空间隔离，不是完整沙箱**——挡不住恶意构造的资源耗尽或解释器级逃逸。demo 的威胁模型是"防意外不防恶意"（代码由可信模板生成且落盘人审）；生产需要进程级隔离（独立 worker + seccomp/资源限额/超时），奖励服务化。

### 10.2 helpers 三层注入（`verifiers.py:54-61`）

| helper | 真实路径 | 降级路径 | 行号 |
|---|---|---|---|
| `check_validity` | RDKit `MolFromSmiles` | 纯 Python 三检查 | 32-43 |
| `count_rings` | RDKit `GetRingInfo` | 环数字去重计数 | 46-51 |
| `affinity` | 真实 DTFF 权重 | MockPredictor | 54-61 → `model.load_predictor` |

**`affinity` 复用 `load_predictor`（60 行）就是双轨道闭环的代码证据**：轨道一的已发表预测模型，在轨道二里充当奖励的活性验证信号。

### 10.3 all_pass 二元奖励（`verifiers.py:81-87`）

`reward = 1.0 if not failed else 0.0`；`detail` 记录**首条失败约束**（85 行）→ 写进 `CandidateRecord.detail` → 聚合出逐轮 `fail_counts` → 轨迹分析的瓶颈迁移统计（8.5）。一条数据链从单行代码贯穿到最终叙事。

**为什么是 0/1 而不是分数**：连续打分面 = 可 hack 面（6.6）。代价是信号稀疏——由 GRPO 组内对比补偿（7.9）：同组里"过 vs 不过"的差就是学习信号，不需要中间刻度。

**面试追问**

- Q：exec 生成代码安全吗？A：三层答——命名空间隔离（空 builtins）+ helpers 白名单 + 代码落盘可审；然后主动补边界：非完整沙箱，生产需进程级隔离与资源限额。主动划边界比被问出来强。
- Q：为什么不给部分分（过 4/5 条给 0.8）？A：部分分会重新引入可优化的连续面——policy 会找"最容易过的 4 条"而放弃关键约束（比如放弃脱氯）；all_pass 表达的是"约束是且的关系，不是加权和"。
- Q：首条失败记录有什么用？A：瓶颈约束定位的数据源——没有它就没有 8.5 的"c3 11 次→0"迁移分析。

**自测勾选**

- [ ] 讲清 exec 三行代码每一行的作用
- [ ] 背出 helpers 三层及其降级路径
- [ ] 讲清 0/1 奖励的取舍与补偿机制

---

## 第 11 章 · 端到端叙事：闭环、分工判断与论文对齐

> 教学目标：把散点串成 3 分钟电梯陈述；两个工程判断脱稿；能力边界变话术库。

### 11.1 三分钟电梯陈述（背这个）

"我做了一个药物研发'筛选→优化'闭环的可验证智能体。筛选轨道用我已发表的 DL-FSG/MambaDTI 模型做活性预测，配 LangGraph 工作流和置信度门控——低置信显式拒识。优化轨道是核心：LLM 把自然语言优化目标翻译成**可执行的验证程序**，然后在 GRPO 下做强化学习——组内采样、程序验证给 0/1 奖励、组内相对优势更新，全部约束通过才得分，机制上杜绝 reward hacking。关键闭环是：我已发表的预测模型同时是奖励里的活性验证信号——科研成果直接进了奖励函数。实跑 12 轮，通过率 38%→100%，策略收敛到符合化学意图的编辑组合，全程可复算、可审计。这套'验证门 + 执行轨迹'的设计和贵组 BohrClaw/SciMaster 的 interpret–invoke–verify 范式是同一个语言。"

### 11.2 工程判断一：微调 vs 编排的分工（README 四.7）

**单次预测用微调保障（沉淀为权重），多步"生成→验证→再生成"用工作流编排（属于 harness 层）**。分子活性预测是单一操作，值得训练专门模型；而优化循环跨上下游、需要工具与验证协同，是编排层的职责，奖励信号经 GRPO 回流改进生成策略。框架负责上下文与流程，微调负责把验证信号固化进模型行为。

### 11.3 工程判断二：与 arXiv:2512.20469（Bohrium+SciMaster）词汇对齐

| 本 demo | SciMaster 概念 | 代码证据 |
|---|---|---|
| 置信度门控 / 程序验证 | validation gates（验证门） | `tools.py:110-127`、`verifiers.py:81-87` |
| 逐轮统计 + CandidateRecord | execution traces（执行轨迹） | `rlvr_schemas.py:66-83` |
| 理解目标 → 调用工具 → 程序验证 | interpret–invoke–verify | `parse_task → tools → verify` 全链 |
| 轨迹事实指标回流策展推理数据 | 飞轮 / offline refinement | `analyze_trace`（167-197）+ README 七 |

面试被问"你从那篇推荐阅读里拿走了什么"：就答这张表 + 一句"我的 demo 是它的最小可运行实例"。

### 11.4 能力边界话术库（README 五，每条 = 限制 + 生产接入点）

1. mock 权重演示 → `--weights` 按靶点加载真实 checkpoint；2. mock LLM 提取约束 → LLM API 同一 schema（`reward_codegen.py:116-121`）；3. 离散编辑小规模 → 生成模型连续采样 + TRL/verl；4. 训练集外新靶点 → 置信度门控显式拒识 + 补充数据微调；5. 文献检索占位 → Semantic Scholar/内部库 + Uni-Parser；6. 不含 ADMET 全流程与合成路线规划 → 聚焦"活性预测+可解释性+可验证优化"，对接 Bohrium 分子性质计算。**每条限制的收尾句都一样**："这是有意取舍——优先保证每条输出可验证，再扩能力面。"

### 11.5 与追光计划方向的咬合

主打**方向 4（智能体赋能科学发现）**：可执行、可验证的 agent workflow 正是 BohrClaw 的语言；同时挂**方向 2（AI4S 基础模型）**的"可控、可评估、可迭代的生成模型与优化框架"（proposal 主线就是这句话的实现），并向**方向 5（AI4S Infra）**的后训练/RL 基建延展（GRPO 生产化）。

**面试追问**

- Q：你的 demo 和 BohrClaw/SciMaster 什么关系？A：最小可运行实例 + 词汇对齐表（11.3）；我的置信度门控=验证门、轨迹统计=执行轨迹、奖励程序=invoke 后的 verify。
- Q：什么时候微调、什么时候编排？A：11.2 一句话版 + 例子。
- Q：demo 最大的三个局限？A：从 11.4 任选三条 + 各自接入点（推荐讲：mock 活性、离散动作空间、约束化学覆盖度）。
- Q：追光计划里想把它做成什么样？A：README 七的三步：验证程序生产化（接 Bohrium 分子性质计算形成 agent-ready 验证套件）→ 优化器规模化（TRL/verl + 连续采样）→ 推理链策展规模化（事实指标筛轨迹做 SFT 数据，对齐飞轮）。

**自测勾选**

- [ ] 流畅背出 11.1 三分钟版
- [ ] 默写 11.3 对齐表
- [ ] 对任意一条能力边界说出"限制 + 生产接入点 + 取舍逻辑"

---

## 第 12 章 · 自测与模拟走查

### 12.1 总自测清单（不看资料能讲清才打勾）

**GRPO（8 条，灵魂考点）**

- [ ] G1 默写优势公式 A_i=(r_i−mean)/(std+ε) 并指出代码行号（`grpo_trainer.py:105-112`）
- [ ] G2 白板推导 ∇logπ = onehot − probs（7.5）
- [ ] G3 手算 it1 更新：0.375/0.4841/±1.291/∓0.775 → Δz_fluor = +0.4648（8.2）
- [ ] G4 讲清 std≈0 两种情形 + 代码处理（108-109）+ 实跑证据（it9-12 冻结）
- [ ] G5 讲清 /k_edits 的假设与改进方向（7.5）
- [ ] G6 讲清除 std 的动机与争议（7.7）
- [ ] G7 讲清无 critic 的三条代价（7.8）
- [ ] G8 用活性表讲 c3×c5 权衡与 anti-hacking（0.956 诱饵 vs 0.685 真优，8.4）

**架构与工程（9 条）**

- [ ] A1 默画双轨道图 + 交接点（`verifiers.py:60`）
- [ ] A2 默画筛选状态图 + 条件边与 retry 上限（`agent_graph.py:67-71`）
- [ ] A3 手算置信度 0.904 与 0.591（4.3）
- [ ] A4 讲清 MockPredictor 公式并手算 Erlotinib 0.808（3.4）
- [ ] A5 讲清 GSSM 的 δ 设计与 Mamba 的对应（3.2）
- [ ] A6 讲清两个实现陷阱（`_update`先于`_stat`；信用归采样动作，8.3）
- [ ] A7 复述「真实但可降级」四规则 + 每个降级点位置（0.4）
- [ ] A8 讲清空 `__builtins__` 的保护范围与边界（10.1）
- [ ] A9 讲清 parse_task no-op 与 report 恒等 lambda 的理由（5.2、5.3）

**叙事与判断（6 条）**

- [ ] N1 三分钟电梯陈述（11.1）
- [ ] N2 微调 vs 编排分工（11.2）
- [ ] N3 SciMaster 对齐表（11.3）
- [ ] N4 三个最大局限 + 接入点（11.4）
- [ ] N5 rationale 过度声明瑕疵 + 修法（4.2 蓝军发现）
- [ ] N6 死循环反例 + 教训（0.4、5.3）

### 12.2 现场走查动线（面试官说"带我过一遍代码"时的 10 步）

| 步 | 打开 | 30 秒说辞 | 主动深挖点 | 最可能被打断的问题 |
|---|---|---|---|---|
| 1 | `demo/dp_technology_ai4s/README.md` | 定位与双轨道价值 | 价值主张三条各有代码证据 | "哪些是真的哪些 mock？"→ provenance |
| 2 | `proposal.md` | ≤500 字的目标/价值/可行性 | 主线 = "可控可评估可迭代"的实现 | "风险是什么？"→ 化学覆盖度 |
| 3 | `run_demo.py` | 入口组装 + 降级切换 | ImportError 才降级，API 变更会显式报错 | "为什么不 catch 更宽？"→ 诚实设计 |
| 4 | `agent_graph.py` | 状态图与条件边 | retry 预算语义；死循环反例 | "为什么用 LangGraph？"→ 5.4 表 |
| 5 | `tools.py` | 置信度门控手算 0.904 | rationale 瑕疵（蓝军发现） | "系数哪来的？"→ 校准集答案 |
| 6 | `model.py` | GSSM 两步融合 + mock 数学 | δ 双模态计算；手算 0.808 | "mock 露馅吗？"→ 从不假装真实 |
| 7 | `reward_codegen.py` | LLM 生成者非裁判 | c1-c5 回指 NL 原文 | "约束覆盖不了怎么办？"→ 9.4 |
| 8 | `data/generated_reward_egfr.py` | **奖励本体，落盘可审** | 24 行全文可逐行讲 | "换 LLM 生成会怎样？"→ schema 同一 |
| 9 | `verifiers.py` + `grpo_trainer.py` | 沙箱/二元奖励/GRPO 数学落点 | 两个实现陷阱 | "推一下 ∇logπ"→ 白板 |
| 10 | `data/rlvr_sample_output.json` | 三组数收尾：38%→100%、c3 11→0、83/10/3 | std≈0 冻结证据 | "下一步？"→ README 七 |

### 12.3 数字速记卡

| 数字 | 含义 | 出处 |
|---|---|---|
| 0.808 / 0.769 | Erlotinib / Gefitinib 结合概率（mock 推理） | `sample_output.json` |
| 0.904 | 筛选置信度 = 0.5×0.808+0.3+0.2 | 同上 + `tools.py:120` |
| 0.591 | 未知靶点置信度（<0.6 拒识） | 本教程 4.3 实跑 |
| 0.375 → 1.0 | GRPO 第 1 轮 → 第 9-12 轮通过率 | `rlvr_sample_output.json` |
| 0.4841 | it1 组内奖励 std | 8.2 实算 |
| +1.291 / −0.775 | it1 优势两值 | 8.2 实算 |
| +0.4648 | it1 fluorinate logit 增量 | 8.2 实算 |
| c3 ×11 → 0 | 瓶颈约束迁移 | `rlvr_sample_output.json` |
| 83% / 10% / 3% | 终策略 fluorinate/dechlorinate/open_morpholine | 同上 `policy_final` |
| 0.956 vs 0.685 | reward hacking 诱饵 vs 真优候选活性（mock 推理） | 8.4 实算 |
| 12 / 8 / 2 / 0.3 / 42 | 迭代/组大小/每链编辑/lr/seed | `optimization_task.json` |
| 0.991 | DL-FSG DUD-E 102 靶点 AUC（**真实论文**） | ICBBB 2026 |

### 12.4 复算命令（任何数字存疑时重跑）

```bash
source /d/Software/anaconda3/etc/profile.d/conda.sh && conda activate job
cd demo/dp_technology_ai4s/code
python run_demo.py --target egfr --molecules ../data/sample_molecules.csv \
    --goal "筛选 EGFR 潜在抑制剂"          # 对照 ../data/sample_output.json
python run_rlvr_demo.py --task ../data/optimization_task.json \
    --out /tmp/r.json --code-out /tmp/g.py  # 对照 ../data/rlvr_sample_output.json
python run_demo.py --target egfrxxx --molecules ../data/sample_molecules.csv  # 未知靶点拒识
python run_demo.py --target egfr --molecules ../data/sample_molecules.csv --threshold 0.95  # 强制拒识
```

---

## 附录 A · GRPO 手算练习册

> 用法：先遮答案做题，再对答案。全部答案可由 seed=42 重跑验证（12.4 命令）。

### A.0 公式卡（默写模板）

```
策略:        π_j = softmax(z)_j = e^{z_j} / Σ_m e^{z_m}
组采样:      每个 prompt 采 G 个候选，每个候选 = k 次 iid 抽取
优势:        A_i = (r_i − mean(r)) / (std(r) + ε)        [grpo_trainer.py:105-112]
闭式梯度:    ∂log π_e/∂z_j = 1[e=j] − π_j                 [7.5 推导]
更新:        Δz_j += lr · A_i · (1[e=j] − π_j) / k_edits  [grpo_trainer.py:113-116]
退化:        std < 1e-8 → 跳过更新                        [grpo_trainer.py:108-109]
```

### A.1 练习一：it1 复算（热身）

**题**：已知第 1 轮 8 个候选的奖励为 [0,1,0,0,1,0,1,0]（对应 8.2 的表）。求 mean、var、std、A_pass、A_fail，并验证组内优势加权和为 0。

<details><summary>答案</summary>

```
mean = 3/8 = 0.375
var  = [3×(1−0.375)² + 5×(0−0.375)²]/8 = [3×0.390625 + 5×0.140625]/8 = 0.234375
std  = √0.234375 ≈ 0.4841
A_pass = 0.625/0.4841 ≈ +1.291 ; A_fail = −0.375/0.4841 ≈ −0.775
加权和：3×1.291 + 5×(−0.775) = 3.873 − 3.873 = 0 ✅
```
</details>

### A.2 练习二：it2 独立手算（进阶）

**题**：it1 更新后策略为 [noop 0.161, fluorinate 0.2195, dechlorinate 0.1674, shorten_tail 0.1093, demethylate 0.0973, morph_to_piperidine 0.1228, open_morpholine 0.1228]。第 2 轮真实采样组与奖励：

| # | 采样序列 | 奖励 | 失败 |
|---|---|---|---|
| 1 | fluorinate, shorten_tail | 0 | c5 |
| 2 | morph_to_piperidine, noop | 0 | c3 |
| 3 | morph_to_piperidine, demethylate | 0 | c3 |
| 4 | fluorinate, noop | **1** | — |
| 5 | open_morpholine, fluorinate | **1** | — |
| 6 | noop, noop | 0 | c3 |
| 7 | morph_to_piperidine, shorten_tail | 0 | c3 |
| 8 | morph_to_piperidine, demethylate | 0 | c3 |

求：① mean/std/A 两值（提示：结果是漂亮闭式）；② fluorinate 的 Δz（用 π_fluor = 0.2195）；③ 更新后 z_fluorinate（it1 后 = 0.4648）。

<details><summary>答案</summary>

```
① 2 过 6 败：mean = 0.25, var = 0.1875, std = √0.1875 ≈ 0.4330
   A_pass = 0.75/0.4330 = √3 ≈ +1.732 ; A_fail = −0.25/0.4330 = −1/√3 ≈ −0.577
② fluorinate 被采 3 次（候选 1/4/5），其余 13 次抽取贡献 −π 项：
   fluor 项：0.15×0.7805×(−0.577) + 2×0.15×0.7805×1.732 = −0.0676 + 0.4057 = +0.3381
   −π 项：  0.15×(−0.2195)×[11×(−0.577) + 2×1.732] = 0.15×(−0.2195)×(−2.883) = +0.0949
   Δz_fluorinate ≈ +0.433
③ z = 0.4648 + 0.433 ≈ 0.898
✅ 实跑 it2 后 logits = [0.1549, 0.8978, 0.1936, −0.4056, −0.5218, −0.4626, 0.1436]——一致
```
</details>

### A.3 练习三：构造退化情形（综合）

**题**：① 构造两组奖励使 std < 1e-8，说明代码行为与数学含义；② 本实跑哪几轮真实触发了该分支？证据是什么？③ 若长期"全错"触发该分支，给出三条工程对策。

<details><summary>答案</summary>

```
① [1,1,1,1,1,1,1,1]（全过：都会了，无优劣可比）或 [0,0,0,0,0,0,0,0]（全错：无正样本可学）
   → std ≈ 0 → `grpo_trainer.py:108-109` 跳过更新，策略不变。
② 第 9-12 轮真实触发：rlvr_sample_output.json 中 pass_rate 连续 1.0、fail_counts 为 {}、
   top_edits 自第 3 轮起不变（策略冻结的旁证）。
③ 全错长期触发时的对策：奖励 shaping（部分约束给中间信号，或课程式先松后紧）；
   增大 G 提高采到正样本概率；改进动作先验（用 SFT/约束解码把策略初值拉到可行域附近）。
```
</details>

---

> 教程结束。下一步：聊天内的 GRPO 互动讲解与复述检验（teach-back），然后 `/interview` 生成的面试备战包会引用本教程各章的追问框与走查动线。
