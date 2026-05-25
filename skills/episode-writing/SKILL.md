---
name: episode-writing
description: 单集展开。当用户说"写第 7 集"、"展开 E15"、"按 outline 的 beats 出剧本"时使用。根据 long-arc-planning 的 episode_beats 展开成单集 markdown——场景、对白、动作、结尾钩子。绝不写镜头分镜，那是视觉层。产出 episodes/E<nn>.md。
---

# episode-writing

单集场景 / 对白 / 动作的 cognition skill。**严格按 outline 的 beats 展开**，不重设计长线、不写镜头。

## 输入

- `outline`（**release_ready** 强烈建议；draft 也行，但要警告用户后续可能返工）
- `characters`
- 用户指定的集号（E07 / E15 / ...）

## 输出

`projects/<slug>/state/episodes/E<nn>.md` —— Markdown 形式。

可选附带 sidecar `episodes/E<nn>.json` 存 metadata（schema: [episode.json](../../schemas/episode.json)），但不强制。

## 工作流

### 1. 拉前置
- MCP `load_artifact("outline")` 读 episode_beats[E<nn>]
- `load_artifact("characters")` 读 characters_appearing
- 如果上一集 / 下一集已存在，`load_artifact("episode", "E<nn-1>")` 看上下文

### 2. 验证 outline 状态
- 如果 outline.status != release_ready → 在结尾加一行 `> ⚠️ outline 未 release_ready，本集可能需返工`
- 不强行阻断；用户自己负责

### 3. 展开（必读 references）
- [scene-beat-structure.md](references/scene-beat-structure.md) — 单集场景节拍结构（3-6 个场景，每场景 1-2 个 beat，首尾钩子）
- [dialogue-rhythm.md](references/dialogue-rhythm.md) — 短剧对白节奏（短句、攻击性、信息密度）

### 4. Markdown 模板

```markdown
# E<nn> — <title>

> outline beats: <列出本集涉及的 beats>
> 出场角色: C01 (XX) / C02 (YY) / ...

## 场景 1：<地点 / 情境>

<行动描述>

A：xxx
B：xxx
A：xxx

<行动描述>

## 场景 2：...

...

## 钩子

<本集末未完成的张力>
```

### 5. 严守边界

**禁止出现**任何镜头 / 镜位 / 分镜词汇：
- ❌ 特写 / 远景 / 中景 / 镜头切换 / 推拉摇移 / 蒙太奇
- ❌ camera / lens / framing / shot list
- ❌ "镜头转向..." / "画面切到..."

hook 会拦截带这些字眼的 .md 写入。

**可以出现**的行动描述：
- ✅ 行动："男主推开门，把账本扔到桌上"
- ✅ 情境："婚礼现场，女主穿着白纱站在长廊尽头"
- ✅ 情绪："男主沉默"
- ✅ 时间地点："深夜，地下室"

### 6. 写入 + Hook
直接用 Write 写到 `state/episodes/E<nn>.md`。
hook 做边界检查（拒绝镜头词汇）+ 自动 versioning。

### 7. 留痕（可选）
关键创作判断（"为什么把本集第二个 beat 拆成两个场景"），用 `log_decision`。

## 绝对不做

- ❌ 写镜头 / 镜位 / 分镜——视觉层
- ❌ 改 outline——回去 long-arc-planning 改
- ❌ 改 character——回去 character-design 改
- ❌ 把本集的钩子和 outline.cliffhanger_schedule 里的钩子写得不一致
- ❌ 让本集出现 characters.json 里没有的角色（除了一次性 background 群众）
- ❌ 写完不留 cliffhanger——每集末必有钩子

## 风格

参考 [script-polish/](../script-polish/) 的对白攻击性原则。
单集中文 600-1500 字（红果短剧 1-2 分钟标准）；如果是横屏短剧（8-15 分钟），可放宽到 3000-6000 字。
