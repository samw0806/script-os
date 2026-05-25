# visual/ — 视觉层占位

**当前状态**：v1 不在范围。本目录预留给未来视觉层。

## 计划纳入的子层

```
visual/
├── skills/
│   ├── visual-style-design/    → style_guide.json
│   ├── storyboard-planning/    → storyboard.json
│   ├── asset-planning/         → asset_manifest.json
│   ├── shot-continuity/        → continuity_plan.json
│   └── prompt-engineering/     → prompt_plan.json
├── render/
│   ├── providers/
│   │   ├── tuzi_image.py       # GPT-Image-2 / Seedream 4.0 via tuzi
│   │   └── ark_video.py        # Seedance 2.0 via ARK
│   ├── queue/                  # 任务队列 + 重试
│   └── budget/                 # 预算控制 + token 计数
└── schemas/
    ├── style_guide.json
    ├── storyboard.json
    ├── asset_manifest.json
    └── prompt_plan.json
```

## 边界与剧本层的关系

剧本层 artifact（analysis / characters / outline / episode / trope_mapping / rewrite_seed / review）
**禁止**出现 visual 字段：camera / lens / framing / storyboard_grammar / shot_list。

visual 层 artifact（未来）
**禁止**出现 drama_structure / dialogue_beats 字段。

由 `infra/hooks/pre_state_write.py` 强制执行。

## API key 准备

- `TUZI_API_KEY` / `TUZI_BASE_URL` — 图像 provider 入口（默认走 GPT-Image-2）
- `ARK_API_KEY` / `ARK_BASE_URL` — 视频 provider 入口（Seedance 2.0）

见根目录 `.env.example`。v1 不读取这些变量。

## 启动条件

剧本层 v1 五条完成判定全部通过后，再开启 visual 层设计。

不在 v1 范围意味着：**不会在本仓库内主动改动 visual/ 内容**；如要做视觉层，请新开 grilling 议程。
