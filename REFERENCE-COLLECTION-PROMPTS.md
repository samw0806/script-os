# References 收集派发 Prompts

> 用法：开新 Claude Code session（推荐每个 Task 一个 session，可并行）。
> 复制 `--- BEGIN PROMPT ---` 与 `--- END PROMPT ---` 之间的内容贴进去，等它跑完。
> 每个 session 跑完会在 `script-os/skills/<skill-name>/references/` 写出对应 .md 文件。

## 公共约定（每个 prompt 已内嵌，这里只是给你看清楚）

- **文件长度**：每份 references/*.md 控制在 **400-700 中文字符**（约 200-350 英文词）。够 skill 引用，不堆体量。
- **结构固定**：
  ```
  # <标题>
  
  > TL;DR: <一句话本质>
  
  ## 经典模式 (4-8 条)
  ### 1. <模式名 (snake_case_id)>
  <一句话本质> + 一个标志性中文短剧例子
  
  ### 2. ...
  
  ## 使用提示
  <Claude 引用这份 reference 时该怎么用，1-3 句>
  
  ---
  *骨架占位版。后续可扩展到 20+ 模式 × 详解。*
  ```
- **要做的事**：
  - 读 `/Users/wangyansheng/code/drama-project/creative-os/survey/chinese-short-drama-methodology.md`（这是用户已做的深度调研，**首选参考**）
  - 必要时辅以网络搜索，重点搜中文短剧爆款套路、红果/快手/抖音短剧研究
  - 模式名用 snake_case_id，中文标题；example 必须是真实可识别的中文短剧名/桥段
- **绝对不做**：
  - ❌ 不要写镜头 / 镜位 / 分镜 / camera / lens / framing / storyboard 相关内容——那是视觉层
  - ❌ 不要凭空虚构剧名（不知道就用"典型套路：开场入赘男被奚落"这种泛指）
  - ❌ 不要超过 700 字，别堆体量
  - ❌ 不要英文化标题；模式名 ID 用 snake_case 即可，正文中文
  - ❌ 不写完后总结、不写"以上就是..."、不要 meta 评论

---

## Task 1: drama-analysis（6 个 references）

`--- BEGIN PROMPT ---`

你的任务：为 `script-os` 剧本层的 `drama-analysis` skill 收集 6 份 references。

**项目位置**：`/Users/wangyansheng/code/drama-project/script-os/`
**首选参考**：`/Users/wangyansheng/code/drama-project/creative-os/survey/chinese-short-drama-methodology.md`（必读，含中文短剧深度调研）
**辅助**：网络搜索"中文短剧爆款套路"、"红果 钩子结构"、"短剧反转"等关键词。
**目标受众**：Claude 在跑 drama-analysis skill 时主动 Read 这些文件来辅助分析。

### 要产出的 6 个文件

每个文件 **400-700 中文字符**，写到指定路径：

1. `skills/drama-analysis/references/hook-patterns.md` —— 开场钩子模式（让观众第 1 分钟不离开的张力机制）
2. `skills/drama-analysis/references/reversal-patterns.md` —— 反转模式（身份反转、立场反转、关系反转等）
3. `skills/drama-analysis/references/emotion-curve.md` —— 情绪曲线（爽 / 虐 / 甜 / 燃 的波浪节奏）
4. `skills/drama-analysis/references/pacing.md` —— 节奏（短剧每分钟节拍密度、对白密度、cliffhanger 间距）
5. `skills/drama-analysis/references/reveal-patterns.md` —— 揭秘节奏（信息何时给观众、何时给角色、错位揭示）
6. `skills/drama-analysis/references/short-drama-tropes.md` —— 短剧 trope 大类（战神 / 赘婿 / 真假千金 / 重生复仇 / 修罗场等的核心机制）

### 每份文件必须遵守的模板

```markdown
# <标题>

> TL;DR: <一句话本质>

## 经典模式

### 1. <中文模式名> (`snake_case_id`)
<一句话本质> + 一个中文短剧例子（真实剧名或泛指典型套路均可）。

### 2. ...

(4-8 条)

## 使用提示

drama-analysis 在拆解爆款时，对每个识别到的模式标注其 `id` 字段（对应 analysis.json 的 hook_structure.kind / reusable_patterns.name）。

---
*骨架占位版。后续可扩展。*
```

### 绝对不做

- 不写任何镜头 / 镜位 / 分镜 / camera / lens / framing 内容
- 单文件不超过 700 字
- 不英化标题；正文中文
- 不写收尾总结 / meta 评论

### 完成后

在最后输出一个简短摘要：6 个文件路径 + 每个文件总字符数。不要再做其它事。

`--- END PROMPT ---`

---

## Task 2: rewrite-trope（3 个 references）

`--- BEGIN PROMPT ---`

你的任务：为 `script-os` 剧本层的 `rewrite-trope` skill 收集 3 份 references。

**项目位置**：`/Users/wangyansheng/code/drama-project/script-os/`
**首选参考**：`/Users/wangyansheng/code/drama-project/creative-os/survey/chinese-short-drama-methodology.md`
**辅助**：网络搜索"短剧 类型迁移"、"男频改女频"、"短剧抄袭风险"等。
**rewrite-trope 是什么**：把源类型（如战神归来）的爽感机制保留，迁移到目标类型（如豪门虐恋），保留爽点机制但替换题材/人设/关系/行业。**不是同义改写**。

### 要产出的 3 个文件

1. `skills/rewrite-trope/references/trope-mapping-catalog.md` —— 经典 trope 迁移映射表（战神→豪门、赘婿→真假千金、复仇→甜宠、商战→校园 等的对应关系）
2. `skills/rewrite-trope/references/male-to-female.md` —— 男频转女频的关键替换原则（爽点机制如何在不同性别向之间迁移：从"虐杀仇敌"变成"贵公子俯首"，从"被低估"变成"被错爱"等）
3. `skills/rewrite-trope/references/similarity-risk.md` —— 相似度风险评估（什么样的迁移会被指责抄袭/缝合，如何控制相似度：人物姓名变、行业变、信物变、关系结构保留即可）

### 模板（每份文件 400-700 字）

```markdown
# <标题>

> TL;DR: <一句话本质>

## 经典模式 / 映射 / 风险类型 (4-8 条)

### 1. <名字> (`snake_case_id`)
本质 + 一个中文短剧例子。

### 2. ...

## 使用提示

rewrite-trope 在产出 trope_mapping.json 时，每条 mapping.from→mapping.to 优先参考本表里的对应关系；similarity_risk.level 参考 similarity-risk.md 的判别标准。

---
*骨架占位版。后续可扩展。*
```

### 绝对不做

- 不写镜头/镜位/分镜相关
- 单文件不超过 700 字
- 不写收尾总结

### 完成后

输出 3 个文件路径 + 各自字符数即停。

`--- END PROMPT ---`

---

## Task 3: character-design（3 个 references）

`--- BEGIN PROMPT ---`

你的任务：为 `script-os` 剧本层的 `character-design` skill 收集 3 份 references。

**项目位置**：`/Users/wangyansheng/code/drama-project/script-os/`
**首选参考**：`/Users/wangyansheng/code/drama-project/creative-os/survey/chinese-short-drama-methodology.md`
**辅助**：网络搜索"短剧 人设公式"、"霸总人设"、"灰姑娘人设"等。
**character-design 是什么**：人设服务于关系冲突，关系服务于爽点释放。人设 = surface（外界看到的）+ real（真实身份）+ flaw（致命缺陷）+ drive（驱动力）+ role_in_payoff（在爽点结构中的功能）。

### 要产出的 3 个文件

1. `skills/character-design/references/character-archetype.md` —— 短剧典型人设原型（落魄战神、隐藏豪门继承人、扮猪吃老虎女主、绿茶反派、白月光、忠犬男二、心机闺蜜 等的 surface/real/flaw/drive 四件套）
2. `skills/character-design/references/relationship-tension.md` —— 关系张力类型（压迫 / 误会 / 亏欠 / 血缘 / 婚姻 / 竞争 / 秘密联盟 / 背叛 / 忠诚 / 痴迷 各自的爽感来源）
3. `skills/character-design/references/hidden-identity.md` —— 隐藏身份套路（真豪门 / 真战神 / 真大佬 / 真总裁 / 真公主 / 双重人格的揭示节奏与对剧情驱动）

### 模板（每份文件 400-700 字）

```markdown
# <标题>

> TL;DR: <一句话本质>

## 经典原型 / 关系 / 身份 (4-8 条)

### 1. <名字> (`snake_case_id`)
本质 + 一个中文短剧例子 + 在 characters.json 里的 role_in_payoff 取值建议。

### 2. ...

## 使用提示

character-design 在产出 characters.json 时，每个 character 的 surface/real/flaw/drive 字段优先套这些原型；relationship_map 的 kind 字段优先用 relationship-tension.md 的枚举。

---
*骨架占位版。*
```

### 绝对不做

- 不写镜头/镜位/分镜相关
- 单文件不超过 700 字
- 不写收尾总结

### 完成后

输出 3 个文件路径 + 各自字符数即停。

`--- END PROMPT ---`

---

## Task 4: long-arc-planning（3 个 references）

`--- BEGIN PROMPT ---`

你的任务：为 `script-os` 剧本层的 `long-arc-planning` skill 收集 3 份 references。

**项目位置**：`/Users/wangyansheng/code/drama-project/script-os/`
**首选参考**：`/Users/wangyansheng/code/drama-project/creative-os/survey/chinese-short-drama-methodology.md`
**辅助**：网络搜索"短剧 集数结构"、"红果 80 集"、"短剧 三幕"等。
**long-arc-planning 是什么**：设计 20/40/80/100 集的长线结构——阶段性高潮、reveal 节奏、cliffhanger 分布。不是简单分集标题。

### 要产出的 3 个文件

1. `skills/long-arc-planning/references/episode-length-conventions.md` —— 不同平台/格式的集数与单集长度约定（红果 80-100 集 × 1-2 分钟、横屏 20-40 集 × 8-15 分钟、抖音 30-60 集 × 1 分钟左右），各自的节奏含义
2. `skills/long-arc-planning/references/act-structure.md` —— 短剧的幕结构（三幕 / 五幕 / 短剧特有的"前 3 集定生死"+"中段拐点"+"末段爆发"），各阶段的 spine 与 peak_beat 该承担什么
3. `skills/long-arc-planning/references/cliffhanger-cadence.md` —— cliffhanger 投放节奏（每集末必有、每 3 集大爆发、关键 reveal 的位置选择、cliffhanger 类型与上下游因果）

### 模板（每份文件 400-700 字）

```markdown
# <标题>

> TL;DR: <一句话本质>

## 经典模式 (4-8 条)

### 1. <名字> (`snake_case_id`)
本质 + 一个中文短剧的对应例子或惯例数据。

### 2. ...

## 使用提示

long-arc-planning 在产出 outline.json 时，total_episodes / format 参考 episode-length-conventions.md；act_structure 参考 act-structure.md；cliffhanger_schedule 参考 cliffhanger-cadence.md。

---
*骨架占位版。*
```

### 绝对不做

- 不写镜头/镜位/分镜相关
- 单文件不超过 700 字
- 不写收尾总结

### 完成后

输出 3 个文件路径 + 各自字符数即停。

`--- END PROMPT ---`

---

## Task 5: episode-writing（2 个 references）

`--- BEGIN PROMPT ---`

你的任务：为 `script-os` 剧本层的 `episode-writing` skill 收集 2 份 references。

**项目位置**：`/Users/wangyansheng/code/drama-project/script-os/`
**首选参考**：`/Users/wangyansheng/code/drama-project/creative-os/survey/chinese-short-drama-methodology.md`
**辅助**：网络搜索"短剧 单集结构"、"短剧 对白特征"等。
**episode-writing 是什么**：根据 outline 展开单集——场景、对白、动作、结尾钩子。**不写镜头分镜**，那是视觉层。

### 要产出的 2 个文件

1. `skills/episode-writing/references/scene-beat-structure.md` —— 单集内场景节拍结构（一集 3-6 个场景、每场景 1-2 个 beat、每集首尾必有钩子、中段一个小转折），各 beat 该承担什么功能
2. `skills/episode-writing/references/dialogue-rhythm.md` —— 短剧对白节奏（短句优先、攻击性优先、信息密度高、避免铺垫式独白；典型句长 6-15 字；反问/反讽/打断的使用频率）

### 模板（每份文件 400-700 字）

```markdown
# <标题>

> TL;DR: <一句话本质>

## 经典模式 (4-8 条)

### 1. <名字> (`snake_case_id`)
本质 + 一个中文短剧例子或具体范例。

### 2. ...

## 使用提示

episode-writing 在展开单集 Markdown 时，场景节拍按 scene-beat-structure 排布；对白长度和句式按 dialogue-rhythm 调校。

---
*骨架占位版。*
```

### 绝对不做

- ❗ **重点**：不写任何镜头 / 镜位 / 分镜 / 取景 / 机位 / 景别——这是视觉层职责，hook 会拦截
- 单文件不超过 700 字
- 不写收尾总结

### 完成后

输出 2 个文件路径 + 各自字符数即停。

`--- END PROMPT ---`

---

## Task 6: script-polish（2 个 references）

`--- BEGIN PROMPT ---`

你的任务：为 `script-os` 剧本层的 `script-polish` skill 收集 2 份 references。

**项目位置**：`/Users/wangyansheng/code/drama-project/script-os/`
**首选参考**：`/Users/wangyansheng/code/drama-project/creative-os/survey/chinese-short-drama-methodology.md`
**辅助**：网络搜索"短剧 台词 攻击性"、"短剧 金句"等。
**script-polish 是什么**：把书面化、解释化、过长的对白改成短、狠、像演员真的能说出来的话。
典型改写：
- "你没有资格这样对我说话" → "你也配？"
- "请你向我道歉" → "跪下，道歉。"
- "我会让你后悔的" → "等着。"

### 要产出的 2 个文件

1. `skills/script-polish/references/short-drama-voice.md` —— 短剧语言总体特征（口语化、攻击性、信息密度、避免书面化的 5-8 个判别标准）
2. `skills/script-polish/references/dialogue-attack.md` —— 攻击性对白技巧（反问 / 短切 / 命令 / 反讽 / 打脸 / 冷处理 的句式范式与改写前后对照）

### 模板（每份文件 400-700 字）

```markdown
# <标题>

> TL;DR: <一句话本质>

## 经典技巧 / 判别标准 (4-8 条)

### 1. <名字> (`snake_case_id`)
本质 + 一组改写前后对照（"原句" → "改后"）。

### 2. ...

## 使用提示

script-polish 在润色时，先用 short-drama-voice 判别标准定位需要改的句子，再用 dialogue-attack 的范式做替换。

---
*骨架占位版。*
```

### 绝对不做

- 不写镜头/镜位/分镜相关
- 单文件不超过 700 字
- 不写收尾总结
- 不要长篇大论解释，重点放改写对照上

### 完成后

输出 2 个文件路径 + 各自字符数即停。

`--- END PROMPT ---`

---

## 收尾验证（可选）

6 个 session 全部跑完后，回到主 session，用这条命令快速验证：

```bash
find /Users/wangyansheng/code/drama-project/script-os/skills -name '*.md' -path '*/references/*' -exec wc -m {} \;
```

期待结果：**19 个文件**，每个 400-700 字符（中文按字符算 ~250-450 实际显示）。

如果有 session 跑偏（写超长、写了镜头内容、用了英文标题），单独贴回去让它修，或者你自己手动改。
