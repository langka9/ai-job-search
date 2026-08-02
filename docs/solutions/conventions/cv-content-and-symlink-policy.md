---
title: CV 内容约束与 per-job 资源软链接策略
date: 2026-07-29
category: conventions
module: cv
problem_type: convention
component: cv
severity: medium
applies_when:
  - "为深圳指数科技有限公司项目撰写或修改 CV、求职信、个人主页描述"
  - "创建新的 cv/<company>_<role>/ 子目录并配置 assets/fonts"
  - "发现 cv/<job>/assets 或 fonts 被云同步工具展平为普通目录"
tags:
  - "cv"
  - "symlink"
  - "baidusyncdisk"
  - "index-tech"
  - "wording-policy"
  - "claude-code"
  - "assets"
  - "fonts"
---

# CV 内容约束与 per-job 资源软链接策略

## Context

本仓库为同一位候选人维护多份岗位定制简历，目录结构为 `cv/<company>_<role>/`。简历与主页素材（照片、字体）在 `cv/assets/` 和 `cv/fonts/` 中共享。实际操作中发现两类反复出现的问题：

1. **表述过细**：深圳指数科技有限公司（Shenzhen Index Technology）的项目描述中出现了 `参数→JSON、连接关系→Mermaid`、`小库 Prompt 注入 / 大库 RAG 检索` 等实现细节。面试官可能因此认为工作过于简单。
2. **资源复制**：`cv/<job>/assets` 和 `cv/<job>/fonts` 多次被复制成真实目录（BaiduSyncdisk 同步可能把软链接展平），导致每个岗位目录冗余约 34MB 字体文件，且与共享主副本不同步。

## Guidance

### 1. 指数科技项目表述

在 CV、求职信、个人主页中描述指数科技项目时，**不得**使用以下直白实现细节：

- `参数→JSON、连接关系→Mermaid`
- `小库 Prompt 注入 / 大库 RAG 检索`
- 任何 Claude Code 提及（如「以 Claude Code 为核心开发工具」「Claude Code 三层知识工程」）——该技术细节太直白，会让面试官觉得工作很简单

应使用概括性表述，例如：

- 「中间格式转换」替代 `参数→JSON、连接关系→Mermaid`。
- 「结合知识库检索（RAG）增强方案生成」替代 `小库 Prompt 注入 / 大库 RAG 检索`。
- 删除 Claude Code 表述后，聚焦系统方法论本身（工作流拆分、校验机制、影响分析），或用量化结果补位（如「支撑两万行级业务文件的可靠校验」）。

注意：这与 CLAUDE.md 中「agentic coding 须具名 Claude Code」的一般要求是例外关系——仅指数科技项目描述豁免，其他公司/项目不受影响。

### 2. per-job 资源目录

每个 `cv/<job>/` 目录下的 `assets` 和 `fonts` 必须是指向 `cv/assets` 和 `cv/fonts` 的**符号链接**，不得复制。操作步骤：

```powershell
# 在仓库根目录执行
$jobs = @('dp_technology_ai4s','hkust_special_education','nature_ai_lab_ra')
$base = "D:\BaiduSyncdisk\code\MyDemo\ai-job-search"
foreach ($job in $jobs) {
    Remove-Item -Recurse -Force "cv\$job\fonts"
    Remove-Item -Recurse -Force "cv\$job\assets"
    New-Item -ItemType SymbolicLink -Path "cv\$job\fonts" -Target "$base\cv\fonts"
    New-Item -ItemType SymbolicLink -Path "cv\$job\assets" -Target "$base\cv\assets"
}
```

验证：

```powershell
Get-Item cv\*\fonts | Select-Object FullName, LinkType
Get-Item cv\*\assets | Select-Object FullName, LinkType
```

`cover_letters/<company>_<role>/` 同理，但需要的是 `cover.cls`（**文件**链接）和 `OpenFonts`（**目录**链接）两个符号链接，指向 `cover_letters/` 下的同名主副本：

```powershell
$base = "D:\BaiduSyncdisk\code\MyDemo\ai-job-search\cover_letters"
foreach ($job in @('<company>_<role>')) {
    New-Item -ItemType Directory -Force "$base\$job"
    New-Item -ItemType SymbolicLink -Path "$base\$job\cover.cls" -Target "$base\cover.cls"
    New-Item -ItemType SymbolicLink -Path "$base\$job\OpenFonts" -Target "$base\OpenFonts"
}
```

### 3. 同步后检查

`.gitignore` 已忽略 `cv/*/fonts` 和 `cv/*/assets`。每次发现目录变回普通文件夹时，执行上述删除+重建流程。

## Why This Matters

- **面试印象**：过细的工具链描述会弱化对「系统设计、方法论、工程判断」的呈现。
- **仓库体积**：复制字体目录会让每个岗位目录增加约 34MB，且后续更新照片/字体时容易遗漏某个副本。
- **可维护性**：软链接确保所有岗位 CV 始终使用同一份素材主副本，修改一处即可全局生效。

## When to Apply

- 新建岗位 CV 子目录时。
- 修改涉及指数科技项目的任何对外文档（CV、求职信、主页）时。
- 拉取/同步后发现 `cv/<job>/assets` 或 `fonts` 变成普通目录时。

## Examples

### 表述改写示例

| 不推荐 | 推荐 |
|---|---|
| 中间格式转换（参数→JSON、连接关系→Mermaid）化解... | 中间格式转换化解... |
| 按知识库规模分级匹配方案（小库 Prompt 注入 / 大库 RAG 检索）... | 结合知识库检索（RAG）增强方案生成... |
| 全程以 Claude Code 三层知识工程驱动开发 | 以中间格式转换支撑两万行级业务文件的可靠校验 |

### 软链接验证示例

```powershell
PS> (Get-Item cv\nature_ai_lab_ra\fonts).LinkType
SymbolicLink
```
