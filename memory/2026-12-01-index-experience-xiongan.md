# 2026-12-01 指数科技经历与雄安简历更新

## Task/Requirement

保密补充三项实习工作，同步双语主页及两份雄安简历，并在高校版逐篇列出全部发表与在审论文。

## Files Changed

- `documents/references/internship_work/ShenzhenIndexTech.md`：新增结构生成、三维模型补全和布局优化的方法描述。
- `documents/homepage/index.html`：同步中文和英文经历。
- `cv/xiongan/company/body.tex`、`cv/xiongan/university/body.tex`：更新经历，高校版逐条列出十篇论文；重新编译 PDF。
- `docs/solutions/conventions/confidential-summary-rewrite.md`、`memory/INDEX.md`：补充保密方法和任务索引。

## Code Logic

以需求补全、对象和关系协议、分阶段检索概括结构生成；以技术资料解析、三维元数据、模型补全及线性规划概括其他工作。论文标题、作者顺位、场所、年份和状态按主页核对。高校版在经历章节前分页，使完整清单和经历各占一页；公司版保持一页。

## Key Decisions

- 不使用项目代号或具体业务术语，不添加未证实的结果。
- 高校版完整论文清单优先于一页目标；两版均使用 XeLaTeX 编译并检查页面及文字层。
- 主页当前未被 Git 跟踪，实习摘要和生成的 PDF 被仓库忽略规则排除；保留现有 Git 配置。
