# 2026-07-30: HKUST + Nature AI Lab 英文 Cover Letters(cover.cls 模板首次 per-job 落地)

## Task/Requirement

用户要求为两个已完成简历的岗位各做一份英文 cover letter:
- `cover_letters/hkust_special_education/cover.tex`(HKUST 26Fall AI 辅助特殊教育)
- `cover_letters/nature_ai_lab_ra/cover.tex`(Nature AI Lab 远程 RA)

遵循 cover.cls 模板(06-cover-letter-templates.md)、写作风格(03-writing-style.md:无 em-dash、无套话、forward-looking)、CV 内容规则(指数科技不提 Claude Code、概括式表述)。此前 `cover_letters/` 无任何岗位子目录,本次为首次 per-job 落地。

## Files Changed

- 新增:
  - `cover_letters/hkust_special_education/cover.tex`(+ `cover.cls`、`OpenFonts` 两个符号链接)
  - `cover_letters/nature_ai_lab_ra/cover.tex`(同上)
  - `memory/2026-07-30-cover-letters-hkust-natureailab.md`
- 修改:
  - `memory/INDEX.md`(追加本行)
  - `docs/solutions/conventions/cv-content-and-symlink-policy.md`(per-job 资源目录一节补充 cover_letters 软链接模式)
- 产物:2 份 cover.pdf(xelatex,各 1 页;PDF 与预览 PNG 不入库)

## Code Logic

1. **符号链接**:PowerShell `New-Item -ItemType SymbolicLink`,**绝对目标路径**(相对目标有失败前科,见 2026-07-29-two-new-cv-problem-fixes)。cover_letters 与 cv/ 不同:需要 `cover.cls`(**文件**链接)+ `OpenFonts`(**目录**链接)两个。`.gitignore` 已覆盖 `cover_letters/*/cover.*`、`*/cover.cls`、`*/OpenFonts`,无需改动。
2. **称呼核实**:Nature AI Lab 申请联系人 Mingze Chen 经 WebSearch 独立核实为 **UBC 博士生**(natureailab.com/team 页),不能用 "Dr." → 用 "Dear Mingze Chen,"。HKUST 招聘原文无教授姓名 → "Dear Professor,"。
3. **信件骨架**:照 `cover_example.tex`;itemize 必须放在 `\lettercontent{}` **外**并用 Raleway-Medium `\fontspec` 块包裹(模板已知坑:宏尾 `\\` 与 `\end{itemize}` 冲突直接编译失败)。`\closing{}` 内不带尾 `\\`。
4. **内容设计**:why-this-company 前置(03 指南);每封 4 条量化 bullets 全部取自 profile 既有事实(11 类事件/每 3 轮/~3 小时/1-on-200/+50%/99%/AUC 0.991/102 靶点/PSNR 35.42 vs 28.17 dB/70%/2×)。指数科技仅在 Nature 信出现一次,用「knowledge-base retrieval (RAG), cross-model validation, node-level verification」概括式,不提工具名。
5. **验证闭环**:xelatex 各 1 页;pymupdf→PNG 目检(签名块在页内、bullet 字体=正文 Raleway、无截断);pdftotext 文本层(claude=0、无乱码、邮箱/电话/主页字面可提取);正文词数 303–308(指南 250–300,硬上限 350 溢出);grep 确认无 em-dash。

## Key Decisions

- **"Dear Mingze Chen," 而非 "Dear Dr. Chen,"**:头衔错误比不用头衔更糟;学术首联用全名稳妥。
- **HKUST 信不提指数科技**:该岗核心是教学仿真+多模态+语音,指数科技内容无关,省去以保词数预算。
- **公司表述只用招聘方自述信息**:Nature 信不引用「MIT/UCL/Meta 合作」「20+ 论文」等未独立核实的第三方声明(03 指南规则 5)。
- **词数 303–308 可接受**:指南 250–300 为安全值、350 为溢出值;编译+目检确认 1 页有余量,不再压缩。
