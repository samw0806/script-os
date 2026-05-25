---
name: rewrite-trope
description: 工业化类型迁移 / 爆款换皮。当用户说"拿这套战神套路做一个豪门女频版"、"男频改女频"、"复仇剧改甜宠"、"商战改校园"时使用。核心是保留爽感机制（爽点结构、情绪波浪、揭示节奏），替换题材/人设/关系/行业。不是同义改写。产出 trope_mapping.json + rewrite_seed.json。
---

# rewrite-trope

工业化类型迁移的 cognition skill。**保留爽感机制，替换表层**。

## 关键区别

| 不是 | 而是 |
|---|---|
| 改名字、换地名、换台词 | 保留爽点结构 + 全方位替换题材/人设/关系/行业 |
| "你也来一个" | 爽点机制 → 工业化复用，外壳全换 |

## 输入

- 一份 `analysis`（必须前置）— 源类型的爆款拆解
- 目标 vertical（用户指定，如"女频/豪门"、"古风/修真"）
- 可选：目标平台（红果 / 抖音 / 快手）

## 输出

两份 artifact：

1. `projects/<slug>/state/trope_mapping/<id>.json`（默认 id=main）— schema: [trope_mapping.json](../../schemas/trope_mapping.json)
2. `projects/<slug>/state/rewrite_seed/<id>.json`（默认 id=main）— schema: [rewrite_seed.json](../../schemas/rewrite_seed.json)

`rewrite_seed` 是给后续 `character-design` / `long-arc-planning` 喂的种子。

## 工作流

### 1. 拉前置
- MCP `load_artifact("analysis")` 读源拆解
- 读 `reusable_patterns`、`hook_structure`、`reveal_schedule`——这些是要保留的机制

### 2. 类型迁移（必读 references）
- [trope-mapping-catalog.md](references/trope-mapping-catalog.md) — 战神→豪门 / 赘婿→真假千金 / 复仇→甜宠 等经典对应
- [male-to-female.md](references/male-to-female.md) — 性别向之间的爽点机制差异与转换
- [similarity-risk.md](references/similarity-risk.md) — 相似度风险评估

### 3. 写 trope_mapping.json
源类型 → 目标类型的逐元素映射：
- 角色对应（战神 → 豪门继承人）
- 关系对应（被入赘家欺辱 → 被未婚夫家奚落）
- 行业对应（修真 → 商战）
- 信物对应（族谱 → 集团股份）

每条 mapping 必须带 `function` 字段：这个元素在爽点结构中起什么作用。

### 4. 评估相似度风险
- 看 mapping.from/to 的具体度——越具体相似度风险越高
- 如果保留了源剧的标志性桥段（标志性反转、标志性台词），similarity_risk.level 至少 medium
- 写 mitigation：怎么再变化避开抄袭质疑

### 5. 写 rewrite_seed.json
从 mapping 凝练出可执行的种子：
- premise（一句话剧情前提）
- lead_setup（主角 surface + hidden_truth，**注意：这不是完整人设**，完整人设是 character-design 的事）
- core_conflict（中长线核心冲突）
- payoff_machine（爽点机器，列 3-5 个，对应 reusable_patterns）

### 6. 预检 + Write
两份都用 MCP `validate_draft` 先跑；过了再 Write。

### 7. 留痕
迁移过程中的关键创作判断（如"为什么把男频"绝地反击"映射成女频"被错爱后真身揭示"），用 `log_decision` 写进 audit。

## 绝对不做

- ❌ 没拿 analysis 就开始映射——前置必须
- ❌ 写完整人设——交给 character-design
- ❌ 编排集数 / outline——交给 long-arc-planning
- ❌ 写具体场景对白——交给 episode-writing
- ❌ 把源剧的具体桥段一字不差搬过来——这会触发 similarity_risk.level=high

## 与 character-design 的交接

rewrite_seed.lead_setup 只是种子草图；character-design 拿这个种子做完整 4 件套（surface/real/flaw/drive + role_in_payoff + 关系网）。
