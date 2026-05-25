---
name: character-design
description: 人设 + 关系张力设计。当用户说"帮我设计男一和女主的关系"、"这个反派太扁平"、"加一个忠犬男二"、"主角的隐藏身份怎么揭"时使用。核心信念：人设服务于关系冲突，关系服务于爽点释放。产出 characters.json：人物 surface/real/flaw/drive 四件套 + 关系图 + 隐藏身份。
---

# character-design

人设 + 关系张力设计。**人设服务于关系冲突，关系服务于爽点释放**。

## 输入

- 一份 `analysis` 或 `rewrite_seed`（必须前置）
- 可选：用户对某个角色的额外要求（"主角要是个外卖小哥""女主要冷艳"）

## 输出

`projects/<slug>/state/characters/<id>.json`（默认 id=main）— schema: [characters.json](../../schemas/characters.json)

每个人物必须有：
- `char_id`（C01, C02, ...）
- `surface` 外界看到的表象
- `real` 真实身份/内核
- `flaw` 致命缺陷或软肋
- `drive` 驱动力/目标
- `role_in_payoff` 在爽点结构中的功能（必须从 enum 取）

外加 `relationship_map`：人物之间的张力网。

## 工作流

### 1. 拉前置
- MCP `load_artifact("analysis")` 或 `load_artifact("rewrite_seed")`
- 重点看：`reusable_patterns`、`payoff_machine` → 这是爽点机制，人设要服务它

### 2. 设计人物（必读 references）
- [character-archetype.md](references/character-archetype.md) — 短剧典型原型（落魄战神、隐藏继承人、扮猪吃老虎女主、绿茶反派、忠犬男二 等）的 surface/real/flaw/drive
- [relationship-tension.md](references/relationship-tension.md) — 关系张力类型（压迫/误会/亏欠/血缘/痴迷 等）
- [hidden-identity.md](references/hidden-identity.md) — 隐藏身份套路与揭示节奏

### 3. 角色数量

短剧典型 6-12 个有名字的角色：
- 1 个主角
- 1 个核心对手（多是 antagonist_pressure）
- 1-2 个核心助力（ally_release / mirror）
- 2-4 个张力源（trigger / obstacle）
- 1-2 个反派
- 0-2 个 comic_relief / background

**不要堆角色**——每个角色都必须在 payoff 结构中有功能。

### 4. 设计关系
- 每对关键关系都要有 `kind`（enum 里取）+ 一句话 `tension`
- 标注 `secret_to`：哪些秘密对哪些角色保密
- 验证：每个关键人物至少有 2 条关系连出去；孤立角色删掉

### 5. 隐藏身份
对每个有 `hidden_identity` 的角色，确认：
- 揭示给谁（reveal_schedule 字段在 outline 里，这里只标 hidden 是什么）
- 揭示后能引爆什么爽点机制
- 揭示前的伏笔在哪些关系里铺

### 6. 预检 + Write
MCP `validate_draft(artifact_type="characters", payload=...)` 跑一遍，过了再 Write 到 state/characters/main.json。
hook 会校验所有 char_id 模式（^C[0-9]+$）+ 拒绝镜头字段。

### 7. 留痕
比如"我把女主从恋爱脑改成事业型，因为对位的男主太强势"——用 `log_decision` 写进 audit。

## 绝对不做

- ❌ 写剧情场景——交给 episode-writing
- ❌ 编排集数——交给 long-arc-planning
- ❌ 设计镜头怎么拍——视觉层
- ❌ 给某个角色"安排他在第 5 集死"——那是 outline 的事
- ❌ 角色超过 15 个；超过就是堆，不是设计
- ❌ 让任何 character.role_in_payoff = "background" 的角色出现在 relationship_map 里——background 应该没关系

## 与下游交接

`outline.episode_beats` 会引用 char_id；`episode.characters_appearing` 也会引用。所以 **char_id 一旦发布（release_ready）就不能改名**。要重命名只能新增 character（C13, C14...）。
