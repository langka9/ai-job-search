# 2026-07-23: 深势科技追光计划申请三件套（中文简历 + MolScout Demo + 个人主页）

## Task/Requirement
Per `MakeResume.md`：为深势科技「追光计划」二期（AI Agent / AI4S 实习）制作①中文简历（模板 `templates/cv/Chinese-resume-template-work`）②项目提议 + Demo（使用现有资料）③中文个人主页（`documents/homepage`，后续部署 github.io，使用 `/web-design-engineer`）。素材来源：`documents/references/*_work` 摘要、`documents/cv/old_resume.pdf`（先解析为 md）、岗位 mhtml、飞书 Demo 示例。

## Files Changed

### Created
- `cv/main_DP_Technology_AI4S.tex` — 中文简历（1 页，xelatex）
- `demo/proposal.md` — 项目提议（≤500 字：具体目标/核心价值/可行性简析）
- `demo/README.md` — Demo 说明文档（按飞书示例 7 节结构）
- `demo/code/{schemas,model,tools,agent_graph,run_demo}.py` — MolScout 智能体关键代码
- `demo/data/sample_molecules.csv`、`demo/data/sample_output.json`（运行生成）
- `documents/homepage/index.html` — 单文件个人主页（内联 CSS/JS）
- `documents/homepage/assets/photo.jpg`（自 `cv/assets/my_picture.jpg` 复制）
- `documents/homepage/README.md` — 部署说明 + 占位链接清单
- `documents/cv/old_resume.md` — MinerU 解析产物

### Modified
- `templates/cv/Chinese-resume-template-work/template.tex` — 字体回退链新增 Windows 分支（SimSun/SimHei/KaiTi），置于 macOS 华文系列之后、Noto CJK 之前
- `templates/cv/Chinese-resume-template-work/TEMPLATE.md` — Fonts 行同步记录 Windows 回退

## Code Logic

### 岗位素材提取
- mhtml（微信招聘文）用 Python `email` 模块解析取 `text/html` 部分，去 script/style 后正则剥标签。注意：Windows Python 写 `/tmp/x` 会落到 `<当前盘符>:\tmp\x`；控制台 GBK 需 `PYTHONIOENCODING=utf-8` 或写文件。
- 飞书云文档（Demo 示例）WebFetch 被拦 → 按用户指示用 `/kimi-webbridge`。飞书是**虚拟滚动渲染**：DOM 只保留视口附近 block，`scrollBy` 对容器选择器易失效且**后台标签 setTimeout 被节流**导致 async evaluate 超时。可靠做法：snapshot 拿到大纲 `@e` 引用 → `click` 逐节跳转 → 每节 `evaluate` 收集 `[data-record-id]` 的 innerText。

### 简历内容组织（1 页取舍）
- 结构：头部（姓名/到岗时间/电话/意向/邮箱/照片）→ 教育背景（3 段）→ 实习经历（指数科技/网易/港都会）→ 科研成果（论文按 AI4S/智能体/生成模型三条线归纳 + 统计行）→ 荣誉技能（3 行）。砍掉项目经历、校园经历。
- 用户决策：出生年月字段 → 「到岗时间：2026年8月可到岗」；指数科技实习写入（2026.07 至今）。
- 照片引用 `assets/my_picture.jpg`（相对 `cv/` 的 .tex 位置）。

### MolScout Demo 架构
- 叙事：预测内核 = 本人 MambaDTI/DL-FSG 论文（SMILES+3D网格双表示，GSSM+交叉注意力两步融合，双层级评分函数）；工作流 = LangGraph StateGraph（`parse_task→retrieve→predict→interpret→confidence_gate→report`，低置信条件边回流 retrieve 一次）。
- 工程：`run_demo.py` 无第三方依赖默认可跑（langgraph 缺失时 `run_sequential` 串行回退；torch/权重缺失时 `MockPredictor` 确定性 mock——SMILES md5 哈希基线 + 药效团规则命中加成，保证阳性对照排前）。
- 已实跑验证：egfr 场景 Gefitinib/Erlotinib 排名前二；未知靶点触发置信度拒识（0.58<0.60）。回流逻辑初版有死循环（retries 计数不自增），修复为 gate 内 `retries+1`、两轮后强制出报告。
- 示例数据：5 分子 CSV（2 阳性 + 3 阴性对照，SMILES 标注 PubChem CID）。

### 个人主页（web-design-engineer 流程）
- Design Read：artifact=单页学术主页，dials variance 5 / motion 4 / density 7 / asset 3 / brand 2；用户选定「学术×工具混合」方向。
- 设计体系：纸面 `#FAFAF7`、墨 `#1A2332`、科学蓝 `#2E74B5`（=简历 sectioncolor）；Noto Serif SC 标题 + Noto Sans SC 正文 + JetBrains Mono 标签；发丝线分隔代替阴影卡片。
- 交互：论文分类筛选（data-cat）、IntersectionObserver reveal、指标 count-up、nav active 高亮；遵守 skill 硬性规则（无 scrollIntoView、无 emoji 图标、无紫粉渐变）。
- 自检：kimi-webbridge 本地 `python -m http.server 8899` + selector 截图逐节验证。坑：file:// 协议被扩展拦截；`.reveal` 元素截图需等 0.7s 过渡结束，否则拍到半透明中间态。

## Key Decisions

1. **Demo 选题 = 药物发现智能体**（用户三选一中推荐项）：一作论文（MambaDTI/DL-FSG）× LangGraph 经验（ADHD）× DP 的 BohrClaw/Uni-Mol 双产品线交汇，支撑最强。
2. **Demo 代码"真实但可降级"**：模型架构忠实论文（PyTorch 版在库），但默认 mock 推理保证任何环境一键复现——招聘方评审读代码 > 跑环境，可运行性兜底诚实性（README 明示 mock 与真实权重边界）。
3. **简历砍到 1 页**：放弃项目/校园经历，论文按三条研究线归纳而非逐条罗列（10 篇全列会爆版）；与模板"中文简历 1 页"约定一致。
4. **模板字体链加 Windows 分支**：华文系列是 macOS 字体，Windows 无 STSong 会落到 Noto CJK 分支再报错；SimSun/SimHei/KaiTi 是 Windows 预装的对应物，改进同步回写 template.tex + TEMPLATE.md。
5. **主页单文件 + Google Fonts CDN**：github.io 友好；照片本地化（skill 资产协议）；GitHub 链接为占位并在 README 列为部署前必改项（不造假、不热链）。
6. **简历编译待 TeX Live 安装完成**：安装进程仍在运行，后台监视器盯 `C:\texlive\*\bin\windows\xelatex.exe` 出现即编译验证（视觉检查 1 页/无溢出/字体正确）。

## Pending: 简历编译验证
TeX Live 装完后执行：
```bash
cd cv && xelatex -interaction=nonstopmode main_DP_Technology_AI4S.tex
```
检查：PDF 恰好 1 页、头部表格对齐、照片正常、无字体报错；然后清理 .aux/.log/.out 产物。

## 2026-07-23 修订（ResumeProblem.md，用户 9 条要求）

1. **主页移除代码仓库链接**：demo 卡片 GitHub 占位按钮删除；随后用户进一步要求删除「索取项目提议（500 字）与说明文档」按钮——MolScout 卡片现为纯展示（描述 + 工作流 + 图廊），无任何出站/锚点按钮；homepage/README.md 部署清单同步标注。
2. **指数科技经历去「全栈」**：职称改为「AI 应用开发工程师」；bullet 1 改为「负责…的开发与维护」。
3. **Vibe Coding 描述重构**（原描述"太没有框架"）：改为三层知识工程框架——CLAUDE.md 约束（服务边界/启动顺序/开发流程/代码规范）→ memory/ 按任务记录代码逻辑（INDEX.md 索引）保跨会话连续 → /ce-compound 沉淀 docs/solutions 实现经验累积复用；保留 P0 Bug 修复作为体系成效证据。简历+主页同步。
4. **HKMU 条目新增 ADHD 论文 bullet**，且 ADHD 全局描述重写：删去「800 Agent 并发/3 小时/成本 99%」等效率指标，改为仿真构建方法（IQ 调制学习者状态转移、ADHD 注意力干扰模型 11 类事件模态加权量化）+ 知识库构建（掌握度×Bloom×置信度三维 JSON、滑动窗口每 3 轮更新、个体/群体场景）。同步位置：简历 HKMU bullet、简历科研成果 bullet、主页 R.02 卡、主页 ADHD pub-note、demo/README 四.3。
5. **论文结果图展示**（要求 9）：从 DLFS_ICBBB/root.tex 与 MambaDTI/manuscript.tex 的 \includegraphics 定位在版图片（注释掉的跳过），选定 4 张：DL-FSG 架构（img/models/NN.png）、DL-FSG AUC/AUPR 结果（img/results/AUC_AUPR_new.png）、DTFF 架构（Latex_upload/NN.png）、EGFR 官能团可解释性（Latex_upload/egfr_sample_tokens.jpg）。复制到 demo/images/（4+1 张）与 homepage/assets/（3 张）；demo/README 内联插入图 1-4（架构×2、可解释性、结果），主页 demo 卡片新增 3 图 gallery（figcaption=ARCHITECTURE/RESULTS/INTERPRETABILITY 三段式）。
6. **主页浏览验证注意**：webbridge 控制的是用户真实浏览器，截图间用户可能手动滚动导致位置跳变；用 `.reveal` 强制加 `in` class + getBoundingClientRect 定位可稳定截图。
7. **作者顺序最终版（用户两次口头确认，以此为准）**：一作 8 篇 = TRDM(KBS)、SegPainter(TVCG)、ADHD(ICMLC)、DLFS(ICBBB)、MambaDTI(ESWA)、ShiftFlow(TCSVT)、LHNet(TETCI，用户最终指示按 LHNet_TETCI.md 摘要作者顺序标一作)、TSAD(EAAI)；二作 3 篇 = PINet(TMM)、AFNN(JIFS)（注：PINet/AFNN 二作为用户确认），另 PDE 摘要亦列 Ke 二作。演变记录：初版按摘要推定 → 用户第一次更正（LHNet/PINet/AFNN 二作、TSAD 一作，总数 7）→ 用户第二次更正（LHNet 改回一作，总数 8）。
