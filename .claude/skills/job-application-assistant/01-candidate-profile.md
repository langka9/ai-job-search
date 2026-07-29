---
framework_version: 1.0.0
---

# Candidate Profile

<!-- Populated by /setup on 2026-07-25 (Path A: documents folder) -->
<!-- Sources: documents/cv/old_resume.md, documents/references/*_work summaries, cv/dp_technology_ai4s/main.tex (user-verified), memory/2026-07-23-dp-application-package.md (作者顺序用户两次口头确认) -->

## Identity
- **Name:** 柯熔基 (Rongji Ke)
- **Location:** Beijing, China(北京优先,远程可接受;博士在读期间不支持 relocation)
- **Phone:** 13431708180
- **Email:** kerongji999@foxmail.com
- **LinkedIn:** 无(国内求职以 BOSS直聘/实习僧/官网渠道为主)
- **GitHub:** https://github.com/langka9(由个人主页推断,未经本人确认)
- **Homepage:** https://langka9.github.io/
- **Languages:** 中文(母语), 英语(CET-6,读写工作水平)
- **Status:** 华北电力大学人工智能博士在读(2024.09-2028.06 预计),在读找实习,2026 年 8 月可到岗;中共党员
- **Constraints:** 目标城市北京或远程;实习需兼容博士学业节奏

## Education

| Degree | Period | Institution | Key Topics |
|--------|--------|-------------|------------|
| PhD candidate, 人工智能 | 2024.09-2028.06(预计) | 华北电力大学(控制与计算机工程学院) | 生成模型与图像修复(扩散/Mamba SSM/Normalizing Flow/频域)、多智能体仿真;现代数学基础 |
| MSc, 应用统计 | 2021.09-2024.06 | 北京建筑大学 | 深度学习、机器学习、统计软件与数据分析;图像修复研究(导师 Hengyou Wang) |
| BSc, 电气工程及其自动化 | 2017.09-2021.06 | 广东海洋大学 | GPA 3.38,连续三年专业前 5%;C 语言程序设计、数据库设计、微机原理与单片机接口技术 |

## Professional Experience

### AI 应用开发工程师(实习) - 深圳指数科技有限公司 (2025.08 - 2025.12)
深圳
- SYS 设计方案系统:设计需求驱动的设计文档生成工作流——多轮对话引导需求粒度由粗至中,经最小系统假设、正交模块化(5 个功能不重合模块)、业务规则假设与格式清洗,按知识库规模分级匹配方案(小库 Prompt 注入 / 大库 RAG 检索),跨模型交叉校验抑制模式坍塌;小节点「生成-校验」避免误差累积
- REVER 规则校验系统:工具与大模型协同的规则校验——规则细化量化、工具初检+按规则分组 LLM 复查、程序化预检(量化计算交由程序)并将预检代码注入 Prompt 提升判断鲁棒性、中间格式转换(参数→JSON、连接关系→Mermaid)支撑两万行级文件可靠输入、基于拓扑/位置关系的辐射式影响分析实现增量重检
- Vibe Coding 工程:以 Claude Code 为核心开发工具的三层知识工程——CLAUDE.md 约定服务边界/启动顺序/开发流程,memory/ 按任务记录代码逻辑(INDEX.md 索引)保障跨会话连续,/ce-compound 沉淀 docs/solutions 知识库实现经验复用;vibe coding 模式下协调三个微服务并行开发
- (保密说明:该公司工作内容按保密摘要撰写,仅可分享技术栈与方法,不涉具体业务细节)

### 科研助理 - 香港都会大学 科技学院 (2025.02 - 2025.08)
香港(远程/在校协作,导师 Debby D. Wang)
- AI4S 药物虚拟筛选(ICBBB 2026,一作):设计 Target-specific 深度学习模型(DL-FSG,SMILES+3D 分子网格双表示、交叉注意力融合),对 102 种蛋白靶点做活性预测,DUD-E 基准 SOTA(AUC 0.9910 / Accuracy 0.9894),推理效率最优(0.1375s/batch-8)
- 模型可解释性(MambaDTI,ESWA 在审,一作):Mamba 状态空间模型两步融合(GSSM+交叉注意力);设计分子/靶点双层级评分函数,量化各官能团对预测的影响,定位靶点结合关键基团
- 多智能体教学仿真(ICMLC 2026,一作):基于 LangGraph 构建仿真框架——IQ 调制学习者状态转移、ADHD 注意力干扰模型(11 类课堂干扰事件按模态加权量化、认知负荷折扣 β=0.8);「掌握度×Bloom 认知层级×置信度」三维结构化 JSON 知识库,滑动窗口压缩驱动每 3 轮对话更新;覆盖一对一与一对多(200 学生)场景

### 语音算法实习生(人工智能产品部) - 网易有道 (2024.03 - 2024.08)
北京
- TTS 模型优化:负责短剧翻译配音项目,基于 GPTSoVits 微调合成多角色英文音色(美剧数据二次微调解决破音/塑料感/情绪表达),音色自然度主观提升 50%;编写多平台(百度网盘/HuggingFace/抖音/YouTube/B站)断点续传、多线程采集脚本,数据抓取效率提升至少 2 倍
- NLP 文本分类:负责智能笔业务文本分类,对比 chinese-bert-wwm-ext / chinese-macbert-base / chinese-roberta-wwm-ext,经数据清洗(去古诗标点、删古文白话文、合并英文类别)与消融实验(脏数据更易过拟合,1 epoch 最优),准确率达 99%
- 大模型微调与产品化:微调 Qwen-72B 生成 manim 解题动画代码(手写 60 条案例作训练集,准确率 70%),Streamlit 搭建前端、大模型+TTS 后端 URL 通信,批量校对流程效率提升至少 2 倍

## Independent Projects
<!-- Projects outside of employment: freelance, open source, personal -->
- **MolScout(药物发现智能体 Demo)**: 为深势科技「追光计划」申请构建——以本人一作论文模型(DL-FSG/DTFF)为预测内核,LangGraph StateGraph 工作流(parse→retrieve→predict→interpret→confidence gate→report),低置信回流;「真实但可降级」设计,零依赖一键复现(`demo/`)
- **个人学术主页**: 单文件学术主页(https://langka9.github.io/,源码 `documents/homepage/`),论文分类筛选、指标 count-up,/github.io 部署
- **图像修复研究项目(硕士期间)**: 条件图像生成解空间优化(小波低信息熵模块,FID 14→7 降 50%)、扩散生成优化(可微分学习卷积核结合 PDE,FID 14→8 降 43%)、历史档案文字修复(字符级损失+内容样式解耦,字符识别正确率提升至 80%)

## Technical Skills

### Programming & ML
- **Python**(熟练): PyTorch、scikit-learn、XGBoost、pandas、NumPy
- **生成模型**(精通): 扩散模型(潜空间/残差/异步采样)、Mamba/状态空间模型(SSM/HiPPO)、Normalizing Flow(Shift Flow/ELBO)、Transformer/自注意力、频域建模(Fourier Neural Operator、DWT 小波)
- **LLM 应用**(精通): LangGraph 多智能体编排、RAG 检索分级策略、Prompt 工程(跨模型交叉校验、预检代码注入)、大模型微调(Qwen-72B)
- **语音/NLP**(熟练): GPTSoVits 微调、音频处理(moviepy/denoise_rvb)、BERT 系列微调
- **TypeScript**(工作使用): 微服务全栈开发(指数科技)
- **其他**: MySQL、C 语言(计算机二级)、Streamlit

### Domain Expertise
- 图像修复与条件图像生成(大缺失率、文字图像、人脸编辑)
- AI4S:药物虚拟筛选(配体驱动、DUD-E 基准、官能团可解释性)
- 多智能体系统与 LLM 工作流(生成-校验 pipeline、增量处理)
- 统计建模与数据科学(特征选择、假设检验、XGBoost 回归)

### Software & Tools
- Claude Code(Vibe Coding 核心开发工具;三层知识工程:CLAUDE.md 约束 → memory/ 任务记录 → /ce-compound 经验沉淀)
- Git、LaTeX(论文写作)、Excel、kimi-webbridge(浏览器调试自动化)

## Publications
累计发表/在审论文 10 篇,第一作者 8 篇(作者顺序经本人 2026-07-23/24 两次口头确认):

**已发表(一作):**
1. **Rongji Ke**, Degang Chen, Hengyou Wang (2025). TRDM: 文本参照残差扩散模型(历史档案文字图像修复). *Knowledge-Based Systems*.
2. **Rongji Ke**, Degang Chen, Hengyou Wang, Debby D. Wang (2026). SegPainter: Mamba 架构用户可控人脸修复(HMSOE/SG-SSM/Tri-Scan). *IEEE Transactions on Visualization and Computer Graphics (TVCG)*.
3. **Rongji Ke**, Pei Liu, Kwun Sy Lee, Degang Chen, Debby D. Wang (2026). 基于 LangGraph 的 ADHD 学习者多智能体教学仿真框架. *International Conference on Machine Learning and Cybernetics (ICMLC 2026)*.
4. **Rongji Ke**, Debby D. Wang (2026). DL-FSG: 配体驱动虚拟筛选(SMILES+3D 网格交叉注意力,DUD-E SOTA). *2026 16th International Conference on Bioscience, Biochemistry and Bioinformatics (ICBBB)*.

**在审(一作):**
5. **Rongji Ke**, Degang Chen, Debby D. Wang (2026). MambaDTI/DTFF: Mamba 两步融合与官能团级可解释 DPI 预测. *Expert Systems with Applications*.
6. **Rongji Ke** et al. (2026). ShiftFlow/PDCNet: 先验分布学习+移位流的图像修复. *IEEE Transactions on Circuits and Systems for Video Technology (TCSVT)*.
7. **Rongji Ke**, Hengyou Wang, Jinshan Pan (2026). LHNet: 限复杂度+高鲁棒性大缺失修复网络(DWT 分解/稀疏表示). *IEEE Transactions on Emerging Topics in Computational Intelligence (TETCI)*.
8. (2026). TSAD: 过渡稳定异步扩散(免调参推理时框架). *Engineering Applications of Artificial Intelligence (EAAI)*. (匿名审稿中)

**二作:**
9. Hengyou Wang, **Rongji Ke**, Xiang Jiang (2024). AFNN: 自适应傅里叶神经网络大缺失率图像修复. *International Journal of Fuzzy Systems (JIFS)*.
10. Hengyou Wang, **Rongji Ke**, Yigang Cen, Jinshan Pan, Zhihai He (2025). PINet: PDE 空间结构建模图像修复网络. *IEEE Transactions on Multimedia (TMM)*. (在审)

**专利:**
- 授权发明专利《基于深度学习的大缺失率图像修复方法、装置和存储介质》(2023.10,专利号 2023109434861,对应 AFNN 工作)

## Awards
- 第五届全国应用统计专业学位研究生案例大赛 优秀案例奖三等奖 - 全国工业统计学教学研究会/中国现场统计研究会 (2022.10;与柯常烁合作,指导教师何黎黎,证书编号 2022B3-081;项目:基于 XGBoost 的 HIV-1 耐药位点识别)
- 第五届京津冀数学与统计学研讨会暨研究生学术论坛 二等奖 (2023.07)
- 国家励志奖学金 ×3 (2018-2020)
- 蓝桥杯全国软件和信息技术专业人才大赛 广东赛区 C/C++ 程序设计大学B组 三等奖 ×2 (2018-2019)
- 广东海洋大学优秀学生一等奖学金 ×2、二等奖学金、三好学生 ×2、优秀团干部 (2018-2020)
- 北京建筑大学新生奖学金二等奖、学业奖学金二等奖、学业奖学金三等奖 (2021-2024)

## References
<!-- 用户明确指示(2026-07-25 /setup):不写推荐人,什么都不写。不要在档案或简历中添加推荐人姓名;如需推荐人,届时口头询问本人。 -->
