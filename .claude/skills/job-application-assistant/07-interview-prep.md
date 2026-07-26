---
framework_version: 1.0.0
---

# Interview Preparation Guide

<!-- STAR examples populated 2026-07-25: /setup Path A stubs + 本人问答补全(A1-D1)。 -->
<!-- 数字均来自本人确认或源文档(网易 docx、论文摘要);指数科技内容按保密口径只说方法不说业务;文本分类 99% 为内部测试集口径;SYS/REVER 按本人 2026-07-25 最新指示表述为独立负责(覆盖当天较早的 A4 回答)。 -->

## STAR Format

Structure answers as: **Situation** (context), **Task** (your responsibility), **Action** (what you did), **Result** (outcome).

Keep answers to 1-2 minutes. Be specific. End with what you learned or would do differently.

## Ready-Made STAR Examples

### 1. SYS 设计文档生成工作流 (LLM 工作流设计 / 复杂流程工程化)
**S:** 指数科技做 AI 辅助设计平台,业务中的设计文档此前靠人工编写,一份要 3-5 个工作日,质量也不稳定。部门希望把这个过程变成可控的 LLM 工作流。
**T:** 我独立负责 SYS 工作流的设计与实现:用户只给粗粒度需求,系统要自动产出合规的细粒度设计方案。
**A:** 我先通过多轮对话把用户的粗粒度需求引导到中粒度,之后全自动:最小系统假设补充细粒度、正交模块化拆成 5 个功能不重合的模块、业务规则假设、格式清洗;然后按知识库规模分级匹配方案——库小直接 Prompt 注入上下文,库大用 RAG 检索;每个模块的方案用另一个模型交叉校验,避免同模型自校的模式坍塌;汇总时再校验参数合规性和是否满足原始需求。核心思想是把复杂设计过程拆成小节点,逐节点「生成-校验」,误差不会累积到最终输出。
**R:** 方案一次通过率 95%,通过的方案人工无需再改;一份文档从 3-5 个工作日缩到约 10 分钟,系统进入内部试用。最大的收获:复杂任务塞进一个节点只会不稳定,拆小了才可控——后来我做 REVER 和其他 Agent 工作流都沿用这个原则。
**Use for:** "主导/负责一个项目"、"如何控制 LLM 输出质量"、"设计一个复杂系统"

### 2. REVER 规则校验系统 (工具+LLM 混合校验 / 长文本可靠性)
**S:** 同一平台里,业务文件(两三万行文本)的规则校验此前一半靠工具一半靠人:工具只能查部分业务合规规则,剩下的靠人工判断,核一份文件约 2 小时。
**T:** 我独立负责设计并实现这个系统,替代其中人工判断的部分,要求结果可控、可复核。
**A:** 我先把所有规则细化量化,让校验工具先初检出报告;再把规则分组,每组配一个 LLM 节点复查。两个关键设计:一是量化计算不让大模型算——由程序化预检完成,并且把预检代码本身也放进 Prompt 让模型判断,鲁棒性高很多;二是解决大文件输入——直接喂两三万行文本,正确率低还有超时风险,我把参数抽成 JSON、连接关系用 Mermaid 表达,文本量骤减。文件改版后做增量重检:以修改点为中心,按拓扑和位置关系辐射式找受影响部分,只重检这些。
**R:** 校验准确率 98%、漏检很少;一份文件从人工约 2 小时缩到约 10 分钟,增量重检再省约 80% 时间,系统进入内部试用。学到的最有用的一招:大文件要从数值、拓扑多个角度压缩成中间格式再喂给大模型,既压长度又保信息完整。
**Use for:** "解决超长输入/可靠性问题"、"工程权衡"、"LLM 落地经验"

### 3. DL-FSG 药物虚拟筛选 (研究闭环 / SOTA 结果)
**S:** 药物研发早期筛选成本高,深度学习虚拟筛选是低成本替代;但现有模型大多要同时输入化合物和蛋白,蛋白序列长或信息缺失时就不好用。
**T:** 港都会 RA 期间,我主导设计一个只靠配体信息就能做 target-specific 活性预测的模型,并在 DUD-E 基准上验证(Debby 老师指导并任通讯作者)。
**A:** 我提出 DL-FSG:SMILES 序列走 1D-CNN 抓拓扑信息、3D 分子网格走 3D-CNN 抓空间结构,再用交叉注意力让两种模态双向融合;蛋白知识隐含在结合/不结合的分类任务里,从而完全去掉蛋白输入。消融里发现一个反直觉结果:只用配体反而比配体+蛋白输入效果更好,反过来验证了设计假设。
**R:** 102 个靶点上 AUC 0.9910、准确率 0.9894,超过 CPI、DrugLAMP 等 7 个模型达到 SOTA,推理效率也最优(0.1375s/batch);一作发表于 ICBBB 2026。这让我确认:好的问题拆解(去掉蛋白依赖)比堆模型复杂度更值钱。
**Use for:** "介绍你的研究"、"如何做到 SOTA"、"为什么做 AI4S"

### 4. ADHD 多智能体教学仿真 (LangGraph 多智能体 / 跨领域建模)
**S:** 评估面向 ADHD 等特殊教育需求学生的 AI 教学助手,真人实验成本高、周期长还有伦理约束;已有的教育仿真只关注知识掌握,不模拟学习行为。
**T:** 我主导设计一个多智能体仿真框架,能同时模拟普通学生和不同严重程度 ADHD 学生的学习过程(合作者负责部分实验的部署与绘图;Debby 老师指导并任通讯作者)。
**A:** 基于 LangGraph 实现:普通学习者用 IQ 调制「掌握/困惑/陌生」的状态转移;ADHD 学习者加注意力干扰模型——11 类课堂干扰事件按模态加权量化,再做认知负荷折扣(β=0.8)和有界归一化,离散成轻、中、重三级;知识库用「掌握度×Bloom 认知层级×置信度」三维 JSON,滑动窗口压缩驱动每 3 轮对话更新。场景覆盖一对一,以及一个老师带 200 个学生的资源受限场景。
**R:** 仿真曲线与真实学习规律一致:高 IQ 学习者 15 轮达 98.6%;ADHD 越重,IQ 与成绩的差距越小(34.1% 收窄到 17.0%),说明注意力约束压过智力容量;把一周的课程实验压缩到约 3 小时(18×),一作发表于 ICMLC 2026。体会:评估 AI 产品未必要等昂贵的真人实验,设计好的 Agent 仿真可以先给出方向性结论。
**Use for:** "多智能体/Agent 经验"、"跨领域建模"、"框架选型理由"

### 5. GPTSoVits 短剧配音 TTS (语音算法 / 数据驱动排障)
**S:** 网易有道短剧翻译项目,把中文短剧配成英文:提取音频、降噪、ASR 识别、翻译、TTS、时长对齐再合回视频。我负责多角色音色的 TTS 模型,覆盖 3 部短剧约 120 集、8 个角色。
**T:** 让每个角色的英文配音音色自然、情绪到位。
**A:** 先用 moviepy 提音频、denoise_rvb 降噪只留人声、按 srt 字幕切分,每个角色凑至少 1 分钟干净音频,基于 GPTSoVits 微调出角色音色模型。之后遇到一串问题:情绪激烈的句子破音、高低音嘶哑、英文有塑料感、情绪平淡、音量不一致。我定位到根因不在模型而在数据——中文角色的英文语料缺母语者韵律,于是用美剧数据对角色音色模型二次微调,一口气解决破音、塑料感和情绪表达;音量不一致用后处理对高分贝部分压限。
**R:** 音色自然度主观提升 50%;顺手给团队写了百度网盘、HuggingFace、抖音、YouTube、B站的断点续传多线程下载脚本,数据抓取快了一倍以上,比如一批原本要 5 天的下载缩到 2 天。最大的教训:合成质量问题先怀疑数据,别急着动模型。
**Use for:** "解决具体质量问题"、"数据驱动的优化"、"效率改进"

### 6. 智能笔文本分类 99% (NLP 微调 / 消融实验驱动)
**S:** 网易智能笔业务链路是 OCR→文本分类→按类别选朗读语调→TTS,我负责文本分类,7 个类别(说明文、叙述抒情、古诗、古文、对话、两类英文),每类约 60 万条数据。
**T:** 对比三个中文 BERT 系模型并微调,把分类准确率做上去。
**A:** 对比 chinese-bert-wwm-ext、chinese-macbert-base、chinese-roberta-wwm-ext 后,真正起作用的是四个性质不同的数据修法:古诗总被错分成古文——古诗在字数和标点上规律性太强,我删掉训练集里古诗的所有标点,逼模型学内容本身;古文被错分成说明文——排查发现爬来的古文里混了白话文,删掉;英文两类分不开——中文模型对英文分类不友好,而这两类朗读语调又没差别,直接合并;叙述抒情错分成说明文——数据检查没问题,怀疑过拟合,消融对比发现微调 1 个 epoch 效果最好。
**R:** 内部测试集准确率 99%,chinese-roberta-wwm-ext 最优。得出一个反直觉结论:脏数据更容易过拟合,epoch 不是越多越好。这个项目让我养成习惯:先查数据分布,再谈模型调参。
**Use for:** "实验驱动决策"、"数据质量 vs 模型选型"、"排查问题的思路"

<!-- STAR 追加 2026-07-26: 经本人明确批准,追加 #7(MolScout RLVR demo)与 #8(协作型研究交付),源自 DP Technology 面试备战包 documents/applications/dp_technology_ai_agent/interview_prep_general.md;数字均出自 demo 实跑与已确认口径。 -->
<!-- 使用建议:每个答案控制在 1-2 分钟;R 里的数字照实说(都有出处);指数科技两个例子严守口径——说方法、说架构、说量化结果,不说具体业务内容。 -->

### 7. MolScout RLVR demo (从 0 到 1 / 可验证奖励 / 技术创新)
**S:** 申请深势科技追光计划需要 ≤500 字 proposal+demo;分子优化是药物研发试错成本最高的环节,直接用 LLM 生成有两个公认痛点:SFT 合法却无用,RLHF 存在 reward hacking。
**T:** 独立设计一个"可验证奖励的分子优化智能体",证明已发表模型(DL-FSG/MambaDTI)能直接变成 RLVR 的奖励信号,且任何评审环境一键复现。
**A:** 让 LLM 只做验证程序的生成者不做裁判——自然语言目标提取为约束集并渲染成可执行 Python 验证代码(落盘可审计);用纯 Python 实现完整 GRPO(组采样→程序验证 0/1 奖励→组内相对优势→REINFORCE 闭式更新),与 TRL/verl 生产路径同构;按「真实但可降级」四规则设计,torch/rdkit/langgraph 全可降级且降级边界写进 provenance。
**R:** 实跑 12 轮通过率 38%→100%,策略从均匀探索收敛到 fluorinate 83%/dechlorinate 10%,瓶颈约束 c3 从 11 次未通过归零,最优候选通过全部程序验证;轨迹分析全部用事实统计量而非主观判断。收获:奖励定义目标、程序定义边界——可靠的 agent 系统先把"什么算对"变成可执行代码,再谈优化。
**Use for:** "从 0 到 1 的事"、"你的创新点"、"怎么理解 RLVR/可验证奖励"、"LLM 为什么不当裁判"

### 8. 协作型研究交付 (团队协作 / 接口先行分工)
**S:** 港都会 RA 期间同时推进两条研究线,ADHD 多智能体仿真涉及框架设计、干扰建模、知识库与大量实验出图,时间紧。
**T:** 我主导框架/模型/知识库设计与论文写作,同时需要把实验部署与绘图协作出去,保证质量不走样。
**A:** 与两位合作者(Pei Liu、Kwun Sy Lee)按"接口先行"分工:我先定义三维 JSON 知识库 schema 与仿真输出格式,合作者据此做部分实验部署与绘图,改动不回灌框架层;与 Debby 老师保持方法论讨论(选题、消融设计、论文修改),她任通讯作者。同样的协作方式也用在指数科技:vibe coding 下协调三个微服务并行开发,用 CLAUDE.md 约定边界、memory/ 保持跨会话连续。
**R:** ICMLC 2026 一作发表,仿真把一周课程实验压缩到约 3 小时(18×);协作中零返工冲突。体会:协作效率来自先把接口和约束写清楚,而不是靠反复对齐。
**Use for:** "团队协作经历"、"怎么处理分工"、"沟通协作能力"

## Common Tough Questions

### "Why did you leave [previous company]?"
> [PREPARE YOUR ANSWER - be honest, forward-looking, no negativity about former employer]

### "You don't have [specific skill/experience]."
> [PREPARE YOUR ANSWER - acknowledge the gap, bridge to adjacent experience, show willingness to learn]

### "Where do you see yourself in 5 years?"
> [PREPARE YOUR ANSWER - show ambition aligned with the role's growth path]

### "What's your biggest weakness?"
> [PREPARE YOUR ANSWER - genuine weakness with concrete mitigation strategy]

### "Why this company specifically?"
> Customize per company. Must reference: specific projects, company values, market position, or team structure. Never give a generic answer.

## Questions You Should Ask Interviewers

### About the Role
- "What does a typical week look like in this role?"
- "What would success look like in the first 6 months?"
- "What's the biggest challenge the team is facing right now?"

### About the Team
- "How big is the team, and how do you divide work?"
- "What does the development/project lifecycle look like, from idea to production?"
- "How do you onboard new team members?"

### About Tech & Growth
- "What's your current tech stack for [relevant area]?"
- "Is there room to grow into more architectural or strategic decisions?"
- "How does the team stay current with new tools and methods?"

### About Culture (use these to prevent disappointment)
- "How would you describe the team culture?"
- "What does professional development look like here?"
- "Is there flexibility for remote/hybrid work?"
- "What's the balance between development/new projects and maintenance work?"
- "How would you describe the leadership style in this team?"
- "What do people who thrive here have in common?"

## Phone/Video Interview Tips
- Have STAR examples written out (use this file)
- Keep a glass of water nearby
- Smile when speaking (it changes your tone)
- Ask for clarification if a question is vague
- It's OK to take 5 seconds to think before answering
- End with: "Is there anything else you'd like to know about my background?"

## After the Application (Best Practice)

### Follow-Up Etiquette
- **Don't call to "stand out"** or to learn more about the role post-submission - this risks a negative impression
- If the employer specified a timeline, respect it and wait
- If no timeline was given and significant time has passed (2+ weeks), a brief call to ask about status is acceptable
- If you have genuinely new, relevant information to share, a short follow-up is fine

### Thank-You Notes
- When you receive any update (interview invitation, rejection, or status update), send a brief thank-you message
- Express appreciation for their time and the process
- Keep it short (2-3 sentences)

## Roleplay Guidelines
When the user asks for interview practice:
1. Ask which role/company to simulate
2. Start with easy warm-up questions ("Tell me about yourself")
3. Progress to role-specific technical questions
4. Include 1-2 behavioral questions using the competencies from the job posting
5. End with a tough question or curveball
6. After each answer, give brief feedback: what worked, what to sharpen
7. Suggest which STAR example would work best for each question
