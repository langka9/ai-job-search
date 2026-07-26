# 2026-07-27: 简历+主页删除 Vibe Coding 表述（深势 AI4S 简历）

## Task/Requirement

`ModifyResume.md` 用户任务：修改 `cv/main_DP_Technology_AI4S.tex`——①删除指数科技实习条目的「Vibe Coding 工程」bullet；②专业技能行整行替换为用户指定原文（去掉 TypeScript、Prompt 工程、Claude Code（Vibe Coding））；③编译 PDF；④同步修改个人主页。

背景：该简历是 ctexart + xelatex + **恰好 1 页**的中文简历（非 moderncv 2 页），此前定稿 `\linespread{1.16}` 铺满（见 [2026-07-23-dp-application-package.md](2026-07-23-dp-application-package.md)）。删内容后需重新收敛版式。

## Files Changed

- `cv/main_DP_Technology_AI4S.tex` — 删 bullet（原 L174–175+相邻一空行）、替换技能行（原 L221）、`\linespread{1.16}`→`{1.23}`（L105）
- `cv/main_DP_Technology_AI4S.pdf` — 重编译产物（1 页）
- `documents/homepage/index.html` — 删除 L459 Vibe Coding `<li>`（指数科技 `tl-points` 列表第 3 项）。**按用户决策不 commit、不 push**，内层仓库（langka9.github.io）保留工作区改动由用户自行处理

## Code Logic

1. **tex 删除**：Vibe Coding bullet 是指数科技条目第 3 个 bullet（`\par\noindent` + `$\bullet$` 两行式），删除时连同相邻一个空行移除，保留下方 `\vspace{1em}`（实习条目间分隔）。删后该条目剩「设计方案系统」「规则校验系统」2 个 bullet。
2. **tex 技能行**：单行 `\noindent $\bullet$ \textbf{专业技能：}…` 整行替换为：`Python / PyTorch；扩散模型、Mamba/状态空间模型、Transformer；LangGraph 多智能体、LLM 工作流编排（RAG、交叉校验）。`
3. **版式收敛（PyMuPDF 量化二分）**：删除后底部余量 81.6pt（目标 ≈40pt，geometry 边距 34pt）。实测数据点：`1.16→81.6pt`、`1.22→49.8pt`、`1.23→44.3pt`（约 5.4pt/0.01 步长）。取 1.23 定稿——1 页、铺满、距溢出余量安全；1.24 余量将低于 40pt 参考值且逼近溢出。用 Edit 工具改值，**未用 sed**（GNU sed `\l` 陷阱，见 2026-07-23 记录）。
4. **编译验证**：`export PATH="/d/Software/texlive/2026/bin/windows:$PATH"` 后 xelatex 两遍（hyperref），退出码 0、无 error、恰好 1 页；PyMuPDF dpi=110 渲染 PNG 目视；`pdftotext -enc UTF-8 -layout` 抽验：0 个 `(cid:` 标记、电话/邮箱字面可检出、`vibe coding|claude code` 零残留；清理 `.aux/.log/.out`、预览 PNG、check.txt。
5. **主页同步**：主页无「专业技能」板块、不内嵌简历 PDF，故同步动作仅为删除 index.html L459 的 `<li>`。改后 grep 双文件（tex+html）`vibe coding|claude code|ce-compound|三层` 零残留。

## Key Decisions

- **用户显式指令优先于库内政策**：CONCEPTS.md L16–17 记载「三层知识工程」为申请材料保留术语；用户明确要求从简历+主页删除，按用户指令执行。面试备战材料（2026-07-26 记录）中的三层知识工程用法未动。
- **技能行按用户原文逐字替换**：新行同时去掉 TypeScript 与 Prompt 工程，未自行保留。
- **主页不 commit/push**：用户决策，git 操作留其手动处理（与 2026-07-23/24 两次任务中代为 push 的方式不同）。
- **linespread 终值 1.23**：实测二分收敛，非沿用历史 1.19——内容减少后同样行距余量更大，需更高行距重新铺满。
