# 2026-07-23: Work Portfolio Summary Files & Reference Rules

## Task/Requirement
`ConcludeReference.md` 要求为 `documents/references/*_work/` 下的每个项目创建同名 `.md` 摘要文件（记录前因后果、重要组成、收益成果），更新各 `README.md` 说明摘要文件作用，并在 `CLAUDE.md` 和 `AGENTS.md` 中添加规则：优先读摘要，不存在时读原始文件并动态创建摘要。

## Files Changed

### Created (13 summary files)
- `documents/references/agent_work/ADHD.md`
- `documents/references/biotech_work/DLFS_ICBBB.md`
- `documents/references/biotech_work/MambaDTI.md`
- `documents/references/biotech_work/gene_predict.md`
- `documents/references/internship_work/NetEase.md`
- `documents/references/internship_work/ShenzhenIndexTech.md`
- `documents/references/image_work/TRDM.md`
- `documents/references/image_work/LHNet_TETCI.md`
- `documents/references/image_work/PDE_Inpainting_TMM.md`
- `documents/references/image_work/SegPainter_TVCG_Revision_2.md`
- `documents/references/image_work/ShiftFlow_TCSVT.md`
- `documents/references/image_work/TSAD_EAAI.md`
- `documents/references/image_work/AFNN_JIFS.md`

### Modified (7 files)
- `documents/references/agent_work/README.md` — 添加 Summary Files 表格
- `documents/references/biotech_work/README.md` — 添加 Summary Files 表格
- `documents/references/image_work/README.md` — 添加 Summary Files 表格
- `documents/references/internship_work/README.md` — 添加 Summary Files 表格
- `documents/references/README.md` — 添加 Summary Files section + 引用规则
- `CLAUDE.md` — 添加 "Work Portfolio Reference Rule" section（PDF Parsing 之后）
- `AGENTS.md` — 添加 item 8（Work Portfolio Reference Rule）

## Code Logic

### 摘要文件模板
学术论文摘要（英文）7 个 section：Publication Status / Authors / Background & Motivation / Key Contributions / Results & Achievements / Technologies & Skills Demonstrated / Source Files。

实习摘要（中文）变体模板：公司时期 / 角色职位 / 工作背景与目标 / 主要工作内容与成果 / 技术栈与技能展示 / 源文件。

### 处理策略
- **只读文本文件**：`.tex`（主文件）、`.txt`、`.pdf`/`.docx`（用 `/pdf-converter`）。跳过所有图片（`.png`/`.jpg`/`.jpeg`/`.eps`）、`.bib`、`.cls`、`.bst`。
- **大 .tex 文件**：先读前 200 行获取标题/作者/摘要，Grep `\section{` 获取结构，定向读关键段落。
- **语言规则**：学术论文摘要用英文（与论文一致），实习摘要用中文（与源文件一致）。

### README 更新模式
每个 `*_work/README.md` 在原有内容**之前**插入 Summary Files section（说明文字 + 项目表格 + 引用规则），原有项目列表保留在 `---` 分隔线之后。`documents/references/README.md` 在 Work Portfolio Directories 之后、Moved Files 之前插入全局规则说明。

### CLAUDE.md / AGENTS.md 规则
CLAUDE.md 在 `## PDF Parsing` 后新增 `## Work Portfolio Reference Rule` section。AGENTS.md 在 item 7 后新增 item 8。两者规则一致：优先读同名 `.md` 摘要；不存在时读原始文件→创建摘要→更新 README；跳过图片文件。

## Key Decisions

1. **摘要放项目同级目录而非项目内部**：例如 `image_work/TRDM.md` 与 `image_work/TRDM/` 同级，而非 `image_work/TRDM/README.md`。原因是 README 已存在于项目内部，且同名 .md 放在外面便于 Glob 批量检索和列表展示。

2. **学术论文英文、实习中文**：跟随源文件语言，避免翻译失真，方便直接用于 CV 提取。

3. **ShenzhenIndexTech 摘要跟随 txt 中的路径指针**：`深圳指数科技有限公司工作代码.txt` 只含一个项目路径，agent 跟随指针读取实际项目目录来提取技术栈。这符合 README 要求"认真阅读代码文件，总结技术栈"，且只讲技术栈/方法不涉及具体业务，满足保密要求。

4. **PDF/DOCX 用 `/pdf-converter`**：gene_predict 的 PDF、NetEase 的 DOCX 都用 MinerU 转换提取，符合 CLAUDE.md 的 PDF Parsing 规则。

5. **跳过图片文件**：image_work 有 ~1917 文件大部分是图片，只读 .tex 即可获取全部论文内容，避免浪费 token。
