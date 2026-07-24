# 2026-07-24: ShenzhenIndexTech.md 重写为 SYS/REVER 工作内容（保密版）

## Task/Requirement
`IndexJob.md` 任务 3：更新 `documents/references/internship_work/ShenzhenIndexTech.md`，去除现有具体技术描述（保留 vibe coding 部分），替换为用户提供的 SYS（需求→设计文档生成工作流）和 REVER（电气文件规则校验）工作内容。要求转述相同逻辑但不泄露具体项目信息。用户确认：技术栈部分重写为方法论技能；数字/规模细节（5个模块、两三万行）保留原文程度。

## Files Changed
- `documents/references/internship_work/ShenzhenIndexTech.md` — 整体重写
- `memory/2026-07-24-shenzhenindextech-sys-rever-rewrite.md` — 本记录
- `memory/INDEX.md` — 追加本记录行

## Code Logic

### 摘要文件结构（沿用实习摘要模板）
公司时期 / 角色职位 / 工作背景与目标 / 主要工作内容与成果（1. SYS、2. REVER、3. Vibe Coding）/ 技术栈与技能展示 / 源文件。

### 保密处理策略
- **删除**：微服务端口（8000/8001/8002）、KiCad/iBOM/iSch/InteractiveHtmlBom/ecad-viewer 工具链、DashScope/Dify 厂商、FastAPI/React/Redis/PostgreSQL 等具体技术清单、PCB/原理图等业务词
- **保留**：用户自撰文本中的抽象层（电气文件/电气规则/5个模块/两三万行/Mermaid/JSON）——用户原文即安全边界
- **原样保留**：vibe coding section（含"三个微服务"泛化表述），仅标题序号 5→3
- **技术栈部分**：从具体技术清单改为方法论技能（LLM工作流编排、需求工程、知识库检索分级策略、跨模型交叉校验、程序化预检+LLM混合校验、中间数据格式设计、增量处理）

### 语音转写稿清理方法
用户原文是语音转写，每段末尾粘连整段重复句。清理方法：以用户自己整理的小标题/编号列表为骨架（这些是去重后的版本），重复段落直接丢弃；"门妹"等错字按原文自带标注修正为 Mermaid。

### 验证方法
Grep 目标文件确认移除项无匹配：`KiCad|iBOM|iSch|DashScope|Dify|FastAPI|8000|8001|8002|PostgreSQL|React|Redis|PCB|原理图|...`；逐条对照 IndexJob.md 的 SYS（11 逻辑点）/REVER（8 逻辑点）确认无遗漏。

## Key Decisions
1. **不重新阅读保密源文件**（深圳指数科技有限公司工作代码.txt）：任务只要求按用户提供内容替换，重读源文件反而可能把保密细节带回摘要。
2. **用户原文细节程度即安全边界**：用户亲自撰写的替换文本（含"5个模块""两三万行""电气"等）视为已审定，不进一步泛化，只做语言清理。
3. **vibe coding section 逐字保留**：用户明确"保留 vibe coding 的部分"，其中"三个微服务"属泛化表述不构成泄露。
4. **页脚改为保密声明**：`*本摘要按保密要求撰写，仅描述工作方法与设计思路，不涉及具体项目信息。*`，替代原"自动生成摘要"页脚，与 README 保密规则呼应。
