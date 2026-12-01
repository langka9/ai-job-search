---
title: Confidentiality-preserving rewrite of work-portfolio summary documents
date: 2026-07-24
category: conventions
module: "documents/references (work-portfolio summaries)"
problem_type: convention
component: documentation
severity: medium
applies_when:
  - "Rewriting or editing a work-portfolio summary in documents/references/*_work/ that describes work done for a confidential employer"
  - "A directory README or written policy restricts disclosure (e.g. technologies and methods only, never specific business)"
  - "Deciding what to remove versus keep when sanitizing an existing summary document"
  - "Folding user-supplied replacement text (including raw speech-to-text dumps) into a polished summary"
  - "Verifying that a rewritten summary no longer leaks removed identifiers"
symptoms:
  - "Existing summary contained microservice port numbers, vendor names, and toolchain identifiers traceable to the confidential employer"
  - "Tech-stack section enumerated concrete frameworks instead of transferable methodology skills"
  - "User-provided replacement source arrived as raw speech-to-text with duplicated trailing paragraphs and transcription errors"
root_cause: inadequate_documentation
resolution_type: documentation_update
related_components:
  - "development_workflow"
tags:
  - "confidentiality"
  - "portfolio-summary"
  - "document-rewrite"
  - "abstraction-boundary"
  - "sanitization"
  - "grep-verification"
  - "speech-to-text-cleanup"
  - "internship-work"
---

# Confidentiality-Preserving Rewrite of a Work-Portfolio Summary

## Context

This repo keeps per-project portfolio summaries under `documents/references/*_work/` (e.g. `internship_work/ShenzhenIndexTech.md`). These summaries are the canonical input for future sessions: the workflow rule in CLAUDE.md says they are always read first, and CVs/cover letters are generated from them. One directory (`internship_work/`) covers an internship at a confidential company, and its README states the confidentiality policy explicitly: only technologies and methods may be described, never specific business ("只能介绍我使用的技术和方法，不能涉及具体的业务").

Over time the summary had drifted far past that policy line. It contained microservice port assignments (8000/8001/8002), the exact EDA toolchain (KiCad, iBOM, iSch, InteractiveHtmlBom, ecad-viewer), LLM vendor names (DashScope, Dify), full stack lists (FastAPI/React/Redis/PostgreSQL and more), and business-domain vocabulary (PCB, 原理图). The owner asked for a rewrite that keeps the same logical content — what the work streams actually did and why the design choices were made — but restated at a safe abstraction level. The replacement substance came from the user as raw speech-to-text notes describing two work streams (SYS: LLM workflow generating design documents from requirements; REVER: LLM+tool hybrid rule-checking of electrical files). The gap this procedure fills: there was no established, repeatable way to perform such a rewrite without either leaking detail (abstraction too weak) or erasing demonstrable competence (abstraction too aggressive), and no verification habit to prove the result is clean.

## Guidance

For new technical work that crosses the established confidentiality boundary, preserve the sequence of decisions at the generic-method level: describe requirement decomposition, staged retrieval of objects and relationships, metadata-based reconstruction, and layout optimization without naming the underlying product, domain, or internal project. Apply the same abstraction to both languages of a public profile and to CVs, then check all outputs against the prohibited-term inventory.

Follow these steps in order when rewriting a portfolio summary for confidentiality.

1. **Locate the confidentiality policy before touching anything.** The directory README of the `*_work/` folder is the policy source of truth. Read it and treat its wording as a hard constraint, not a style preference. Here: technologies and methods yes, specific business no.

2. **Treat user-authored replacement text as the pre-approved safety boundary.** When the user supplies the substance of the rewrite (here, descriptions of the SYS and REVER work streams), that text defines exactly which details are safe: whatever the user themselves chose to include (e.g. "5 modules", "两三万行" / 20-30k lines, 电气/electrical domain terms, Mermaid, JSON) is kept as-is. Do not re-abstract numbers or terms the user deliberately left concrete, and do not add back specifics from the old file or any other source. Clean up the language, restructure for readability — but the information content is frozen at what the user wrote.

   **The boundary is revisable downward — the user's latest instruction wins.** Later the same day, the user tightened the boundary: even the domain noun 电气 (electrical) was replaced with generic 业务 (business) wording throughout, 元器件 was generalized to 被修改的部分, and "面向电气/硬件设计领域" became simply "AI辅助设计平台". Generic engineering-math terms (拓扑关系/位置关系, topology/position) survived — they carry no domain signal. Lesson: after each tightening pass, re-run the removed-term grep with the expanded inventory (e.g. `电气|硬件|元器件|原理图|PCB|电路|芯片|信号|电压|电流|功耗|EDA`), and never treat an earlier approval as permission to keep a detail the user has since removed.

3. **Do NOT re-read confidential source files during the rewrite.** The original detailed source (here `深圳指数科技有限公司工作代码.txt`) was deliberately not opened. Re-reading confidential material mid-rewrite creates a pull to "restore accuracy" by re-importing exactly the details being removed. Work from the old summary (to know what to delete) plus the user's replacement text (to know what to write), nothing else.

4. **Preserve verbatim any section the user mandates.** The user required the "vibe coding" section to stay untouched; it was kept word-for-word (only renumbered 5→3 after sections above it were removed). Generic groupings inside a mandated section, such as "三个微服务" (three microservices) without ports or framework names, are acceptable when the user has explicitly accepted them. A user mandate overrides the abstraction instinct.

5. **Convert concrete tech-stack lists into methodology-skill statements.** A list like "FastAPI, React, Redis, PostgreSQL, KiCad, DashScope" demonstrates nothing transferable and leaks vendor/architecture facts. Rewrite it as the competence the stack exercised: "LLM工作流设计与编排" (LLM workflow design and orchestration), requirements engineering, knowledge-base retrieval tiering (small KB → direct prompt injection; large KB → RAG), cross-model validation, programmatic pre-check + LLM hybrid checking, intermediate data format design, incremental processing. When in doubt about the abstraction level, ask the user a blocking question rather than guessing — here the user confirmed both the methodology-skills framing and the decision to keep the original detail level (not further generalizing numbers).

6. **Build a removed-term inventory and grep the final file to verify zero leakage.** Enumerate every term the rewrite must eliminate — tool names, vendor names, ports, framework names, business nouns — and run a case-insensitive grep over the finished file. Zero matches is the pass condition; "I rewrote those sections" is not evidence.

7. **Cross-check every logic point of the source material against the rewrite.** Number the logic points in the user's source text (here: 11 points for SYS, 8 points for REVER) and verify each one survives in the final document. Abstraction must not silently drop a design decision; the point of the rewrite is to keep the reasoning while removing the identifiers.

8. **For speech-to-text input, use the user's own structure as the skeleton.** Raw dictation arrives with duplicated trailing paragraphs and transcription errors. Use the user's own organized numbered lists and headings as the document skeleton, drop the duplicated trailing text, and fix transcription errors using the user's own annotations or corrections (here "门妹" was a mis-transcription of Mermaid). Do not invent structure the user did not imply.

9. **Close with a confidentiality statement in the document itself.** Replace any process-metadata footer with a one-line statement such as "本摘要按保密要求撰写，仅描述工作方法与设计思路，不涉及具体项目信息。" so future readers (human or agent) know the abstraction level is deliberate, and record the task in `memory/` per repo convention.

## Why This Matters

Portfolio summaries sit upstream of every job application this repo produces. The CLAUDE.md workflow makes them the first thing read for any task touching past work, and CVs, cover letters, and interview talking points are generated from them. If a summary leaks confidential architecture, toolchain, or vendor details, those details propagate silently into application documents sent to outside companies — a confidentiality breach that is hard to notice precisely because it is factually accurate. The summary is the single point where the leak can be stopped cheaply.

The opposite failure is equally real: abstraction so aggressive that only generic claims remain ("worked on LLM systems") erases the demonstrable competence the portfolio exists to evidence. Methodology-level restatement is the sweet spot — "decompose complex design into small generate-and-verify nodes so errors don't accumulate" and "programmatic pre-check for quantitative criteria with the pre-check code itself injected into the prompt" prove senior engineering judgment without naming a single vendor, port, or product. The user's own replacement text, treated as the safety boundary, is what keeps the rewrite on that line instead of oscillating between the two failure modes.

## When to Apply

- Any rewrite or update of a file under `documents/references/*_work/` whose directory README imposes confidentiality limits, or that covers work done under NDA or at a confidential employer.
- Any summary that has drifted: grep for concrete identifiers (ports, vendor/product names, internal tool names, business nouns) and treat hits as drift to fix.
- Any task where the user provides raw material as speech-to-text: expect duplicated trailing paragraphs and transcription errors; use the user's own organized lists as the skeleton.
- Any situation where the user supplies replacement content for a sensitive document: treat that content as the pre-approved boundary — clean its language, never re-abstract its details, never add specifics from other sources.

## Examples

**Architecture description — before (leaking):**

> 开发并维护三个FastAPI后端微服务：主应用(L4, port 8000)、系统设计服务(SYS, port 8001)、KiCad审查服务(REVER, port 8002)……

**After (methodology-level):** the same fact pattern becomes bullets describing the design approach — an LLM workflow that guides requirement granularity from coarse to medium through dialogue, assumes a minimum system, decomposes it orthogonally into 5 modules, generates per-module assumptions from electrical rules, then aggregates with two-level checking (parameter compliance + original-requirement satisfaction). The core idea survives verbatim in spirit: decompose complex design into small generate-and-verify nodes so errors don't accumulate. No framework, no ports, no service names.

**Tech-stack list — before (leaking):**

> 技术栈：KiCad, iBOM, iSch, InteractiveHtmlBom, ecad-viewer, DashScope, Dify, FastAPI, React, Redis, PostgreSQL …

**After (methodology-skill bullets, as actually written in the summary):**

> - **LLM工作流设计与编排：** 将复杂设计/校验过程拆分为多节点"生成-校验"pipeline，逐节点控制质量，避免误差累积
> - **知识库检索分级策略：** 小规模知识库直接Prompt注入上下文、大规模知识库RAG检索
> - **Prompt工程：** 跨模型交叉校验（避免同模型自校的模式坍塌）、预检代码注入Prompt提升判断鲁棒性
> - **程序化预检 + LLM混合校验：** 量化计算交由程序完成，模型负责自校验与判断
> - **中间数据格式设计：** 参数提取为JSON、连接关系用Mermaid等格式表达，解决超长文本输入的正确率与超时问题
> - **增量处理：** 基于拓扑/位置关系的辐射式影响分析，只重检受影响部分

**Mandated verbatim section:** the vibe-coding section was kept word-for-word, including its generic "三个微服务" phrasing — acceptable because the user explicitly mandated and accepted it; only its section number changed (5→3).

**Verification command (removed-term inventory grep):**

```bash
grep -inE 'KiCad|iBOM|iSch|DashScope|Dify|FastAPI|8000|8001|8002|PostgreSQL|React|Redis|PCB|原理图|InteractiveHtmlBom|ecad-viewer|ChromaDB|IndexedDB|SQLAlchemy|Pydantic|Uvicorn|Vite|Bun|Docker|pytest|MySQL|JWT|SSE' \
  documents/references/internship_work/ShenzhenIndexTech.md
```

Pass condition: zero matches. Companion check: number the user's source logic points (SYS 11, REVER 8) and confirm each appears in the rewritten file.

**Speech-to-text cleanup:** the raw input ended with duplicated trailing paragraphs and contained "门妹" (mis-transcription of Mermaid). The cleanup kept the user's own numbered lists and headings as the skeleton, dropped the duplicates, and applied the user's own correction — adding no content and removing none of the user's logic points.

## Related

- [docs/solutions/conventions/conda-env-knowledge-mgmt.md](conda-env-knowledge-mgmt.md) — knowledge-management conventions this learning participates in (memory/ records, docs/solutions/, CONCEPTS.md)
- [memory/2026-07-23-work-portfolio-summaries.md](../../../memory/2026-07-23-work-portfolio-summaries.md) — established the summary-file convention and template this rewrite followed
- [memory/2026-07-24-shenzhenindextech-sys-rever-rewrite.md](../../../memory/2026-07-24-shenzhenindextech-sys-rever-rewrite.md) — per-task record of the exact task this learning generalizes
- `documents/references/internship_work/README.md` — the confidentiality policy source ("只能介绍我使用的技术和方法，不能涉及具体的业务")
- CLAUDE.md "Work Portfolio Reference Rule" — governs how summary files are consumed (read summary first)
