1. 自我介绍

您好，我叫柯熔基，目前是华北电力大学的一名在读博士二年级学生。目前我有 8 篇一作，核心方向横跨 AI4S、生成模型与 LLM 智能体。

学术上我主要做了三个方向：第一方向在 AI4S 方向，针对配体-靶点结合活性预测，也就是虚拟筛选，我开发了 DL-FSG 模型，在 DUD-E 数据集 102 个靶点上的 AUC 超越 7 个主流 baseline，并以一作发表在 ICBBB 上；第二个方向是多智能体方向，我用 LangGraph 构建了一套教学仿真系统，以一作发表在 ICMLC 上；第三个方向是条件图像生成，结合扩散模型和 Mamba 架构，我以一作身份在 TVCG 和 KBS 上各发了一篇文章。

工程落地方面，我曾在指数科技主导智能体编排。我落地的设计方案工作流实现了 95% 的一次通过率，周期从 3-5 天压缩到 10 分钟；另外一套业务文件校验系统，准确率做到了 98%，耗时从 2 小时降到 10 分钟。

我还做了一个叫 MolScout 的项目。我把之前发表的 DL-FSG 预测模型直接接了进去，作为 RLVR 的活性验证信号。利用强化学习 GRPO 进行分子优化。 

% 至于为什么投 AI for Science？因为我不是单纯看好这个趋势，而是已经在这个方向打出了一作的 SOTA。我现在最强烈的诉求，就是把 DL-FSG 从一篇论文变成真实业务里的系统，而我认为追光计划就是这条路的最短路径。

**EN:** Hello Torin, and thank you for having me. My name is Rongji Ke. I'm a second-year PhD student in Artificial Intelligence at North China Electric Power University. I have 8 first-author publications, and my core work spans AI for Science, generative models, and LLM agents.

On the academic side, I have worked in three main directions. The first is AI for Science: for ligand-target binding activity prediction, also known as virtual screening, I developed the DL-FSG model, which reached an AUC on the 102 targets of the DUD-E benchmark, beating 7 mainstream baselines, and the work was published first-author at ICBBB. The second is multi-agent systems: I built a teaching simulation system with LangGraph, published first-author at ICMLC. The third is conditional image generation, combining diffusion models with the Mamba architecture, with one first-author paper each in TVCG and KBS.

On the engineering side, I led agent orchestration work at Shenzhen Index Technology. The design-plan workflow I shipped achieved a 95% first-pass rate, cutting the cycle from 3 to 5 days down to 10 minutes. A second system, a business-document rule-checking system, reached 98% accuracy, bringing the time per document from 2 hours down to 10 minutes.

I also built a project called MolScout. I plugged my published DL-FSG prediction model directly into it as the activity-verification signal for RLVR. I utilize reinforcement learning GRPO for molecular optimization.

% As for why I applied to AI for Science: it is not simply that I believe in the trend; I have already produced first-author SOTA results in this direction. My strongest motivation right now is to turn DL-FSG from a paper into a system running in a real business, and I believe the Zhiguang Program is the shortest path to that.

1. 你带我过一遍 MolScout：不用讲背景，直接讲架构。两条轨道各自做什么、在哪里交接，然后挑一个你认为最关键的设计决策，讲透它。

这个项目由两条轨道完成。第一条轨道做的是靶点与小分子配体的结合活性预测，也就是虚拟筛选。首先，将输入结构化；然后进行检索知识库，找出对应的靶点的一些药物特征；接着，使用 DL-FSG 模型进行活性预测；然后进行双层级（分子级移除-观测 + 靶点级 I/II 型聚合）分析给出解释；最后，输出置信度门控的三态动作：通过出报告、低置信回流补一次检索、仍低于置信度阈值显式拒识——比如未知靶点置信度 0.59 直接拒识，不硬答。

第二条轨道做的是分子优化。首先，将输入任务进行结构化；然后，将优化目标转化为约束集，再将约束集转化为可执行的验证程序；然后，使用 GRPO 进行强化学习，组内采 8 个候选、程序验证给 0/1 奖励、组内相对优势更新、无 critic，其中奖励函数为可验证程序是否通过；最后更新优化策略。优化轨道实跑 12 轮，通过率 38% 到 100%，与优化目标的化学意图一致。

两条轨道的交点是：轨道一的 DL-FSG/DTFF 预测内核是轨道二 c5 约束的活性判定信号。最关键的设计是：LLM 只做验证程序的生成者不当裁判——程序逐项验证、全过才得 1，没有连续打分面，机制上杜绝 reward hacking。如果让 LLM 当裁判，裁判模型的上限就是 LLM。

**EN:** The first track predicts the binding activity between a protein target and a small-molecule ligand, in other words, virtual screening. First, the input is structured. Then the system retrieves from the knowledge base to find the relevant drug features for that target. Next, the DL-FSG model runs the activity prediction. Then a two-level analysis, molecule-level remove-and-observe plus target-level Type-I/II aggregation, produces the explanation. Finally, a confidence gate issues one of three actions: pass and generate the report; if confidence is low, loop back for one extra round of retrieval; if it is still low, explicitly abstain. For example, an unknown target with a confidence of 0.59 gets an explicit abstention rather than a forced answer.

The second track does molecule optimization. First, the input task is structured. Then the optimization goal is converted into a constraint set, and the constraint set is compiled into executable verification programs. After that, GRPO reinforcement learning runs: 8 candidates are sampled per group, program verification gives 0/1 rewards, the update uses group-relative advantage with no critic, and the reward function is simply whether the verifiable programs pass. Finally, the optimization policy is updated. In a live run of 12 rounds, the pass rate went from 38% to 100%, and the policy converged to "fluorinate 83%, dechlorinate 10%", which is consistent with the chemical intent of "dechlorinate while preserving the scaffold".

The intersection of the two tracks is this: the DL-FSG/DTFF prediction kernel from track one serves as the activity-judgment signal for constraint c5 in track two. The most critical design decision is that the LLM only generates the verification programs and never acts as the judge. The programs check item by item, and the reward is 1 only when everything passes; there is no continuous scoring surface, which rules out reward hacking by construction. If the LLM were the judge, the ceiling of the judge would be the ceiling of the LLM.

3. 讲讲 GRPO 为什么不需要 critic？组内相对优势具体怎么算的？再极端一点：如果某一组里 8 个候选全过、或者全不过，会发生什么？你的实跑里出现过吗？

**critic 在 LLM 场景与 policy 同规模、显存算力翻倍且稀疏奖励下学不准；二元奖励下"预期奖励"就是通过率，不需要神经网络学；组内均值就是免费的 baseline。**GRPO 使用组内相对优势代替了 crititc。组内相对优势等于，（原奖励分数 - 组内奖励分数均值） / 组内奖励分数标准差。也就是说，组内相对优势是一个 z-score。**另外，分布的更新公式为：Δz_j = lr · A_i · (1[e=j] − π_j) / k_edits。**如果某一组里 8 个候选全过、或者全不过，会发生标准差约等于 0 的情况，也就是说组内没有相对优势，这个时候就会跳过更新。我在实跑的时候出现过这种情况，我的实跑 9-12 轮真触发了，当 std < 1e-8 会跳过该轮更新，策略冻结。

**EN:** **In the LLM setting, a critic is the same scale as the policy, which doubles memory and compute, and it cannot learn well under sparse rewards. With binary rewards, the "expected reward" is just the pass rate, so there is no need for a neural network to learn it. The group mean is a free baseline.** GRPO replaces the critic with group-relative advantage. The group-relative advantage equals the raw reward minus the group mean reward, divided by the group reward standard deviation. In other words, it is a z-score. In addition, the distribution update rule is: Δz_j = lr · A_i · (1[e=j] − π_j) / k_edits. If all 8 candidates in a group pass, or all fail, the standard deviation is approximately zero, which means there is no relative advantage inside the group, so the update is skipped. This actually happened in my live run: rounds 9 to 12 really triggered it. When std < 1e-8, that round's update is skipped and the policy freezes.

4. 我看你简历上的项目基本都是独立负责。给我一个你跟别人协作把事情做成的例子：分工怎么定的？过程中有分歧或者返工吗？

港都会联培时 ADHD 仿真线，框架+干扰模型+知识库+大量实验出图，时间紧；T：我主导框架/模型/知识库和写作，需要把实验部署与绘图协作出去；A：接口先行——我先定三维知识库 schema 和仿真输出格式，两位合作者按接口做部署绘图，改动不返修；与 Debby 老师定期对方法论，她任通讯；R:ICMLC 一作发表，协作零返工。被追问分歧就补："分歧大多起于接口模糊，所以我们把对齐成本前置到 schema 上。"

**EN:** During my joint research program at Hong Kong Metropolitan University, the ADHD simulation line involved a framework, a distraction model, a knowledge base, and a large volume of experiments and figures, all on a tight timeline. T: I led the framework, the model, the knowledge base, and the writing, and I needed to delegate experiment deployment and plotting. A: interfaces first. I defined the three-dimensional knowledge-base schema and the simulation output format up front, and my two collaborators built deployment and plotting against those interfaces, so changes never forced rework. I also aligned on methodology with Professor Debby on a regular basis, and she served as corresponding author. R: a first-author ICMLC publication, with zero rework across the collaboration. If they push me on disagreements, I add: "Most disagreements start from ambiguous interfaces, so we front-loaded the alignment cost into the schema."

5. 你这个 GRPO——7 个编辑动作、纯 Python、12 轮，说白了是个玩具。我们生产上是 TRL/verl 跑真实模型。你觉得你这个 demo 能说明什么？

这不是玩具，是有意的规模压缩——GRPO 的组采样、组内相对优势、无 critic、REINFORCE 闭式更新，四个环节和 TRL/verl 逐环同构。省掉的只有 KL 和 clip，我知道它们是什么、生产为什么必须加回。机制是真的，数字也是真的——12 轮通过率 38%→100%，而且小规模恰恰让边界案例可见：第 9-12 轮组内全过触发 std≈0 退化，这是教科书里的退化情形，在我的实跑里真实发生了；大规模系统里这些证据反而被噪声淹没。要 scale 到生产，路径我清楚：动作空间换生成模型连续采样、G 从 8 提到 16-64、加回 KL 和参考模型、基建换 TRL/verl——验证程序那一层不用动，schema 是现成的。我交付的是算法结构的证据，不是规模的证据——规模是算力问题，结构是理解问题。

**EN:** It is not a toy; it is a deliberate compression of scale. GRPO's group sampling, group-relative advantage, critic-free design, and closed-form REINFORCE update: these four components map one-to-one onto TRL/verl. The only things I left out are KL and clipping, and I know what they are and why production must add them back. The mechanism is real, and the numbers are real: the pass rate went from 38% to 100% over 12 rounds. And the small scale is exactly what makes the edge cases visible: in rounds 9 to 12, the all-pass case triggered the std≈0 degeneracy, a textbook degenerate case that genuinely happened in my live run, while in a large-scale system this evidence would be drowned in noise. To scale it to production, the path is clear to me: swap the action space to continuous sampling from a generative model, raise G from 8 to 16-64, add back KL and the reference model, and migrate the infrastructure to TRL/verl. The verification-program layer does not need to change at all; the schema is already in place. What I deliver here is evidence of algorithmic structure, not evidence of scale: scale is a compute problem, structure is an understanding problem.

6. SYS 设计文档生成工作流 (LLM 工作流设计 / 复杂流程工程化)**Use for:** "主导/负责一个项目"、"如何控制 LLM 输出质量"、"设计一个复杂系统"

指数科技做 AI 辅助设计平台,业务中的设计文档此前靠人工编写,一份要 3-5 个工作日,质量也不稳定。部门希望把这个过程变成可控的 LLM 工作流。

我独立负责 SYS 工作流的设计与实现:用户只给粗粒度需求,系统要自动产出合规的细粒度设计方案。

我先通过多轮对话把用户的粗粒度需求引导到中粒度,之后全自动:最小系统假设补充细粒度、再把这些细粒度的需求按照不同的功能模块进行划分，划分为不重合的组别，对它们做一些业务规则的约束，然后再进行格式清洗。格式清洗是为了在后续的流程中，不管前面的需求是什么样的，后面都能以一个相对统一的格式去进行后续的处理。

接着对前面做好的分组做分组处理，对每一个组别在知识库里面去寻找对应的匹配方案。如果知识库很小，就以 Prompt 的形式直接注入到上下文；如果知识库很大，就通过 RAG 进行检索。每个组别给出的方案会用另一个模型去做交叉检验，这样能够避免同一个模型进行自检验时的模式坍塌。

最后汇总的时候，再校验参数的合规性以及是否满足原始需求。核心思想就是把复杂的设计过程拆成小的节点，主节点的生成校验误差就不会累积到最后的输出里。

这个方案的一次通过率是 95%，通过的方案人工无需再修改，一份文档从 3～5 个工作日压缩到大约 10 分钟，系统现在在内部使用。适用的阶段和最大的体会是：一个复杂的任务压缩到一个节点，它只会不稳定，只有拆成小的节点才会更可控。后续我在做其他工作的时候都是沿用这个原则。

**EN:** Index Technology builds an AI-assisted design platform. In their business, design documents used to be written manually, taking 3 to 5 working days each, with unstable quality. The department wanted to turn this process into a controllable LLM workflow.

I independently owned the design and implementation of the SYS workflow: the user provides only coarse-grained requirements, and the system automatically produces a compliant, fine-grained design plan.

First, I use multi-turn dialogue to guide the user's coarse requirements to medium granularity; after that, everything is fully automatic. A minimal-system assumption fills in the fine-grained details. Then those fine-grained requirements are divided by functional module into non-overlapping groups, business-rule constraints are applied to them, and format cleaning is performed. The purpose of format cleaning is that, whatever the upstream requirements look like, the downstream steps can always process them in a relatively unified format.

Next, each group is processed separately: for each group, the system searches the knowledge base for a matching plan. If the knowledge base is small, it is injected directly into the context as a prompt; if it is large, retrieval goes through RAG. The plan produced for each group is cross-checked by a different model, which avoids the mode collapse that occurs when one model checks itself.

At the final aggregation step, parameter compliance and satisfaction of the original requirements are verified again. The core idea is to break a complex design process into small nodes, so that generation-verification errors at each node do not accumulate into the final output.

The first-pass rate of this workflow is 95%, and passing plans require no further human edits. One document went from 3 to 5 working days down to about 10 minutes, and the system is now in internal use. My biggest takeaway is this: compressing a complex task into a single node only makes it unstable; only by splitting it into small nodes does it become controllable. I have carried this principle into every project since.

7. REVER 规则校验系统 (工具+LLM 混合校验 / 长文本可靠性)**Use for:** "解决超长输入/可靠性问题"、"工程权衡"、"LLM 落地经验"

**S:** 同一平台里,业务文件(两三万行文本)的规则校验此前一半靠工具一半靠人:工具只能查部分业务合规规则,剩下的靠人工判断,核一份文件约 2 小时。

**T:** 我独立负责设计并实现这个系统,替代其中人工判断的部分,要求结果可控、可复核。

**A:** 我先把所有规则细化量化,让校验工具先初检出报告;再把规则分组,每组配一个 LLM 节点复查。两个关键设计:一是量化计算不让大模型算——由程序化预检完成,并且把预检代码本身也放进 Prompt 让模型判断,鲁棒性高很多;二是解决大文件输入——直接喂两三万行文本,正确率低还有超时风险,我把参数抽成 JSON、连接关系用 Mermaid 表达,文本量骤减。文件改版后做增量重检:以修改点为中心,按拓扑和位置关系辐射式找受影响部分,只重检这些。

**R:** 校验准确率 98%、漏检很少;一份文件从人工约 2 小时缩到约 10 分钟,增量重检再省约 80% 时间,系统进入内部试用。学到的最有用的一招:大文件要从数值、拓扑多个角度压缩成中间格式再喂给大模型,既压长度又保信息完整。

**EN:** **S:** On the same platform, rule-checking of business files (twenty to thirty thousand lines of text) used to be half tooling and half manual work: tools could only check part of the business-compliance rules, and the rest relied on human judgment, about 2 hours per file.

**T:** I independently owned the design and implementation of this system, replacing the human-judgment part, with the requirement that results be controllable and reviewable.

**A:** First, I refined and quantified all the rules so the checking tool could do an initial pass and produce a report. Then I grouped the rules and assigned an LLM node to re-check each group. Two key designs: first, quantitative computation is never done by the LLM; it is done by programmatic pre-checks, and the pre-check code itself is also placed in the prompt for the model to reason over, which is far more robust. Second, handling large-file input: feeding twenty to thirty thousand lines of text directly gives low accuracy and risks timeouts, so I abstracted parameters into JSON and expressed connection relationships in Mermaid, which sharply reduced the text volume. When a file is revised, incremental re-checking kicks in: centered on the modification points, the system radiates outward along topological and positional relationships to find the affected parts and re-checks only those.

**R:** Checking accuracy reached 98% with very few misses. Per-file time dropped from about 2 hours of manual work to about 10 minutes, and incremental re-checking saves another 80% of time. The system entered internal trial use. The most useful trick I learned: large files should be compressed into intermediate formats from multiple angles, numerical and topological, before being fed to an LLM, which both shrinks the length and preserves the information.

8. DL-FSG 药物虚拟筛选 (研究闭环 / SOTA 结果)**Use for:** "介绍你的研究"、"如何做到 SOTA"、"为什么做 AI4S"
**S:** 这个研究的背景就是药物研发早期筛选成本高,深度学习虚拟筛选是低成本替代;但现有模型大多要同时输入化合物和蛋白,蛋白序列长或信息缺失时就不好用。

**T:** 港都会 RA 期间,我主导设计一个只靠配体信息就能做 target-specific 活性预测的模型,并在 DUD-E 基准上验证(Debby 老师指导并任通讯作者)。

**A:** 我提出 DL-FSG:SMILES 序列走 1D-CNN 抓拓扑信息、3D 分子网格走 3D-CNN 抓空间结构,再用交叉注意力让两种模态双向融合;蛋白知识隐含在结合/不结合的分类任务里,从而完全去掉蛋白输入。消融里发现一个反直觉结果:只用配体反而比配体+蛋白输入效果更好,反过来验证了设计假设。

**R:** 102 个靶点上 AUC 0.9910、准确率 0.9894,超过 CPI、DrugLAMP 等 7 个模型达到 SOTA,推理效率也最优(0.1375s/batch);一作发表于 ICBBB 2026。这让我确认:好的问题拆解(去掉蛋白依赖)比堆模型复杂度更值钱。

**EN:** **S:** The background of this research is that early-stage screening in drug discovery is expensive, and deep-learning virtual screening is a low-cost alternative. But most existing models require both the compound and the protein as input, which works poorly when protein sequences are long or information is missing.

**T:** During my RA at Hong Kong Metropolitan University, I led the design of a model that makes target-specific activity predictions using ligand information alone, and validated it on the DUD-E benchmark (advised by Professor Debby, who served as corresponding author).

**A:** I proposed DL-FSG: the SMILES sequence goes through a 1D-CNN to capture topological information, the 3D molecular grid goes through a 3D-CNN to capture spatial structure, and cross-attention then fuses the two modalities bidirectionally. Protein knowledge is implicit in the binding/non-binding classification task, which removes the protein input entirely. In the ablation studies, I found a counterintuitive result: using the ligand alone actually outperforms using ligand plus protein, which in turn validated the design hypothesis.

**R:** Across 102 targets, the model reached an AUC of 0.9910 and an accuracy of 0.9894, surpassing 7 models including CPI and DrugLAMP to achieve SOTA, with the best inference efficiency as well (0.1375s per batch). The work was published first-author at ICBBB 2026. This confirmed something for me: good problem decomposition, in this case removing the protein dependency, is worth more than stacking model complexity.

9. ADHD 多智能体教学仿真 (LangGraph 多智能体 / 跨领域建模)**Use for:** "多智能体/Agent 经验"、"跨领域建模"、"框架选型理由"

**S:** 这个项目的背景是：评估面向 ADHD 等特殊教育需求学生的 AI 教学助手,真人实验成本高、周期长还有伦理约束;已有的教育仿真只关注知识掌握,不模拟学习行为。

**T:** 我主导设计一个多智能体仿真框架,能同时模拟普通学生和不同严重程度 ADHD 学生的学习过程(合作者负责部分实验的部署与绘图;Debby 老师指导并任通讯作者)。

**A:** 基于 LangGraph 实现:普通学习者用 IQ 调制「掌握/困惑/陌生」的状态转移;ADHD 学习者加注意力干扰模型——11 类课堂干扰事件按模态加权量化,再做认知负荷折扣(β=0.8)和有界归一化,离散成轻、中、重三级;知识库用「掌握度×Bloom 认知层级×置信度」三维 JSON,滑动窗口压缩驱动每 3 轮对话更新。场景覆盖一对一,以及一个老师带 200 个学生的资源受限场景。

**R:** 仿真曲线与真实学习规律一致:高 IQ 学习者 15 轮达 98.6%;ADHD 越重,IQ 与成绩的差距越小(34.1% 收窄到 17.0%),说明注意力约束压过智力容量;把一周的课程实验压缩到约 3 小时(18×),一作发表于 ICMLC 2026。体会:评估 AI 产品未必要等昂贵的真人实验,设计好的 Agent 仿真可以先给出方向性结论。

**EN:** **S:** The background of this project: evaluating AI teaching assistants for students with special educational needs such as ADHD is costly and slow with real human experiments, and it carries ethical constraints. Existing education simulations only model knowledge mastery, not learning behavior.

**T:** I led the design of a multi-agent simulation framework that can simultaneously model the learning processes of typical students and students with ADHD of varying severity (collaborators handled part of the experiment deployment and plotting; Professor Debby advised the work and served as corresponding author).

**A:** The framework is implemented with LangGraph. Typical learners use IQ-modulated state transitions among "mastered", "confused", and "unfamiliar". ADHD learners get an additional attention-distraction model: 11 categories of classroom distraction events are weighted and quantified by modality, followed by a cognitive-load discount (β=0.8) and bounded normalization, discretized into mild, moderate, and severe levels. The knowledge base is a three-dimensional JSON of "mastery × Bloom cognitive level × confidence", with sliding-window compression driving an update every 3 dialogue turns. The scenarios cover one-on-one tutoring as well as a resource-constrained scenario with one teacher and 200 students.

**R:** The simulation curves match real learning patterns: high-IQ learners reach 98.6% by round 15, and the more severe the ADHD, the smaller the gap between IQ and performance, narrowing from 34.1% to 17.0%, which shows that attention constraints override intellectual capacity. A week-long course experiment was compressed into about 3 hours, an 18x speedup. The work was published first-author at ICMLC 2026. My takeaway: evaluating an AI product does not have to wait for expensive human experiments; a well-designed agent simulation can provide directional conclusions first.

10. GPTSoVits 短剧配音 TTS (语音算法 / 数据驱动排障)**Use for:** "解决具体质量问题"、"数据驱动的优化"、"效率改进"

**S:** 网易有道短剧翻译项目,把中文短剧配成英文:提取音频、降噪、ASR 识别、翻译、TTS、时长对齐再合回视频。我负责多角色音色的 TTS 模型,覆盖 3 部短剧约 120 集、8 个角色。

**T:** 让每个角色的英文配音音色自然、情绪到位。

**A:** 先用 moviepy 提音频、denoise_rvb 降噪只留人声、按 srt 字幕切分,每个角色凑至少 1 分钟干净音频,基于 GPTSoVits 微调出角色音色模型。之后遇到一串问题:情绪激烈的句子破音、高低音嘶哑、英文有塑料感、情绪平淡、音量不一致。我定位到根因不在模型而在数据——中文角色的英文语料缺母语者韵律,于是用美剧数据对角色音色模型二次微调,一口气解决破音、塑料感和情绪表达;音量不一致用后处理对高分贝部分压限。

**R:** 音色自然度主观提升 50%;顺手给团队写了百度网盘、HuggingFace、抖音、YouTube、B站的断点续传多线程下载脚本,数据抓取快了一倍以上,比如一批原本要 5 天的下载缩到 2 天。最大的教训:合成质量问题先怀疑数据,别急着动模型。

**EN:** **S:** In NetEase Youdao's short-drama translation project, Chinese short dramas were dubbed into English: extract the audio, denoise, ASR, translate, TTS, duration-align, and merge back into the video. I owned the multi-character TTS voice models, covering 3 dramas, about 120 episodes, and 8 characters.

**T:** Make each character's English dub sound natural, with the right emotion.

**A:** First I used moviepy to extract audio, denoise_rvb to denoise down to clean vocals, and SRT subtitles for segmentation, collecting at least one minute of clean audio per character, then fine-tuned character voice models based on GPTSoVits. After that, a string of problems appeared: cracking on emotionally intense lines, hoarseness in the high and low registers, a "plastic" synthetic feel in the English, flat emotion, and inconsistent volume. I traced the root cause to the data rather than the model: a Chinese character's English corpus lacks native-speaker prosody. So I did a second round of fine-tuning of the character voice models on American TV series data, which fixed the cracking, the plastic feel, and the emotional expression in one shot. The volume inconsistency was handled with post-processing compression on the loud segments.

**R:** Perceived voice naturalness improved by 50%. Along the way, I also wrote resumable multi-threaded download scripts for the team covering Baidu Netdisk, HuggingFace, Douyin, YouTube, and Bilibili, which more than doubled data-acquisition speed; for example, one batch of downloads that used to take 5 days shrank to 2. The biggest lesson: for synthesis-quality problems, suspect the data first; do not rush to touch the model.

11. 智能笔文本分类 99% (NLP 微调 / 消融实验驱动)**Use for:** "实验驱动决策"、"数据质量 vs 模型选型"、"排查问题的思路"

**S:** 网易智能笔业务链路是 OCR→文本分类→按类别选朗读语调→TTS,我负责文本分类,7 个类别(说明文、叙述抒情、古诗、古文、对话、两类英文),每类约 60 万条数据。

**T:** 对比三个中文 BERT 系模型并微调,把分类准确率做上去。

**A:** 对比 chinese-bert-wwm-ext、chinese-macbert-base、chinese-roberta-wwm-ext 后。这几个模型在训练的时候，都有一些问题:古诗总被错分成古文——古诗在字数和标点上规律性太强,我删掉训练集里古诗的所有标点,逼模型学内容本身;古文被错分成说明文——排查发现爬来的古文里混了白话文,删掉;英文两类分不开——中文模型对英文分类不友好,而这两类朗读语调又没差别,直接合并;叙述抒情错分成说明文——数据检查没问题,怀疑过拟合,消融对比发现微调 1 个 epoch 效果最好。

**R:** 内部测试集准确率 99%,chinese-roberta-wwm-ext 最优。得出一个反直觉结论:脏数据更容易过拟合,epoch 不是越多越好。这个项目让我养成习惯:先查数据分布,再谈模型调参。

**EN:** **S:** NetEase's smart-pen business pipeline is OCR, then text classification, then category-based narration-tone selection, then TTS. I owned the text classification: 7 categories (expository, narrative/lyrical, classical poetry, classical Chinese prose, dialogue, and two English categories), with about 600K samples per category.

**T:** Compare three Chinese BERT-family models, fine-tune them, and push the classification accuracy up.

**A:** I compared chinese-bert-wwm-ext, chinese-macbert-base, and chinese-roberta-wwm-ext. During training, each of these models had some issues. Classical poetry kept being misclassified as classical prose: poetry is too regular in character count and punctuation, so I removed all punctuation from the poetry in the training set to force the model to learn the content itself. Classical prose was misclassified as expository: investigation showed that the crawled classical-prose data was contaminated with vernacular text, which I removed. The two English categories could not be separated: Chinese models handle English classification poorly, and the two categories have no difference in narration tone anyway, so I merged them directly. Narrative/lyrical text was misclassified as expository: the data checked out fine, I suspected overfitting, and an ablation comparison showed that fine-tuning for exactly 1 epoch gave the best result.

**R:** 99% accuracy on the internal test set, with chinese-roberta-wwm-ext performing best. One counterintuitive conclusion: dirty data overfits more easily, and more epochs is not always better. This project built a habit for me: check the data distribution first, then talk about model tuning.

### 7. MolScout RLVR demo (从 0 到 1 / 可验证奖励 / 技术创新)**Use for:** "从 0 到 1 的事"、"你的创新点"、"怎么理解 RLVR/可验证奖励"、"LLM 为什么不当裁判"

**S:** 做这个 demo 的背景是：分子优化是药物研发试错成本最高的环节,直接用 LLM 生成有两个公认痛点:SFT 合法却无用,RLHF 存在 reward hacking。

**T:** 独立设计一个"可验证奖励的分子优化智能体", 我把已发表模型(DL-FSG/MambaDTI)能直接变成 RLVR 的奖励信号。

**A:** 让 LLM 只做验证程序的生成者不做裁判——自然语言目标提取为约束集并渲染成可执行 Python 验证代码(落盘可审计);用纯 Python 实现完整 GRPO(组采样→程序验证 0/1 奖励→组内相对优势→REINFORCE 闭式更新),与 TRL/verl 生产路径同构;按「真实但可降级」四规则设计,torch/rdkit/langgraph 全可降级且降级边界写进 provenance。

**R:** 实跑 12 轮通过率 38%→100%,策略从均匀探索收敛到 fluorinate 83%/dechlorinate 10%,瓶颈约束 c3 从 11 次未通过归零,最优候选通过全部程序验证;轨迹分析全部用事实统计量而非主观判断。收获:奖励定义目标、程序定义边界——可靠的 agent 系统先把"什么算对"变成可执行代码,再谈优化。

**EN:** **S:** The background of this demo: molecule optimization is the stage with the highest trial-and-error cost in drug R&D, and generating directly with an LLM has two well-known pain points: SFT is legal but useless, and RLHF suffers from reward hacking.

**T:** I independently designed a "molecule-optimization agent with verifiable rewards", turning my published models (DL-FSG/MambaDTI) directly into reward signals for RLVR.

**A:** The LLM only generates the verification programs and never acts as the judge: natural-language goals are extracted into constraint sets and rendered into executable Python verification code (written to disk and auditable). I implemented the complete GRPO in pure Python (group sampling, program-verified 0/1 reward, group-relative advantage, closed-form REINFORCE update), structurally isomorphic to the TRL/verl production path. The design follows the four "real but degradable" rules: torch, rdkit, and langgraph are all degradable, and the degradation boundaries are recorded in the provenance.

**R:** Over a 12-round live run, the pass rate went from 38% to 100%. The policy converged from uniform exploration to fluorinate 83% / dechlorinate 10%. The bottleneck constraint c3 went from 11 failures to zero, and the best candidate passed all program verifications. All trajectory analysis used factual statistics rather than subjective judgment. My takeaway: rewards define the goal, and programs define the boundary. A reliable agent system first turns "what counts as correct" into executable code, and only then talks about optimization.
