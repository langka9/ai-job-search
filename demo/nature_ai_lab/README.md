# UrbanRestore —— 城市街景图像修复/生成对比 · Demo 说明

> 申请人：柯熔基 ｜ 目标方向：Nature AI Lab 远程研究助理（Urban AI / Computer Vision）
> 本 Demo 聚焦图像修复/生成这一核心能力，展示申请人一作论文方法在城市街景上的迁移效果。

---

## 一、任务目标、定位与价值

UrbanRestore 以城市街景图像修复为载体，将申请人一作图像修复/生成论文（IEEE TVCG、KBS、TCSVT 在审等）的能力迁移至城市视觉场景：

- **图像修复/生成**：输入退化/掩码街景图像，经申请人方法（ShiftFlow 频域 Normalizing Flow）修复，输出高质量重建图像；
- **基线对比**：与 CoPaint（CVPR 2019 基线）在相同场景下对比 PSNR/SSIM；
- **量化报告**：输出 JSON + Markdown 结构化报告，标明证据来源与运行模式。

核心价值主张：

1. **迁移验证**：建筑立面、路面、植被等城市纹理的结构化局部缺失模式，与历史档案文字修复（TRDM）、可控人脸修复（SegPainter）的技术路线同构——申请人的生成模型积累可直接迁移到城市街景修复；
2. **结果可量化**：基于 ShiftFlow 论文 checkpoint 在巴黎 StreetView 场景上的真实运行结果，Ours 相比 CoPaint 提升 **PSNR +7.25 dB、SSIM +0.072**；
3. **真实但可降级**：随包附带论文结果图与预计算指标，零依赖一键复现；安装 PyTorch 并提供 `--weights` 可切换真实推理。

## 二、已完成的核心能力

### 1. 场景定义与输入解析
将场景标识（如 `paris_street_001326`）解析为结构化 `SceneSpec`，包含地点、方法、图像路径与预计算指标，降低意图漂移。

### 2. 修复结果对比

| 方法 | PSNR (dB) | SSIM | 说明 |
|---|---|---|---|
| Ours — ShiftFlow (TCSVT 在审) | 35.42 | 0.953 | 申请人一作方法，频域 Normalizing Flow |
| Baseline — CoPaint (CVPR 2019) | 28.17 | 0.881 | 公开对比基线 |
| **提升** | **+7.25** | **+0.072** | 同场景 Paris StreetView 001326 |

### 3. 真实-but-可降级模式
- **真实模式**：PyTorch 可用且提供 `--weights` 时，可加载真实 checkpoint 对输入图像推理；
- **降级模式**：无第三方依赖时，使用随包附带的论文结果图与预计算指标，保证流程可一键复现。

### 4. 结构化报告
JSON + Markdown 双格式输出，每条结论携带证据溯源（provenance），报告可审阅、可复算。

## 三、Demo 输出示例

运行批量模式：

```bash
cd demo/nature_ai_lab/code
python run_demo.py --batch --out ../data/sample_output.json
```

输出示例（节选，完整见 `data/sample_output.json`）：

```json
{
  "pipeline": "UrbanRestore",
  "version": "1.0.0",
  "scenes": [
    {
      "scene_id": "paris_street_001326",
      "location": "Paris StreetView",
      "ours": {
        "method": "ShiftFlow (IEEE TCSVT 在审) 频域 Normalizing Flow 修复",
        "psnr_db": 35.42,
        "ssim": 0.953
      },
      "baseline": {
        "method": "CoPaint (CVPR 2019 基线)",
        "psnr_db": 28.17,
        "ssim": 0.881
      },
      "delta_psnr": 7.25,
      "delta_ssim": 0.072
    }
  ]
}
```

## 四、核心原理

### 1. ShiftFlow —— 频域 Normalizing Flow 图像修复
在频域空间建模图像结构，对结构化纹理与局部缺失的修复效果突出；巴黎街景的建筑立面、道路、植被等规则纹理与该模型假设高度契合。

### 2. 与申请人其他工作的关联
- **TRDM（KBS 2025）**：残差扩散模型，将退化图像作为条件在残差空间执行扩散；
- **SegPainter（IEEE TVCG 2026）**：Mamba/SSM 语义引导可控修复，适合高分辨率街景；
- **ShiftFlow（TCSVT 在审）**：本 Demo 直接复用的方法内核。

### 3. 工程判断
单次预测用微调/模型权重保障，多步流程用管线编排——图像修复是单一生成任务，适合沉淀为模型权重；对比、评估、报告属于编排层职责。

## 五、当前 Baseline 的能力边界

- 当前内置场景为巴黎 StreetView 001326，更多场景可通过扩展 `pipeline.py` 中的 `SCENES` 添加；
- 零依赖模式使用预计算指标；真实推理需安装 PyTorch 并提供权重路径；
- 不承担完整的城市规划决策支持，聚焦「图像修复/生成 + 量化对比 + 可审计报告」。

## 六、下一步可演进方向

- 扩展至 Places2 / Cityscapes 更多城市场景，构建小批量 benchmark；
- 接入 TRDM、SegPainter、ShiftFlow 真实权重，形成多方法对比矩阵；
- 将修复结果 + 量化指标作为 LLM / Agent 工作流输入，生成城市环境质量自然语言诊断；
- 结合 LangGraph 多智能体经验，构建「修复 Agent → 评估 Agent → 报告 Agent」协同管线。

---

## 附：目录结构与运行方式

```
demo/nature_ai_lab/
├── proposal.md              # 项目提议（≤500 字）
├── README.md                # 本说明文档
├── code/
│   ├── schemas.py           # 结构化数据定义
│   ├── models.py            # ShiftFlow 修复器（真实/降级双模式）
│   ├── pipeline.py          # 场景加载 → 修复 → 对比 → 报告
│   ├── report.py            # 报告生成
│   └── run_demo.py          # 运行入口（无第三方依赖）
├── data/
│   └── sample_output.json   # 批量运行示例输出
└── images/                  # 关键结果可视化
    ├── urbanrestore_paris_masked.png    # 退化/掩码输入
    ├── urbanrestore_paris_truth.png     # 真值图像
    ├── urbanrestore_paris_ours.png      # 申请人方法结果
    ├── urbanrestore_paris_baseline.png  # CoPaint 基线结果
    └── segpainter_architecture.png      # SegPainter 架构图
```

运行（默认零依赖）：

```bash
cd demo/nature_ai_lab/code

# 单场景
python run_demo.py --scene paris_street_001326

# 批量模式
python run_demo.py --batch --out ../data/sample_output.json
```

加载真实权重需 `pip install torch` 并指定 `--weights`。
