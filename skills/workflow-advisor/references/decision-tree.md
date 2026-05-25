# Decision Tree — 从素材到出片的判断顺序

> TL;DR：advisor 的整套判断是一个有序决策树。**第一条命中的条件就是当前阶段**，不要继续向下看。

## 判断序列

```
有用户带进来的爆款素材 / 小说 / IP 概念？
└── 有 → 阶段：拆解 → 激活 drama-analysis（输入 = 原素材）

否则，registry 里有 analysis 但没 trope_mapping/rewrite_seed/characters？
└── 是 → 询问用户："要做类型迁移（换皮）吗？"
         ├── 要 → 激活 rewrite-trope
         └── 不要 → 跳到下一条

否则，没有 characters？
└── 是 → 阶段：人设设计 → 激活 character-design
         前置 OK：有 analysis 或 rewrite_seed

否则，没有 outline？
└── 是 → 阶段：长线结构 → 激活 long-arc-planning
         前置 OK：有 characters

否则，outline 是 draft 但用户想写第一集？
└── 是 → 警告："长线还在 draft，写出来可能要返工"，让用户选：
         ├── 先 promote outline → 激活 long-arc-planning 再做（如果要改）
         └── 强行写 → 激活 episode-writing 但带 risk note

否则，outline 是 release_ready 且用户指定要写 E<nn>？
└── 是 → 激活 episode-writing（输入 = 集号）

否则，已有 episode.md 且用户说"对白书面 / 不够狠 / 不像演员说的话"？
└── 是 → 激活 script-polish（输入 = 具体段落或整集）

否则，用户问 "这个 X 怎么样" / "要不要重做"？
└── 是 → 进 review 流程：
         1. load_artifact 看 latest 内容
         2. list_artifacts 看 review/<id>* 有没有
         3. 有 review verdict=rework → 建议返工，列明改什么
         4. 没有 review → 建议跑 reviewer（hook-reviewer / pacing-reviewer / ...）
         5. **不**自己判断"够不够爽"
```

## 多 artifact 并存时

同类型出现多份 artifact（如同时有 characters/main 和 characters/alternative_lead）：
- 不当成报错，但要在状态报告里列出来
- 询问用户走哪一份；不要替用户选

## 异常情况

- `get_project_status` 返回 `error: project not initialized` → 让用户跑 `python -m scripts.init_project <slug>`
- registry 显示 phase=`init` 但有 artifact → 优先看 artifact 实际内容，registry.phase 仅做参考
- 用户说不清楚要什么 → 先用 drama-analysis 拆解一下既有材料；如果连材料都没有，问用户："你想做什么类型？爆款套路有偏好吗？"

---
*骨架占位版。后续可加更多分支与异常处理。*
