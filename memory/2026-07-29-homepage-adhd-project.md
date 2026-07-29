# 2026-07-29: 个人主页「代表项目」新增 ADHD 多智能体仿真卡片

## Task/Requirement

`PersonalPage.md` 用户任务：在 `documents/homepage`（langka9.github.io 内层仓库）的「代表项目」板块中增加 ADHD 智能体仿真项目，展示 `documents/references/agent_work/ADHD` 中的部分图片，图片含义以 `root_final.tex` 的 figure caption 为准。技能路由：网页制作用 `/web-design-engineer`，浏览器验证用 `/kimi-webbridge`。

## Files Changed

- `documents/homepage/index.html`
  - CSS 新增一条：`.demo-card + .demo-card { margin-top: 28px; }`（双卡片间距）
  - 导航 `MolScout` → `代表项目`；板块标题 `代表项目 · MolScout` → `代表项目`（锚点 `#demo` 不变，JS sections 数组无需改）
  - MolScout 卡片后新增 ADHD 卡片：eyebrow `Multi-Agent Simulation · ICMLC 2026`、标题、desc、6 节点 demo-flow（teach_query→status_eval→attention_gate→response_gen→kb_update_3epoch→accuracy_metrics）、3 图 demo-gallery
- `documents/homepage/assets/` 新增 3 图（复制自 `agent_work/ADHD/img/` 并改描述性命名）：
  - `adhd-student-model.png` ← `model/adhd_student.png`（ADHD 学习者流程：Distracted/Focused 应答分支）
  - `adhd-group-simulation.png` ← `model/multi_agents.png`（多个一对一 × 四级班级 + 一对多 200 学生）
  - `adhd-results-histogram.png` ← `exp/histogram_one_on_one.png`（15 轮后准确率 82.5%→48.4%）
- `memory/2026-07-29-homepage-adhd-project.md`（本记录）、`memory/INDEX.md`（追加行）
- `docs/solutions/developer-experience/fullwidth-punctuation-folding.md`（ce-compound 产出，见 Code Logic 3）

## Code Logic

1. **Extension 模式零新设计**：ADHD 卡片完全复用既有 `.demo-card/.demo-flow/.demo-gallery` 类与 design tokens，唯一新增 CSS 是相邻卡片间距；选图标准 = 方法（ADHD 学习者模型）+ 框架（群体配置）+ 结果（一对一四级直方图），与 MolScout 画廊「架构/结果/可解释性」叙事同构。
2. **文案事实源**：desc 与 figcaption 数字全部来自 `agent_work/ADHD.md` 摘要与 `root_final.tex` caption（11 类干扰事件、3 小时/~$30 vs $3,333+、800 并发、82.5%→48.4%、IQ 差距 34.1%→17.0%），未手编。
3. **⚠️ 全角标点折叠坑（重要，已沉淀 docs/solutions）**：Edit/Write 工具输出管道会**非确定性**地把 FF01–FF5E 全角 ASCII 变体（`: , ( ) ;`等）静默折叠为半角（同一行内反引号内的全角字符却正常通过，说明与生成路径相关而非必然）；`、「」`等非 ASCII 变体不受影响。od -c 确认（U+FF1A 应为 `357 274 232`，实际写入 `:`）。修法：用 python 脚本以 `\uXXXX` 转义写全角字符（源串纯 ASCII 不经折叠），限定目标行范围做替换——`(?<=[一-鿿]):` → `：`、`(?<!\d),(?!\d)` → `，`（保护 `$3,333` 千分位）、`(`/`)` → `（/）`、`;` → `；`，替换后同脚本校验残余半角 = 0。
4. **全角写入的两种可靠模式（本次实战验证）**：① 占位符法——正文先用 `@@FW1A@@` 等纯 ASCII 占位，写完用 python 一次性替换为 `\uXXXX` 字符并校验占位符归零（docs/solutions 文档采用，26 处全部命中）；②  prose 修复法——按反引号分段，仅对 prose 段做「CJK 邻接标点 → 全角」规则替换，代码段原样保护（index.html 与本记录采用）。**教训**：paren 成对规则用 `(.?)\(([^()]*)\)(.?)` 时 groups 是 prev/inner/nxt，本任务曾把 inner/prev 写反导致括号内容反转（`仓库(X)` → `仓X（库）`），靠 diff 复核发现后重写——修复脚本本身也必须用字节级校验闭环。
5. **webbridge 截图配方修订**：既有配方（scrollTo 后立即截图）在**页面刚 reload** 时失效——`.reveal` 元素 opacity:0 待 IntersectionObserver 触发，截图全白。修法：navigate 后在 evaluate 内 `await new Promise(r=>setTimeout(r,1500))` 再截图；老标签页的二次截图不受此限。
6. **验证闭环**：http.server 8899 + webbridge 三次截图（卡片本体/双卡衔接/导航高亮）+ evaluate 断言（secTitle=「代表项目」、nav 五链接、3 图 naturalWidth>0 全部 true）。

## Key Decisions

1. **板块改名而非另起板块**：ADHD 并入 `#demo` 作为第二张 demo-card，板块名泛化为「代表项目」，导航同步；沿用单栏纵向堆叠，不引入 tab/轮播等新交互。
2. **选 3 图对齐 MolScout 画廊网格**：`teacher.png`（信息量低）、`normal_student.png`（基线，非贡献）、`histogram_one_to_many.png`（与一对一结果二选一）落选；一对一直方图覆盖全部四级 ADHD，信息最全。
3. **ICMLC 口径「已发表」**：ADHD.md 记录 Status: Published(ICMLC 2026),gallery caption 用 `Results · ICMLC 2026`（同 MolScout 的 `Results · ICBBB 2026` 格式）。
4. **内层仓库不 commit/push**：沿用 2026-07-27 用户决策，`documents/homepage/` 工作区改动留用户自行部署。
5. **标点风格与全站一致为全角**：发现折叠问题后选择修复而非接受半角——全站中文文案均为全角标点，半角会造成同页风格断裂；此后所有中文写入默认走 Code Logic 4 的两种模式之一。

## Pending

- 主页部署：`documents/homepage/` 是独立 git 仓库（langka9.github.io），需用户自行 commit + push 后上线。
- `/ce-compound-refresh feishu-virtualized-doc-extraction`（建议）：该文档的 reveal 动画截图 pitfall 可补充本次泛化结论（reload 后全页截图需等 ~1.5s）。
