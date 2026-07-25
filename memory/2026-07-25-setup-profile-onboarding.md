# 2026-07-25: /setup 档案初始化(Path A 全量填充)

## Task/Requirement
Per `RunSetup.md`:执行 `/setup` 技能,填充 `CLAUDE.md` 里的全部 [PLACEHOLDER]。按 setup 命令流程走 Path A(documents 文件夹有材料):清单盘点 → 读 7 个技能文件 → 解析文档(简历 md、12 个项目摘要、实习摘要、证书图片、DP 简历与 memory 记录)→ 交叉核对 → 变更集确认 → 三轮 AskUserQuestion 补齐文档未覆盖信息(状态/城市/CV 语言;主攻方向/兼投/兴奋点/否决项;行为风格/环境/推荐人/平台)→ 全量写入 9 个文件 → 编译验证英文母版 CV。

## Files Changed

### Rewritten (placeholder → populated)
- `CLAUDE.md` — 全部占位符替换:身份(柯熔基/北京/中文 CV/2026.08 可到岗)、教育三段(华电博士→北建大硕士→广东海大本科)、实习三段(指数科技/港都会/网易)、技能、证书、论文 10 篇(一作 8)+专利、奖项、行为画像、兴奋点、目标行业、否决项
- `.claude/skills/job-application-assistant/01-candidate-profile.md` — 全量结构化档案(含保密口径说明、作者顺序确认来源标注)
- `.claude/skills/job-application-assistant/02-behavioral-profile.md` — 自评+推断混合,推断条目全部打标 `*[推断来源]*`;无正式测评
- `.claude/skills/job-application-assistant/04-job-evaluation.md` — 技能强/中/弱三区、经验域、职业目标(短期 AI4S 实习→长期研究+工程混合团队)、动机过滤、生活情境(北京/远程硬约束)、eligibility 候选人备注(中国公民投国内默认通过;全职最早 2028 届)
- `.claude/skills/job-application-assistant/05-cv-templates.md` — 3 个中文 profile statement 模板(AI4S / 生成模型 / LLM-Agent)
- `.claude/skills/job-application-assistant/07-interview-prep.md` — 6 个 STAR 候选 stub(SYS/REVER/DL-FSG/ADHD/GPTSoVits/文本分类),Path A 规则:不留完整 STAR,S/T/A/R 待本人补全
- `cv/main_example.tex` — 英文 moderncv 母版全量填充(lualatex 编译 2 页,视觉+ATS 校验通过)
- `.claude/skills/job-scraper/search-queries.md` — 中国市场:BOSS直聘+实习僧(用户选定),Priority 1 AI4S / P2 LLM-Agent / P3 生成模型 / P4 通用算法;Location 北京=ideal、远程=acceptable、外城市=FAIL(旗舰专项计划例外标注)

### Fixed
- `documents/references/biotech_work/gene_predict.md` — 年份 2024→2022(获奖证书图片为证,编号 2022B3-081),补作者(柯熔基、柯常烁;指导教师何黎黎)

## Code Logic

### 占位符与真实文件差异
- 会话开头系统快照里的 CLAUDE.md 与磁盘真实文件不一致(真实文件多出 `<!-- SETUP -->`、`<!-- List your degrees... -->` 等注释行)→ 批量 Edit 有 3 处失败,先 Read 真实文件再按真实文本重做。**教训:对 CLAUDE.md 做批量 Edit 前先 Read 当前磁盘版本,勿信会话快照。**

### 交叉核对(Step A4)结论
- 唯一不一致:gene_predict 摘要年份 2024 vs 简历 2022——用 Read 直接看获奖证书 .jpg 解决(二零二二年十月,编号 2022B3-081),无需问用户
- 博士院校:old_resume.md 解析缺校名(只有"211"标签)→ ADHD/MambaDTI 论文署名单位 + DP 简历确认为华北电力大学
- 实习时间线/职称/作者顺序:以 2026-07-24 修订后的 memory 记录与用户两次口头确认为准(指数科技 2025.08-12、职称"AI 应用开发工程师"、一作 8 篇名单)

### 英文母版 CV 编译(TeX Live 2026 非默认路径)
- `export PATH="/d/Software/texlive/2026/bin/windows:$PATH"` 后 lualatex 两遍(第二遍消 hyperref rerun 警告),输出恰好 2 页
- 视觉检查:Read 工具无法直接渲染 PDF(缺 pdftoppm)→ conda job 环境 `pip install pymupdf`,fitz 渲染 110dpi PNG 后 Read 检查:无孤立 cventry 标题、页 2 铺满
- ATS:mingw 自带 pdftotext(`/mingw64/bin`,`-enc UTF-8 -layout`),0 个 cid 标记,电话/邮箱字面可提取,阅读顺序正确
- 清理:_preview PNG、.txt、.aux/.log/.out 全删,只留 .tex+.pdf

### conda 激活(Git Bash 非交互 shell)
- `source /d/Software/anaconda3/etc/profile.d/conda.sh && conda activate job` 可靠;`source activate job` 在非交互 shell 静默失败但后续 python 仍指向 base/系统 Python——判断依据:`which python` 应显示 envs/job 路径。job 环境原本无 pymupdf,本次已装入。

## Key Decisions

1. **CV 默认语言 = 中文**(用户选定):国内岗位走已激活的 Chinese-resume-template-work;`cv/main_example.tex` 作为英文母版服务外企/英文岗位,文件头注释写明此分工。
2. **推荐人全部不写**(用户明确指示"什么都不写"):01 档案 References 节只留 HTML 注释记录该偏好,禁止未来任务擅自添加;main_example.tex 保留模板自带的 "Available upon request." 行(不含任何姓名)。
3. **求职平台 = BOSS直聘 + 实习僧**:丹麦门户 CLI 演示保留不删(`/scrape` 自动发现,跑到跳过即可),search-queries.md 顶部加注中国市场说明并建议后续 `/add-portal` BOSS直聘。
4. **行为档案 = 自评 + 打标推断**:无 LinkedIn About/推荐信/正式测评,所有推断条目按 Path A 规则打 `*[推断来源]*` 标签,提示本人 review。
5. **STAR 只留 stub**:Path A 规则不起草完整 STAR;6 个候选各附"最有讲头的点"提示,S/T/A/R 留空待本人补全(尤其指数科技量化结果 + 保密口径)。
6. **Location 硬约束写入多处**:CLAUDE.md deal-breakers、04 生活情境、search-queries Location Filter 三处一致(北京/远程;外城市 FAIL,旗舰专项计划例外标注交用户)。
7. **eligibility 候选人备注**:中国公民投国内岗位默认通过,全职最早 2028 届校招——写入 04 门槛节,避免未来逐岗误核查或误投全职岗。

---

## 2026-07-25 补记:STAR stub 补全(本人问答 A1-D1)

### Task/Requirement
用户要求以问答方式补全 `07-interview-prep.md` 的 6 个 STAR stub("你提问,我来填")。

### Files Changed
- `.claude/skills/job-application-assistant/07-interview-prep.md` — stub 区替换为正式 `## Ready-Made STAR Examples`(6 个完整 STAR,中文、1-2 分钟口语长度、第一人称),其余章节不动
- `_netease_docx.txt` — 临时提取文件,用完即删

### Code Logic
- **本人确认的关键数据(面试可用,均有出处)**:SYS 一次通过率 95%、文档 3-5 个工作日→约 10 分钟;REVER 校验准确率 98%、人工约 2 小时→约 10 分钟、增量重检省约 80%;两系统均**内部试用阶段**;短剧配音 3 部约 120 集、8 个角色音色;下载脚本 5 天→2 天;文本分类 99% 为**内部测试集**口径;manim 60 条训练/20 条测试、70% 准确率。
- **口径红线**:①SYS/REVER 分工表述以本人 2026-07-25 最新指示为准:**独立负责**(覆盖当天较早 A4 回答「指导下完成、有同事参与」——如未来再改口,以最新指示更新 07 与记录);②指数科技业务只说到「AI 辅助设计平台、大体量业务文件」颗粒度(A3 本人批准);③文本分类不得说线上 99%;④ADHD 合作者(Pei Liu、Kwun Sy Lee)负责部分实验部署与绘图,用户主导框架/模型/知识库/写作(B2);⑤DL-FSG 主导+Debby 指导通讯(B1 确认)。
- **docx 读取方法**:`网易工作总结.docx` 用 Python 标准库 zipfile 读 `word/document.xml` + 正则剥标签即可,无需 python-docx/MinerU;踩坑细节(破音定位=数据缺母语者韵律、古诗去标点、脏数据更易过拟合、manimgl 配置、Voicesence 音画配对)均出自该文档。
- **成长点来源**:D1 本人给两条(多角度压缩大文件、复杂任务拆小节点),其余按内容代拟(先怀疑数据、先查数据分布、问题拆解>堆复杂度、仿真替代真人实验)。

### Key Decisions
1. **先给成品示例再提问**:先展示 DL-FSG 完整草稿让本人校准颗粒度,再用编号问题(A1-D1)一次收齐,避免来回多轮。
2. **STAR 写中文**:面试场景为国内岗位,模型/产品名保留英文;每个附 `Use for` 问题类型与使用建议注释。
