# Search Queries for Job Scraper

<!-- Populated by /setup on 2026-07-25.市场:中国大陆,主渠道 BOSS直聘 + 实习僧(用户选定);目标:实习岗位,北京或远程。 -->

## Installed portal CLIs (primary for `/scrape`)

`/scrape` discovers every portal skill under `.agents/skills/*/SKILL.md` and runs its CLI first. Shipped country-agnostic CLIs include `linkedin-search` and `freehire-search`; Danish demos and any skill you add with `/add-portal` are included the same way. You do **not** need a matching `site:` line below for those CLIs to run.

> **中国市场注意(2026-07-25):** 随仓库附带的丹麦门户演示(Jobindex/Jobbank/Jobdanmark/Jobnet)与本市场无关,`/scrape` 跑到它们时跳过即可(无需删除)。`linkedin-search` 可保留——外企与研究院岗位仍有信号。BOSS直聘与实习僧目前**没有** CLI;它们的反爬较强,建议后续用 `/add-portal` 为 BOSS直聘 生成专用门户技能,在此之前以下方 `site:` WebSearch 查询为主渠道,公司官网/公众号(如「追光计划」类项目)为补充渠道。

The `site:` query templates in this file are the **WebSearch fallback** — for portals without a CLI, company career pages, or when a CLI fails.

## Search Sites

Primary (用户选定的国内平台):
- **zhipin.com (BOSS直聘)** - 国内实习/校招主渠道
- **shixiseng.com (实习僧)** - 实习生垂直平台
- **linkedin.com/jobs** - 外企、AI Lab、研究院岗位(次要渠道);also covered by `linkedin-search` CLI

Secondary (company career pages via Google):
- 目标公司官网/官方公众号的招聘页与专项计划(如深势科技「追光计划」)——此类项目往往只在官方渠道发布
- Direct Google searches with `site:` filters for known target companies

## Query Categories

Queries are grouped by priority. Each query should be combined with your location terms (北京 / 远程) where the site supports it. 中文岗位用中文关键词;外企岗位可加英文关键词。

### Priority 1: AI4S 算法(主攻方向)

These match your strongest and most desired career direction (药物发现 / 科学计算 / AI for Science)。

```
site:zhipin.com "AI4S" OR "AI for Science" 实习 北京
site:zhipin.com "药物发现" OR "药物研发" 算法 实习
site:shixiseng.com "虚拟筛选" OR "分子生成" OR "计算化学" 算法
site:shixiseng.com "AI for Science" OR "科学智能" 实习
site:linkedin.com/jobs "AI for Science" OR "drug discovery" intern China
```

目标公司官网直投清单(AI4S 方向,定期人工检查):深势科技(已投「追光计划」二期)、晶泰科技 XtalPi、百图生科 BioMap、英矽智能 Insilico Medicine。

### Priority 2: LLM 应用 / AI Agent

These match your LLM workflow and multi-agent experience (SYS/REVER + ICMLC 一作)。

```
site:zhipin.com "大模型" 算法 实习 北京
site:zhipin.com "AI Agent" OR "智能体" 实习
site:shixiseng.com "LLM" OR "RAG" OR "Agent" 实习
site:shixiseng.com "LangGraph" OR "多智能体" OR "prompt工程" 
site:linkedin.com/jobs "LLM" OR "AI agent" intern Beijing
```

### Priority 3: 生成模型 / 计算机视觉

Adjacent roles matching your research main line (扩散模型 / 图像生成 / AIGC)。

```
site:zhipin.com "图像生成" OR "扩散模型" 实习
site:zhipin.com "AIGC" 算法 实习 北京
site:shixiseng.com "计算机视觉" 算法 实习
site:shixiseng.com "diffusion" OR "生成模型" 实习
```

### Priority 4: Broader Technical / 通用算法

Wider net for general technical roles (通用算法实习、研究助理、数据科学)。

```
site:zhipin.com "算法实习生" 机器学习 北京
site:zhipin.com "数据科学" OR "数据分析" 实习 北京
site:shixiseng.com "研究助理" OR "算法工程师" 实习
site:linkedin.com/jobs "machine learning intern" Beijing
```

## Location Filter

When evaluating results, verify the job location matches the candidate's hard constraint (博士在读,2028.06 预计毕业,不支持 relocation):
- **北京** - ideal(全部区域可接受;标注通勤时间的岗位优先)
- **远程 / 可远程实习** - acceptable
- **深圳、上海、杭州等外城市** - FAIL(在读期间不支持);例外:若为旗舰级专项计划(追光计划同级),标注出来交用户决定,不直接丢弃
- 要求长期驻场/出差的岗位 - FAIL(deal-breaker)

## Date Filter

Only include jobs posted within the last 14 days, or with an application deadline that has not yet passed. If a posting date cannot be determined, include it but flag as "date unknown".

> 实习岗位特殊性:专项计划(如「追光计划」)有固定批次窗口,看到即提示用户,不受 14 天规则过滤;日常实习岗按 14 天规则执行。

## Adapting Queries

If the user specifies a focus area, select queries from the matching category and also generate 2-3 custom queries for that focus. For example:
- "/scrape [focus_area]" -> relevant category queries + custom focus-specific queries
