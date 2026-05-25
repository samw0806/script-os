# script-os

中文短剧 Creative OS — **剧本层**。

通过和 Claude Code 对话生产剧本：爆款拆解、类型迁移、人设设计、长线结构、单集展开、语言润色。

视觉层（storyboard / image / video）在本仓库内**只保留目录占位**，留作下一阶段扩展。

## 架构概览

```
script-os
├── A. Orchestration  ← workflow-advisor（导演/制片，只建议不创作）
├── B. Cognition      ← 6 个高内聚剧本认知 skill
├── C. Infrastructure ← Creative Runtime（lib + mcp_server + hooks）
└── D. Hook           ← 边界/完整性/成本/DAG 硬约束
```

详细架构见 [ARCHITECTURE.md](./ARCHITECTURE.md)。

## 目录结构

```
script-os/
├── infra/
│   ├── lib/              唯一事实源：paths / schema / registry / audit / artifact_store / diff
│   ├── mcp_server/       给 LLM 的只读 + 预检能力
│   └── hooks/            pre_state_write：边界 + 完整性
├── skills/
│   ├── workflow-advisor/         A 层
│   ├── drama-analysis/           B1 爆款拆解 / 已有剧本诊断
│   ├── rewrite-trope/            B2 工业化类型迁移
│   ├── character-design/         B3 人设 + 关系张力
│   ├── long-arc-planning/        B4 长线结构
│   ├── episode-writing/          B5 单集展开
│   └── script-polish/            B6 中文短剧语言强化
├── schemas/              JSON Schema：artifact 数据契约
├── projects/             运行时生成的剧本项目（每项目一个子目录）
├── visual/               视觉层占位（不在 v1 范围）
├── scripts/              init_project / run_mcp 等启动脚本
├── .mcp.json             Claude Code 默认 MCP server 配置
└── .claude/              Claude Code 项目级配置（hooks 等）
```

## 快速开始

```bash
# 安装依赖（uv 优先；pip 也可）
uv sync   # 或 pip install -e .

# 初始化一个剧本项目
python -m scripts.init_project hongguo-fucheng-zhansi --title "父兄战死"

# 在 Claude Code 中打开仓库根目录
# Claude Code 自动加载 .mcp.json 里的 state-read MCP server
# Claude Code 自动加载 skills/ 目录下的所有 SKILL.md
```

打开 Claude Code 后直接和它对话：

- "我有一段红果爆款的素材，帮我拆一下钩子和反转结构" → 触发 `drama-analysis`
- "拿这套战神套路做一个豪门女频版" → 触发 `rewrite-trope`
- "帮我设计男一和女主的关系压迫" → 触发 `character-design`
- "出一个 80 集长线大纲，前 10 集每 3 集一个高潮" → 触发 `long-arc-planning`
- "展开第 7 集" → 触发 `episode-writing`
- "把这段对白改得更短更狠" → 触发 `script-polish`
- "我现在该做什么？" → 触发 `workflow-advisor`

## 设计哲学

| 层 | 做的事 | 不做的事 |
|---|---|---|
| Orchestration | 状态诊断、推荐下一步、建议返工 | 写剧情、写对白、写分镜 |
| Cognition | 创作判断（"为什么观众继续看"） | 维护 state、做 versioning |
| Infrastructure | versioning / atomic write / registry / audit | 审美判断、剧情决策 |
| Hooks | 硬边界（schema / boundary / cost / DAG） | "不够爽"、"节奏差" 类创作判断 |

## v1 范围与不在范围内的事

**v1 在范围内**：
- 完整 infra 链路（lib / MCP / hooks）
- 6 个 cognition skill + 1 个 advisor skill 全部可用
- artifact 类型：analysis / characters / outline / episode / trope_mapping / rewrite_seed / review

**v1 不在范围内**（visual/ 目录留空待扩展）：
- style_guide / storyboard / asset_manifest / continuity_plan / prompt_plan
- tuzi 出图 / ark seedance2.0 出视频
- Render daemon

## 便携性

skills 用标准 SKILL.md（frontmatter + body），MCP 用 stdio 标准协议——
理论上 fast-agent 等其它支持 SKILL + MCP 的宿主都能直接用。
