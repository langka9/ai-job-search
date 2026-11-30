# 2026-11-30: 雄安招聘会公司/高校双版本照片简历

## Task/Requirement

按 `todo_task/1_xiongan_cv.md` 制作两份中文简历，分别对应公司和高校招聘场景，采用 `templates/cv/resume-chinese` 的照片版模板，删除到岗时间并生成 PDF。

## Files Changed

- `cv/xiongan/company/` — 深势科技 AI4S 简历（`main.tex`、`body.tex`、`setting.cls`、`main.pdf`）及本机资源联接。
- `cv/xiongan/university/` — 港科大特殊教育简历（`main.tex`、`body.tex`、`setting.cls`、`main.pdf`）及本机资源联接。
- `archived_task/1_xiongan_cv.md` — 归档任务说明并追加两份简历与支持文件路径。
- `.gitignore` — 忽略两个目录中的模板字体、共享字体和照片资源联接目标。
- `docs/solutions/developer-experience/chinese-cv-photo-template.md` — 记录照片模板的排版和编译要点。
- `memory/INDEX.md` — 添加本任务索引。

## Code Logic

- 将 `cv/dp_technology_ai4s/main.tex` 和 `cv/hkust_special_education/main.tex` 的内容分别转换为模板的 `main.tex` + `body.tex` 结构，保留原有经历、成果、技能和求职意向，仅移除到岗信息。
- 使用共享照片 `cv/assets/my_picture.jpg`，保留电话、邮箱和个人主页；删除模板示例学校 Logo 与社交链接页脚。
- `setting.cls` 使用模板字体与图标，调整页面密度以保持单页。把 `dateRange` 改为弹性日期文本，避免预计毕业日期触发固定宽度导致的 overfull hbox。
- 使用 XeLaTeX 编译，第二遍解析照片的 TikZ 页面定位；用 PyMuPDF 渲染检查版式，并用 `pdftotext -enc UTF-8 -layout` 检查文字层。
- 完成后将任务说明从 `todo_task/` 移至 `archived_task/`，在文末登记两个 PDF、主 TeX 和编译支持文件的相对路径。

## Key Decisions

1. `company` 对应深势科技 AI4S，`university` 对应港科大特殊教育；两份均沿用原简历内容，不重写经历。
2. 采用 11pt 模板字号和单页布局；只保留个人照片，不使用示例 Logo 或模板页脚。
3. 当前 Windows 环境创建符号链接需要管理员权限，因此用目录联接指向模板字体、`cv/assets` 和 `cv/fonts`。用 `.gitignore` 避免 Git 将联接目标识别为重复资源文件。
4. 输出 PDF 恰为 1 页；抽取文本中电话、邮箱、主页均可检出，且没有到岗时间或模板示例占位信息。
