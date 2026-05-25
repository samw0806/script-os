# script-os 实施计划

> 中文短剧 Creative OS — **剧本层 v1**
>
> 位置：`/Users/wangyansheng/code/drama-project/script-os/`
>
> 范围：完整 infra + 7 个 skill；视觉层只保留目录占位。

## 总体目标

让模型专注创作判断，把确定性行为全部下沉。Claude Code 通过对话生产剧本：爆款拆解、类型迁移、人设设计、长线结构、单集展开、语言润色。

四层职责严格分离：

- **A. Orchestration（编排）** — 只建议下一步，不做创作
- **B. Cognition（认知）** — 唯一参与创作判断的层
- **C. Infrastructure（基建）** — runtime，不参与审美
- **D. Hooks（边界）** — 硬约束，不做"不够爽"类判断

## 架构总览

```
script-os/
├── infra/                  ← C + D 层
│   ├── lib/                唯一事实源（paths/schema/registry/audit/artifact_store/diff）
│   ├── mcp_server/         只读 + 预检 MCP（不暴露 save）
│   └── hooks/              pre_state_write：边界 + 完整性
├── skills/                 ← A + B 层
│   ├── workflow-advisor/   A. 状态诊断 / 推荐下一步
│   ├── drama-analysis/     B1. 爆款拆解 + 剧本诊断
│   ├── rewrite-trope/      B2. 工业化类型迁移
│   ├── character-design/   B3. 人设 + 关系张力
│   ├── long-arc-planning/  B4. 长线结构
│   ├── episode-writing/    B5. 单集展开
│   └── script-polish/      B6. 中文短剧语言强化
├── schemas/                JSON Schema：剧本层 artifact 数据契约
├── projects/               运行时生成的剧本项目（每项目一个子目录）
├── visual/                 视觉层占位（不在 v1 范围）
├── scripts/                init_project / run_mcp 启动脚本
├── .mcp.json               Claude Code 默认 MCP 配置
└── .claude/                hooks 配置
```

## 关键设计决策

| 项 | 决策 | 理由 |
|---|---|---|
| Skill 形态 | 标准 SKILL.md (frontmatter + body) | 便携到 fast-agent 等其它 host |
| MCP 暴露能力 | 只读 + 预检（**不**暴露 save） | 持久化由 runtime 自动完成，不让 LLM 决定 versioning |
| 持久化触发 | Claude 用 Write → PreToolUse hook 校验 → 通过则 PostToolUse 自动 version + registry + audit | 严格按 spec："Claude 生成内容 → Write/Edit → pre_state_write → runtime 接管" |
| Lifecycle | 极简两态：`draft` / `release_ready` | 不引入 approved/deprecated；version 机制天然处理 |
| 版本策略 | 自然单元全量替换 + 单调 int version | 不引入 JSONPatch；单元 = 编剧实际工作粒度（一集/一个角色/一个 outline） |
| 边界 | Hook 拦截剧本层 artifact 出现 camera/lens/framing/storyboard_grammar 字段 | 把"视觉层"挡在剧本层外 |
| API key | 占位 + .env.example，不接通 | v1 不到视觉层 |

## 7 个 Skill 概要

### A. Orchestration

**workflow-advisor** — 创作导演 / 制片统筹

输入：当前项目状态
输出：next action suggestion + skill routing
不写：剧情 / 对白 / 分镜

### B. Cognition

| Skill | 合并了 | 核心问题 |
|---|---|---|
| drama-analysis | hook/reversal/emotion/pacing/reveal 五种分析 | 为什么观众会继续看？ |
| rewrite-trope | 类型迁移 / 工业化换皮 | 保留爽感机制，替换题材 |
| character-design | 人设 + 关系张力 + 隐藏身份 | 人设服务于关系冲突 |
| long-arc-planning | 20/40/80/100 集结构 | 不是分集标题，是阶段性高潮 |
| episode-writing | 单集场景/对白/动作展开 | 不重设计长线，不写分镜 |
| script-polish | 中文短剧语言强化 | 更短、更狠、更像演员说的话 |

## Artifact 类型

剧本层 v1 共 7 种 artifact：

- `analysis` — drama-analysis 输出
- `characters` — character-design 输出
- `outline` — long-arc-planning 输出
- `episode` — episode-writing 输出（Markdown 形式）
- `trope_mapping` — rewrite-trope 输出
- `rewrite_seed` — rewrite-trope 输出
- `review` — reviewer 输出（reviewer 不阻塞，只提交 review artifact）

## 项目状态目录布局

```
projects/<slug>/
├── project.json                项目元数据
├── state/
│   ├── analysis/<id>.json
│   ├── characters/<id>.json
│   ├── outline/<id>.json
│   ├── episodes/E<nn>.md
│   ├── trope_mapping/<id>.json
│   ├── rewrite_seed/<id>.json
│   └── review/<id>.json
├── versions/<type>/<id>.v<n>.{json,md}    历次版本
├── registry.json                          artifact 索引（latest version / status）
└── audit.jsonl                            留痕
```

## 实施阶段

### Phase 1 — 顶层骨架 ✅ 已完成

- [x] 创建 `script-os/` 目录树
- [x] README.md / ARCHITECTURE.md
- [x] .gitignore / .env.example / pyproject.toml

### Phase 2 — Runtime Lib ✅ 已完成

- [x] `infra/lib/paths.py` — 路径解析
- [x] `infra/lib/schema.py` — JSON 校验
- [x] `infra/lib/registry.py` — artifact 索引
- [x] `infra/lib/audit.py` — 留痕（JSONL）
- [x] `infra/lib/artifact_store.py` — runtime 门面（versioning + registry + audit）
- [x] `infra/lib/diff.py` — 版本差异

### Phase 3 — JSON Schemas 🔄 进行中（3/7）

- [x] `schemas/analysis.json`
- [x] `schemas/characters.json`
- [x] `schemas/outline.json`
- [ ] `schemas/episode.json`
- [ ] `schemas/trope_mapping.json`
- [ ] `schemas/rewrite_seed.json`
- [ ] `schemas/review.json`

### Phase 4 — MCP Server ⏳ 待开始

- [ ] `infra/mcp_server/server.py` — stdio MCP server 入口
- [ ] `infra/mcp_server/tools.py` — 6 个工具实现
  - [ ] `get_project_status`
  - [ ] `list_artifacts`
  - [ ] `load_artifact`
  - [ ] `validate_draft`
  - [ ] `diff_versions`
  - [ ] `log_decision`

### Phase 5 — Hooks ⏳ 待开始

- [ ] `infra/hooks/pre_state_write.py` — 边界 + 完整性
- [ ] `infra/hooks/post_state_write.py` — runtime 自动 commit（version/registry/audit）

### Phase 6 — Skills ⏳ 待开始

- [ ] `skills/workflow-advisor/SKILL.md`
- [ ] `skills/drama-analysis/SKILL.md` + 6 个 references
- [ ] `skills/rewrite-trope/SKILL.md` + references
- [ ] `skills/character-design/SKILL.md` + references
- [ ] `skills/long-arc-planning/SKILL.md` + references
- [ ] `skills/episode-writing/SKILL.md` + references
- [ ] `skills/script-polish/SKILL.md` + references

### Phase 7 — 配置与脚本 ⏳ 待开始

- [ ] `scripts/init_project.py` — 新建剧本项目
- [ ] `.mcp.json` — Claude Code MCP 配置
- [ ] `.claude/settings.json` — hooks 注册
- [ ] `visual/README.md` — 占位说明

### Phase 8 — Smoke Test ⏳ 待开始

- [ ] `python -m scripts.init_project demo-test --title "测试"`
- [ ] 手动写一个 characters draft，跑 `validate_draft` MCP 工具确认 schema 通过
- [ ] 手动触发 commit，确认 registry / versions / audit 都正确生成
- [ ] 边界 hook 验证：故意带 `camera` 字段，hook 必须拒绝

## 风险点 & 应对

| 风险 | 应对 |
|---|---|
| Claude Code 的 PreToolUse hook 只支持 shell command，需 shell-out 到 Python | hook 本身用 Python 写，`.claude/settings.json` 里 `command: python -m infra.hooks.pre_state_write` |
| 写入 episodes/E01.md 时无 schema 校验 | Markdown artifact 跳过 jsonschema，但仍走 registry/version/audit |
| Skill discovery：Claude Code 加载 skills/ 路径 | 用 `.claude/settings.json` 显式声明 skill 目录 |
| fast-agent 便携 | SKILL.md 用标准 frontmatter；hook 入口分离到 .claude/，其它 host 替换该入口即可 |
| API key 占位 | 视觉层留 .env.example，v1 完全不读这些变量 |

## 完成判定

v1 算交付的硬条件：

1. `python -m scripts.init_project <slug>` 能创建项目骨架
2. 用 Claude Code 打开仓库，能看到 7 个 skill 自动加载
3. 调用任意 cognition skill，输出可写入 state，runtime 自动 version + registry + audit
4. MCP 6 个工具能在 Claude Code 里被 LLM 调用（验证至少 `get_project_status` / `load_artifact` / `validate_draft`）
5. 故意写一个含 `camera` 字段的 characters.json，hook 拒绝

满足以上 5 条，剧本层 v1 可交付。
