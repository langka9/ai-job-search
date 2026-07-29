# TwoNewCV: HKUST Special Education + Nature AI Lab RA

## Task/Requirement

用户打开 TwoNewCV.md，要求：
1. 录入两个新岗位招聘信息到 `documents/postings/`
2. 制作中英文简历各一份（4份CV）
   - HKUST 26Fall Assistant Professor（AI 辅助特殊教育）
   - Nature AI Lab Remote Research Assistant（Urban AI / Computer Vision）
3. 更新个人主页支持中英切换（JS client-side, data-zh/data-en + localStorage）
4. 构建 Nature AI Lab 可展示 Demo（UrbanVision：街景CV + 城市感知）
5. 在主页代表项目区新增 UrbanVision 卡片

用户决策：英文CV用 moderncv banking（lualatex, 2页）；无求职信；i18n 用 JS 客户端切换；Demo 主题选街景CV+城市感知。

## Files Changed

| 文件 | 变更 |
|------|------|
| `documents/postings/hkust_special_education/HKUST - Assistant Professor, Special Education.md` | 新建：HKUST 招聘信息 |
| `documents/postings/nature_ai_lab_ra/Nature AI Lab - Remote Research Assistant.md` | 新建：Nature AI Lab 招聘信息（kimi-webbridge 抓取） |
| `cv/hkust_special_education/main.tex` | 新建：中文简历，xelatex, 1页, linespread=1.28 |
| `cv/hkust_special_education/main_en.tex` | 新建：英文简历，lualatex, 2页, moderncv banking |
| `cv/nature_ai_lab_ra/main.tex` | 新建：中文简历，xelatex, 1页, linespread=1.27 |
| `cv/nature_ai_lab_ra/main_en.tex` | 新建：英文简历，lualatex, 2页, moderncv banking |
| `demo/nature_ai_lab/` | 新建：UrbanVision Demo（proposal.md + README.md + code/*.py + data/sample_output.json + images/） |
| `documents/homepage/index.html` | 修改：i18n（101 data-zh/data-en 属性 + JS 切换 + localStorage + CSS font override）+ 新增 UrbanVision 卡片 |
| `documents/homepage/assets/urbanvision-*.png` | 新建：UrbanVision Demo 图片（3张：退化、修复、架构） |

## Code Logic

### 招聘信息录入
- HKUST：TwoNewCV.md 原文 → 结构化 markdown（岗位概述、研究问题、主推课题、目标期刊）
- Nature AI Lab：kimi-webbridge 抓取 https://natureailab.com/join-us/ → 结构化 markdown（7研究方向、Type A/B、申请方式）

### 中文简历（Chinese-resume-template-work）
- 模板：ctexart + XeLaTeX + 4级字体回退链（上传STSong→macOS华文→Windows宋黑楷→Noto CJK）
- 页面拟合：`\linespread` 二分法调页（HKUST 1.28, Nature AI Lab 1.27）
- HKUST 定制：ADHD 多智能体仿真为核心卖点，求职意向="AI 辅助特殊教育 / 多模态学习状态识别"
- Nature AI Lab 定位：Type B 候选人，突出量化功底+CV+NLP+数据工程
- Overfull \hbox 修复：HKUST 求职意向行用 `\makebox[0pt][l]{...}` 防溢出

### 英文简历（moderncv banking）
- 编译：lualatex（pdflatex 在 MiKTeX 上 fontawesome5 字体扩展报错）
- 2页控制：`\needspace{5\baselineskip}` 防孤立标题 + `\enlargethispage` 救尾溢出
- 颜色覆盖：firstname/lastname/section 全用 color1
- HKUST：Profile statement 领先 ADHD simulation 为 direct match for special education
- Nature AI Lab：Profile statement 定位为 Type B candidate (CS/ML + urban/environmental)

### 主页 i18n
- 方案：JS 客户端切换（data-zh/data-en 属性 + localStorage 持久化）
- 101 个 data-zh/data-en 属性覆盖导航、hero、指标、研究方向、论文、经历、项目、奖项、联系、页脚
- CSS 英文模式字体覆盖：`html[lang="en"] { --serif: "Noto Serif", "Noto Serif SC", serif; ... }`
- 语言切换按钮在导航栏，中文模式显示"EN"，英文模式显示"中文"
- `<title>` 和 `<meta description>` 在 JS 中同步切换

### UrbanVision Demo
- 主题：基于计算机视觉的街景感知与城市环境质量评估
- Pipeline：parse_input → repair_image → segment_scene → score_perception → confidence_gate → report
- Mock 模式零依赖一键运行（6 个城市场景：北京CBD、北京鼓楼、深圳科技园、上海陆家嘴、杭州西湖、广州工业区）
- 4 维感知评分：safe / lively / beautiful / green
- 图像来自 ShiftFlow/LHNet 论文的 Paris 街景数据 + SegPainter 架构图

## Key Decisions

1. **英文CV编译器选 lualatex**：pdflatex 在 moderncv + fontawesome5 下有字体扩展错误，lualatex 无此问题
2. **中文简历用 `\makebox[0pt][l]`** 解决长求职意向行的 Overfull \hbox（传统表格列宽无法弹性伸缩）
3. **i18n 选 JS 客户端方案**：避免维护两份 HTML，切换即时生效，localStorage 跨会话持久
4. **Demo 选街景CV方向**：直接匹配 Nature AI Lab "Computer vision and street-level imagery" 方向，且申请人 8 篇 CV 论文可自然迁移
5. **Demo Mock 模式默认**：目标用户（Nature AI Lab 指导者）可能没有 GPU/Python 环境，一键运行展示思路可行性
6. **perception_scores vs perception**：schemas.py 中 StreetAnalysisReport 的字段名为 `perception`（PerceptionScores 类型），JSON 序列化键也是 `perception`，这是正确的设计
