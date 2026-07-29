# 2026-07-29: TwoNewCV 问题修复（Index Tech 表述 + 软链接 + UrbanRestore Demo）

## Task/Requirement

在 `TwoNewCV.md` 已完成 HKUST 特殊教育 + Nature AI Lab RA 双岗位 4 份简历的基础上，`TwoNewCV_Problem.md` 要求：

1. 去除两份岗位中英文简历及个人主页中指数科技项目过于直白的实现细节（`参数→JSON、连接关系→Mermaid`、`小库 Prompt 注入 / 大库 RAG 检索`）。
2. HKUST 中文简历修复「求职意向」文本重叠问题。
3. Nature AI Lab RA 中文简历调整技能描述，去掉「量化分析」及具体模型罗列，使用统一精简表述。
4. 两个岗位的英文简历将个人主页从隐藏超链接改为显式 URL。
5. 把 `demo/nature_ai_lab` 从「街景感知管线」重做为「UrbanRestore」图像修复/生成对比 Demo，使用城市相关图片并展示申请人方法的好结果。
6. 在 `CLAUDE.md` 中加入两条规则：Index Tech 表述约束、CV 子目录 `assets`/`fonts` 必须使用软链接。
7. 将现有 `cv/{job}/assets` 和 `fonts` 从复制目录改为软链接。
8. 用更新后的 `CLAUDE.md` 覆盖 `AGENTS.md`。

## Files Changed

- 修改：
  - `cv/nature_ai_lab_ra/main.tex`
  - `cv/nature_ai_lab_ra/main_en.tex`
  - `cv/hkust_special_education/main.tex`
  - `cv/hkust_special_education/main_en.tex`
  - `documents/homepage/index.html`（经历描述 + UrbanRestore 代表项目卡片）
  - `CLAUDE.md`
  - `AGENTS.md`（由 CLAUDE.md 覆盖）
- 重写：
  - `demo/nature_ai_lab/proposal.md`
  - `demo/nature_ai_lab/README.md`
  - `demo/nature_ai_lab/code/schemas.py`
  - `demo/nature_ai_lab/code/models.py`
  - `demo/nature_ai_lab/code/pipeline.py`（新增，替代 `street_analyzer.py`）
  - `demo/nature_ai_lab/code/report.py`
  - `demo/nature_ai_lab/code/run_demo.py`
  - `demo/nature_ai_lab/data/sample_output.json`
- 删除：
  - `demo/nature_ai_lab/code/street_analyzer.py`
  - `demo/nature_ai_lab/images/paris_street_*.png`
  - `demo/nature_ai_lab/images/paris_random_*.png`
  - `documents/homepage/assets/urbanvision-*.png`
- 新增：
  - `demo/nature_ai_lab/images/urbanrestore_paris_*.png`
  - `documents/homepage/assets/urbanrestore-paris-*.png`
  - `memory/2026-07-29-two-new-cv-problem-fixes.md`

## Code Logic

1. **CV 内容修正**：
   - 中文：删除括号内直白技术细节；将技能行替换为指定字符串；HKUST 求职意向缩短为 `AI 辅助特殊教育`，移除零宽 `\makebox[0pt][l]` hack。
   - 英文：将 `\extrainfo` 中的 `\href{...}{Homepage}` 改为 `\url{...}`；删除 JSON/Mermaid/Prompt 注入等英文等价描述；删除 `with strong quantitative foundation`。
   - 中文 CV 使用 xelatex 编译，英文使用 lualatex；最终均为中文 1 页、英文 2 页。

2. **主页同步**：
   - 在 `index.html` 经历描述中把 `data-zh`/`data-en` 和可见文本中的直白细节替换为概括表述。
   - 将代表项目卡片从 UrbanVision（街景感知管线）改为 UrbanRestore（图像修复/生成对比），更新标题、描述、flow-node、画廊图片。

3. **UrbanRestore Demo**：
   - 选取 `documents/references/image_work/ShiftFlow_TCSVT/img/Paris/paris_general_001326_*` 巴黎街景结果图，`pspflow` 列为申请人方法（Ours）。
   - 新代码结构：`schemas.py` 定义 `SceneSpec`/`MethodResult`/`InpaintComparisonReport`；`models.py` 提供 `ShiftFlowInpainter`（真实/降级双模式）；`pipeline.py` 管理场景加载与对比；`run_demo.py` 为零依赖入口。
   - 预计算指标：Ours PSNR 35.42 dB / SSIM 0.953；Baseline（CoPaint）PSNR 28.17 dB / SSIM 0.881。

4. **软链接处理**：
   - 先用 PowerShell 测试 `New-Item -ItemType SymbolicLink` 可行性（成功）。
   - 删除 `cv/{dp_technology_ai4s,hkust_special_education,nature_ai_lab_ra}/assets` 和 `fonts` 的复制目录，使用**绝对目标路径**重建符号链接指向 `cv/assets` 和 `cv/fonts`。
   - 用 xelatex 编译验证链接可解析。

5. **规则沉淀**：
   - 在 `CLAUDE.md` 末尾新增 `## CV 内容规则`，明确 Index Tech 表述约束与软链接要求。
   - `cp CLAUDE.md AGENTS.md` 覆盖原薄指针文件。

## Key Decisions

- **求职意向处理**：用户选择「缩短为 AI 辅助特殊教育」而非拆行保留完整表述，避免重新调 `\linespread`。
- **量化能力**：用户同意删除英文 CV 中 `with strong quantitative foundation`，与「不会量化分析」的自评一致。
- **Demo 命名**：用户选择改名为 **UrbanRestore**，主页卡片同步更新。
- **软链接目标路径**：首次尝试相对目标 `..\fonts` 被 PowerShell 解析为相对 cwd 而非链接父目录，改为绝对目标路径后成功。BaiduSyncdisk 可能再次展平链接，已将「删除副本并重新链接」写入 `CLAUDE.md` 规则。
- **Demo 降级模式**：运行环境无 PIL/numpy/torch，因此零依赖模式使用随包论文结果图与预计算指标，并在 README 中声明 `--weights` 真实推理接口。
- **英文 CV overfull 警告**：编译后存在 10.95pt 的 itemize 环境轻微 overfull，属于 moderncv banking 模板常见现象，未影响 2 页布局与可读性，未做侵入性调整。
