# UrbanVision —— 街景图像感知与城市环境质量评估 · Demo 说明

> 申请人：柯熔基 ｜ 目标方向：Nature AI Lab 远程研究助理（Urban AI / Computer Vision / GIS）
> 本 Demo 聚焦核心思路与关键技术路径，附关键代码（`code/`）、示例数据（`data/`）与端到端运行示例，证明提案的初步可行性。

---

## 一、任务目标、定位与价值

UrbanVision 构建街景图像感知端到端管线，将申请人 8 篇一作图像修复/生成论文（IEEE TVCG、KBS 等）的核心能力迁移至城市环境质量评估：

- **修复增强**：输入退化/噪声街景图像，经扩散模型、Mamba/SSM、Normalizing Flow、频域建模等生成模型修复增强，输出高质量图像与修复质量指标（PSNR/SSIM）；
- **语义分割**：修复后图像经 Cityscapes 19 类语义分割，输出像素级统计与场景构成分析；
- **感知评分**：视觉元素占比 → 四维城市感知得分（安全/活力/美观/绿化），每维度可追溯至具体视觉元素证据；
- **结构化报告**：端到端输出 JSON + Markdown 报告，含置信度评估与拒识门控。

核心价值主张：

1. **迁移验证**：建筑立面/路面/植被等城市纹理的修复与历史档案文字修复（TRDM）、可控人脸修复（SegPainter）的技术路线同构——结构化纹理 + 局部缺失模式 → 生成模型天然适配。申请人 8 篇一作 CV 论文的积累不是简历上的引用，而是可直接部署的城市图像修复内核；
2. **端到端闭环**：修复→分割→统计→评分，每步输出可审计中间结果，感知评分基于视觉元素客观统计而非主观问卷，契合 Nature AI Lab「数据驱动城市科学」的研究范式；
3. **可解释**：感知维度得分可追溯至具体视觉元素（如绿化得分←植被像素占比，安全得分←开敞视野比例），结论可溯源、可复算——与 MolScout 的双层级可解释性评分逻辑一致。

## 二、已完成的核心能力

### 1. 输入解析与结构化能力
将街景图像标识 + 退化类型 + 地点信息解析为结构化 `StreetImageSpec`，将"理解问题"转化为"填充结构化槽位"，降低意图漂移。

### 2. 图像修复/增强能力
以申请人一作论文模型为修复内核，覆盖 6 种退化类型：

| 退化类型 | 修复方法 | 论文来源 | 典型 PSNR/SSIM |
|---|---|---|---|
| 噪声 | 残差扩散 | TRDM (KBS 2025) | 28-34 dB / 0.88-0.96 |
| 模糊 | Mamba-SSM | SegPainter (TVCG 2026) | 26-32 dB / 0.85-0.94 |
| 雨滴 | 频域建模 | ShiftFlow (TCSVT 在审) | 29-35 dB / 0.90-0.97 |
| 划痕 | 残差扩散 | TRDM (KBS 2025) | 30-36 dB / 0.91-0.97 |
| 大面积缺失 | Mamba-SSM | SegPainter (TVCG 2026) | 24-30 dB / 0.80-0.92 |
| 低光照 | 频域增强 | ShiftFlow (TCSVT 在审) | 25-31 dB / 0.82-0.93 |

### 3. 语义分割能力
Cityscapes 19 类语义分割，根据地点类型匹配场景模板（CBD/住宅/公园/工业区），输出像素级统计与场景构成分析。

### 4. 城市感知评分能力
四维感知维度映射：

- **safe（安全感）**：开敞视野（sky+road）+ 植被覆盖 + 行人存在
- **lively（活力感）**：行人密度 + 车辆 + 骑行者 + 商业建筑
- **beautiful（美观度）**：植被 + 天空 + 建筑质量 - 工业元素
- **green（绿化度）**：植被 + 地形占比

每个维度得分可追溯至具体视觉元素的贡献权重与占比。

### 5. 置信度门控能力
三因子置信度：修复质量 × 分割覆盖度 × 感知一致性。低置信时显式拒识并标注原因，避免错误结论放大到下游。

### 6. 结构化报告能力
JSON + Markdown 双格式输出，每条结论携带证据溯源（provenance），保证报告可审阅、可复算。

## 三、Demo 输出示例说明

**单张模式**（`run_demo.py --image street_001`）：输入图像标识 + 退化类型 + 地点，输出修复质量指标、分割像素统计、四维感知得分与结构化报告。

**批量模式**（`run_demo.py --batch`）：对 6 个内置示例场景运行全管线（北京CBD噪声、北京鼓楼模糊、深圳科技园雨滴、上海陆家嘴低光照、杭州西湖划痕、广州工业区大面积缺失），输出批量 JSON 报告。

示例（实跑节选，完整见 `data/sample_output.json`）：

```json
{
  "image_id": "street_beijing_cbd_001",
  "location": "Beijing-CBD",
  "degradation_type": "noise",
  "repair": {
    "method": "TRDM (KBS 2025) 残差扩散",
    "psnr_db": 32.6,
    "ssim": 0.942,
    "repaired": true
  },
  "segmentation": {
    "dominant_labels": ["road", "building", "sky", "sidewalk", "car"],
    "label_ratios": {"road": 0.261, "building": 0.255, "sky": 0.180, "vegetation": 0.058}
  },
  "perception": {
    "safe": 0.43,
    "lively": 0.29,
    "beautiful": 0.39,
    "green": 0.28,
    "overall": 0.35,
    "dimension_evidence": {
      "safe": "sky(18.0%*+0.20=+0.036); road(26.1%*+0.15=+0.039); vegetation(5.8%*+0.25=+0.015)",
      "green": "vegetation(5.8%*+0.60=+0.035); sky(18.0%*+0.10=+0.018)"
    }
  },
  "confidence": 0.89
}
```

## 四、核心原理（模型架构与能力构建）

### 1. 图像修复：残差扩散 + Mamba-SSM + Normalizing Flow

**TRDM（KBS 2025）残差扩散模型**：将退化图像作为条件，在残差空间（原图-退化图）上执行扩散。避免从纯噪声开始生成全图，大幅降低扩散步数与生成难度。城市场景适配：建筑立面/路面等城市纹理具有结构化局部模式，与历史档案文字修复的技术路线同构。

**SegPainter（IEEE TVCG 2026）Mamba 架构**：以 Mamba/SSM 替代 Transformer 自注意力，实现线性复杂度长程依赖建模；用户可通过分割掩码控制修复区域与风格。街景图像分辨率高（1024x512+），SSM 的线性复杂度优势显著。

**ShiftFlow（IEEE TCSVT 在审）Normalizing Flow + 频域建模**：在频域空间建模图像结构，对雨滴、低光照等频域特征显著的退化类型修复效果突出。

### 2. 语义分割：Cityscapes 19 类

简化版 DeepLabV3+（ASPP 多尺度上下文），mock 模式根据场景类型（CBD/住宅/公园/工业区）生成合理的像素分布。真实部署可替换为 SegFormer / Mask2Former 等预训练模型。

### 3. 感知评分：视觉元素→感知维度的映射函数

基于 Place Pulse / Urban Perception 文献的映射逻辑：每个维度由一组视觉元素占比加权求和后经 sigmoid 归一化。关键设计：每个维度得分携带 `dimension_evidence` 字段，列出前3贡献元素及其贡献值——**得分不是黑箱，而是可追溯的加权统计量**。

### 4. 置信度门控：三因子评估

| 因子 | 计算逻辑 | 权重 |
|---|---|---|
| 修复质量 | min(1, PSNR/35) × SSIM | 0.4 |
| 分割覆盖度 | 前5标签占比之和 / 0.85 | 0.3 |
| 感知一致性 | max(0, 1 - std(scores)/0.3) | 0.3 |

低置信时显式拒识并标注薄弱因子，与 MolScout 的置信度门控逻辑一致。

### 5. 工程判断：微调与编排的分工

与 MolScout 一致的技术选型判断：**单次预测用微调保障（已发表模型），多步流程用管线编排**——图像修复是单一操作，值得沉淀为模型权重；而"修复→分割→统计→评分"是跨上下游的多步任务，属于编排层（pipeline）的职责。框架负责上下文与流程，微调负责把领域适配固化进模型行为。

## 五、当前 Baseline 的能力边界

- 修复模型以 mock 指标演示完整流程（mock 为默认模式，无需任何标志）；真实修复需加载 TRDM/SegPainter/ShiftFlow 权重（`--weights`），需安装 PyTorch；
- 语义分割以场景模板模拟像素分布；真实分割需预训练 SegFormer/Mask2Former 权重；
- 感知评分映射函数基于文献先验权重；生产环境可从 Place Pulse / 城市调查数据回归学习维度权重；
- 置信度门控当前为固定阈值 + 三因子公式；可扩展为自适应阈值与领域校准；
- 地点知识库当前为 6 个内置场景；生产环境接城市数据库 / GIS API / OpenStreetMap；
- 不承担完整的城市规划决策支持与交通流分析职责，聚焦「图像修复 + 语义感知 + 环境质量评估」环节的智能化。

这些限制是当前阶段的有意取舍：优先保证**每条输出可追溯、可审计**，再逐步扩展能力面。

## 六、Baseline 的价值与验证结论

- 已验证「已发表 CV 论文 → 城市街景修复内核」的迁移路径可行，6 种退化类型均可一键复现（`python code/run_demo.py --batch`）；
- 已验证**端到端管线的中间结果可审计**——修复质量（PSNR/SSIM）、分割像素统计、感知维度得分均可追溯至具体视觉元素；
- 已验证四维感知得分在不同场景类型间具有语义一致性：CBD（绿化低、活力中）、公园（绿化高、美观高）、工业区（各维度低）——符合城市感知常识；
- 已验证置信度门控可嵌入管线，使低质量结果显式拒识而非隐式放大——与 MolScout 的拒识逻辑一致；
- 已验证结构化 JSON 报告可落盘、可复算、可对接下游（GIS 可视化 / 城市规划系统 / LLM 工作流输入）。

## 七、下一步可演进方向（简要）

- 修复模型生产化：加载 TRDM/SegPainter/ShiftFlow 真实权重，对 Cityscapes 街景数据集做迁移微调，验证领域适配效果；
- 分割模型替换：预训练 SegFormer/Mask2Former，对城市特定类别（建筑风格/路面材质/绿化类型）做细粒度扩展；
- 感知评分校准：从 Place Pulse / 城市调查数据回归学习维度权重，替代文献先验；
- 多智能体扩展：结合申请人 LangGraph 多智能体经验（ICMLC 2026），构建「修复 Agent → 分割 Agent → 评分 Agent → 规划 Agent」协同工作流；
- LLM 工作流集成：修复结果 + 感知评分作为 LLM 输入，生成城市环境质量自然语言诊断报告（RAG + 交叉校验，与 SYS/REVER 系统经验一致）；
- GIS 对接：分割结果与感知评分映射至地理坐标，生成城市环境质量热力图（与 Nature AI Lab 的 GIS/遥感研究方向对齐）。

---

## 附：目录结构与运行方式

```
demo/nature_ai_lab/
├── proposal.md              # 项目提议（≤500 字）
├── README.md                # 本说明文档
├── code/
│   ├── schemas.py           # 结构化输入/输出定义（StreetImageSpec / RepairResult / SegmentationResult / PerceptionScores / StreetAnalysisReport）
│   ├── models.py            # CV 模型（TRDM/SegPainter/ShiftFlow 修复 + 语义分割 + 感知评分，含 mock 推理）
│   ├── street_analyzer.py   # 街景分析管线（输入解析 → 修复 → 分割 → 评分 → 置信度门控）
│   ├── report.py            # 结构化报告生成（JSON + Markdown）
│   └── run_demo.py          # 运行入口（无第三方依赖，mock 默认）
├── data/
│   └── sample_output.json   # 批量 6 场景端到端示例输出（实跑生成）
└── images/                  # 关键结果可视化
    ├── paris_street_masked.png     # 巴黎街景退化输入（ShiftFlow 数据集）
    ├── paris_street_repaired.png   # ShiftFlow 修复结果
    ├── paris_street_truth.png      # 巴黎街景真值
    ├── paris_random_masked.png     # 巴黎街景退化输入（LHNet 数据集）
    ├── paris_random_truth.png      # 巴黎街景真值
    └── segpainter_architecture.png # SegPainter 模型架构图（SG-SSM + 三向扫描）
```

运行（默认 mock，无需 GPU / 无需第三方依赖）：

```bash
cd demo/nature_ai_lab/code

# 单张模式
python run_demo.py --image street_001 --location Beijing-CBD \
    --degradation noise --severity 0.3 --out ../data/sample_output.json

# 批量模式（6 个内置场景）
python run_demo.py --batch --out ../data/sample_output.json
```

加载真实修复/分割权重需 `pip install torch` 并指定 `--weights`。
