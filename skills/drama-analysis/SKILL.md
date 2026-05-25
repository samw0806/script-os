---
name: drama-analysis
description: 爆款拆解 / 已有剧本诊断。当用户带来红果/抖音/快手爆款片段、小说章节、IP 概念，或现成剧本草稿要诊断时使用。回答的核心问题：『为什么观众会继续看』。合并了钩子分析、反转分析、情绪曲线、节奏、揭秘节奏五种诊断角度。产出 analysis.json。
---

# drama-analysis

爆款拆解 / 剧本诊断的 cognition skill。**不写剧情**，只回答**"为什么观众会继续看"**。

## 输入

- 一段爆款剧本片段 / 整段对白
- 一段小说章节
- 一份 IP 概念 pitch
- 用户已有的 draft 剧本要诊断

## 输出

写到 `projects/<slug>/state/analysis/<id>.json`（默认 id = `main`）；schema 见 [analysis.json](../../schemas/analysis.json)。

必填字段：`id, source_kind, hook_structure, reveal_schedule, emotional_wave, pacing_notes, reusable_patterns`。

## 工作流

### 1. 读上下文
- MCP `get_project_status` 看是不是首次拆解
- 如果用户带的是文本素材，直接拆；如果指定要诊断已有 artifact，用 `load_artifact` 读

### 2. 拆解（必读 references）
- [hook-patterns.md](references/hook-patterns.md) — 钩子分类
- [reversal-patterns.md](references/reversal-patterns.md) — 反转类型
- [emotion-curve.md](references/emotion-curve.md) — 情绪波浪
- [pacing.md](references/pacing.md) — 节拍密度
- [reveal-patterns.md](references/reveal-patterns.md) — 揭示节奏
- [short-drama-tropes.md](references/short-drama-tropes.md) — trope 大类

每识别一个模式，**必须用 references 里的 `snake_case_id` 作为 kind/name 字段值**，确保后续 rewrite-trope 能根据 id 反查。

### 3. 写入草稿
直接用 Write 工具写到 `projects/<slug>/state/analysis/main.json`。
hook 会自动校验 schema + 拒绝写入视觉层字段（camera/lens/framing 等）。
**必填 `id` 字段**（hook 强校验）。

### 4. 预检（可选但推荐）
草稿写好前先用 MCP `validate_draft(artifact_type="analysis", payload=...)` 跑一次干净检查；过了再 Write。

### 5. 留痕
做了非显然的判断（如选择把某段反转归类为 identity_reveal 而不是 misunderstanding_burst），用 MCP `log_decision` 写一条理由进 audit。

## 输出范例

参考 [few-shot/](few-shot/) 目录（如有）。每份 few-shot 包含：input 素材片段 + 对应的 analysis.json。

## 绝对不做

- ❌ 写镜头 / 镜位 / 分镜——视觉层
- ❌ 直接给"改进建议"——那是 reviewer 的事
- ❌ 写完不预检直接 Write 一个明显违规的 payload——浪费 hook 拦截一轮
- ❌ 编造识别到的"模式名"——必须从 references 里取或用通用术语

## 风格

干、准、紧。每条 hook/reveal 一句话讲清是什么、强度多少。**不展开剧情**。
