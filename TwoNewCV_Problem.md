1. 读取`CLAUDE.md`，了解框架的目录结构和工作流程，确保在开发过程中遵循这些规范。
2. 读取`README.md`，了解项目的整体介绍和使用方法，你根据任务的不同，自己选择对应的 skill 执行任务。
3. `docs\solutions`和`memory`是一些开发经验，能够避免你在开发过程中踩坑。你需要仔细阅读这些文档，确保理解其中的内容，并在开发过程中参考这些经验。
4. 获取网页内容的时候，使用`/kimi-webbridge`技能。解析 pdf 使用`/pdf-converter`技能。制作网页的时候，使用`/web-design-engineer`技能。
5. 下面有两个岗位的招聘信息，需要你把它们分别录入到`documents\postings`目录下。然后分别制定针对这两个岗位的简历（中英文都要），中文使用`templates\cv\Chinese-resume-template-work`这个模板。简历中注明我的个人主页。
6. 这是继`TwoNewCV.md`后的一些问题。
7. `demo\nature_ai_lab`是为 Nature AI Lab 岗位构建一个可展示的项目 Demo，展示在个人主页代表项目中。`documents/references/image_work`中包含素材，latex 里有图片的说明。Demo 要倾向于图像生成，因为这个才是我主要做的东西。选择展示图片的时候，选择一个与城市有关的图片，而且展示一些好的结果（我的方法的结果）。也就是重新制作 Demo。
8. `cv\hkust_special_education`和`cv\nature_ai_lab_ra`中的英文简历里的个人主页要显式地展示，而不要以超链接的形式隐藏在文本中，不然打印出来就看不到了。另外，这两个岗位对应的中英文简历中，对于指数科技中的项目，不要把`参数→JSON、连接关系→Mermaid`和`小库 Prompt 注入 / 大库 RAG 检索`写出来，这个技术细节太直白了，会让面试官觉得很简单。同时个人主页中也是一样。`cv\hkust_special_education`这个中文简历中的求职意向出现了文本重叠问题，修改。`cv\nature_ai_lab_ra`这个简历中，对我的技能的描述不要写我会量化分析（因为我真不会），`Python / PyTorch；计算机视觉（扩散模型、Mamba/SSM、图像修复、语义分割引导生成）；NLP / LLM（BERT 微调、Qwen-72B 微调、RAG 检索）；数据工程（多线程采集、大规模数据处理、中间格式转换）；LangGraph 多智能体；应用统计（量化分析、统计软件与数据分析）`这部分技能改为`Python / PyTorch；计算机视觉（扩散模型、Mamba/SSM、图像修复、语义分割引导生成）；NLP / LLM（SFT、RAG 检索）；LangGraph 多智能体；应用统计`。
9. 在 CLAUDE.md 中，加入这个规则“对于指数科技中的项目，不要把`参数→JSON、连接关系→Mermaid`和`小库 Prompt 注入 / 大库 RAG 检索`写出来，这个技术细节太直白了，会让面试官觉得很简单”。并加入一个规则，`cv\{job}`目录下的`assets`和`fonts`要软链接于cv目录下的`assets`和`fonts`，不要复制过去。并且把现在的`cv\{job}`目录下的`assets`和`fonts`删除掉，改为软链接。
10. 把 CLAUDE.md 复制一份为 AGENTS.md，覆盖原本的 AGENTS.md。