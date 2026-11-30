1. 读取`CLAUDE.md`，了解框架的目录结构和工作流程，确保在开发过程中遵循这些规范。
2. 读取`README.md`，了解项目的整体介绍和使用方法，你根据任务的不同，自己选择对应的 skill 执行任务。
3. `docs\solutions`和`memory`是一些开发经验，能够避免你在开发过程中踩坑。你需要仔细阅读这些文档，确保理解其中的内容，并在开发过程中参考这些经验。
4. 修改`cv\main_DP_Technology_AI4S.tex`并编译 pdf，去掉以下内容：
```latex
\par\noindent
$\bullet$ \textbf{Vibe Coding 工程：}以 Claude Code 为核心开发工具，设计三层协作框架：CLAUDE.md 约定服务边界、启动顺序与开发流程等约束；memory/ 按任务记录代码逻辑与关键决策（INDEX.md 索引），保障跨会话上下文连续；/ce-compound 沉淀已解决问题至 docs/solutions 知识库，经验逐次累积复用。
```
专业技能处修改为：
```latex
\noindent $\bullet$ \textbf{专业技能：}Python / PyTorch；扩散模型、Mamba/状态空间模型、Transformer；LangGraph 多智能体、LLM 工作流编排（RAG、交叉校验）。
```
5. 同步修改个人主页。