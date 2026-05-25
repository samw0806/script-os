---
name: long-arc-planning
description: 长线结构设计。当用户说"出一个 80 集的大纲"、"前 10 集每 3 集一个高潮"、"主线分几幕"、"反转应该放第几集"时使用。设计 20/40/80/100 集的阶段性高潮、reveal 节奏、cliffhanger 分布、单集 beats。不是简单分集标题，不是普通 outline。产出 outline.json。
---

# long-arc-planning

长线结构设计。**不是分集标题，不是普通 outline，是阶段性高潮 + reveal 节奏 + cliffhanger 分布**。

## 输入

- 一份 `characters`（必须前置）
- 可选：用户指定的集数、单集长度、目标平台

## 输出

`projects/<slug>/state/outline/<id>.json`（默认 id=main）— schema: [outline.json](../../schemas/outline.json)

必填：
- `total_episodes`
- `act_structure` —— 幕结构，每幕承担什么 spine + peak_beat
- `reveal_schedule` —— 秘密何时揭示给谁
- `cliffhanger_schedule` —— 每集末钩子
- `episode_beats` —— 每集 3-8 个 beat（不是完整剧情）

## 工作流

### 1. 拉前置
- MCP `load_artifact("characters")` 读完整人设 + 关系图
- 如有 analysis / rewrite_seed，也读一下 payoff_machine

### 2. 决定结构参数（必读 references）
- [episode-length-conventions.md](references/episode-length-conventions.md) — 平台/格式对应的集数与单集长度
  - 红果竖屏：80-100 集 × 1-2 分钟
  - 抖音/快手：30-60 集 × 1 分钟
  - 横屏短剧：20-40 集 × 8-15 分钟
- [act-structure.md](references/act-structure.md) — 短剧幕结构（前 3 集定生死 + 中段拐点 + 末段爆发）
- [cliffhanger-cadence.md](references/cliffhanger-cadence.md) — 钩子投放节奏

### 3. 设计 act_structure
3-5 幕。每幕有：
- `act`：名字
- `episodes`：范围（如 "E01-E10"）
- `spine`：这幕的主线驱动力
- `peak_beat`：这幕的阶段性高潮

**前 3 集** = 第一幕的开场，必须有强钩子 + 关系矩阵铺好 + 至少一个 reveal 预埋。

### 4. 设计 reveal_schedule
每个 hidden_identity 都要有 reveal 时机：
- `episode` — 在第几集
- `secret_id` — 对应哪个角色的 hidden_identity 或自定义 secret
- `revealed_to` — 给观众？给角色 A？还是错位（观众早知道，角色 A 在 E15 才知道）

**关键秘密永远比观众预期晚 1-2 集再揭**——晚一点更爽。

### 5. 设计 cliffhanger_schedule
- 每集末必有钩子
- 每 3-5 集来一个大钩子（关键 reveal、关键反转、关键背叛）
- 钩子 `kind` 字段优先用 references 里的命名（identity_reveal_threat / humiliation_setup / betrayal）

### 6. 设计 episode_beats
每集 3-8 个 beat。**beat ≠ 场景 ≠ 对白**——beat 是结构功能：
- "男主第一次正式面对未婚妻家族"
- "女主发现男主和前未婚妻有联系"
- "反派埋下未来杀招"

不要写"男主说...，女主回答..."——那是 episode-writing 的事。

### 7. 预检 + Write
MCP `validate_draft(artifact_type="outline", payload=...)` 跑过；Write 到 state/outline/main.json。

### 8. 留痕
长线决策（如"为什么把第一个大反转放在 E15 而不是 E08"），用 `log_decision` 写进 audit。

## 绝对不做

- ❌ 写场景对白——episode-writing 的事
- ❌ 写镜头分镜——视觉层
- ❌ 让某 episode 出现的角色不在 characters.json 里——一致性破坏
- ❌ 让 reveal_schedule 引用不存在的 secret_id——引用必须可解析
- ❌ 写到太细以至于 episode-writing 没空间发挥——beat 是骨架不是肉

## 与下游 episode-writing 的交接

每个 episode_beats 条目都会被 episode-writing 展开成一集 markdown。所以 beat 数量和粒度要可执行（3-8 个/集，每个一句话）。

## 关于 promote_to_release

outline 在 episode-writing 启动前**强烈建议** promote 到 release_ready。draft 状态的 outline 改一改，所有依赖它的 episode 都要重写。advisor 会提醒，但最终决定在用户。
