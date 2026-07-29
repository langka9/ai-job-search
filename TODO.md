1. 读取`CLAUDE.md`，了解框架的目录结构和工作流程，确保在开发过程中遵循这些规范。
2. 读取`README.md`，了解项目的整体介绍和使用方法，你根据任务的不同，自己选择对应的 skill 执行任务。
3. `docs\solutions`和`memory`是一些开发经验，能够避免你在开发过程中踩坑。你需要仔细阅读这些文档，确保理解其中的内容，并在开发过程中参考这些经验。
4. 获取网页内容的时候，使用`/kimi-webbridge`技能。解析 pdf 使用`/pdf-converter`技能。制作网页的时候，使用`/web-design-engineer`技能。


1. confidence = round(0.5 * top + 0.3 * evidence + 0.2 * coverage, 3)。top 是最高的 binding_probability，evidence 就是看 MambaDTI 里的评分函数，如果是 TypeI，就是 1，如果是 TypeII 就是 0.6。coverage 就是看现在的蛋白质是不是已知的，已知的为 1，未知的为 0.5。预测强度（top 概率）× 证据⼀致性（可解释性是否⽀持）× 靶点覆盖度（是否在已验证范围）
2. 在实际的前沿模型训练中（如 DeepSeek-R1），通常是混合范式：SFT (打底) -> RLVR (练逻辑内功) -> SFT (规范化输出格式) -> DPO/RLHF (安全与偏好对齐)。