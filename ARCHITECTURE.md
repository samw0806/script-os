# script-os Architecture

## 0. TL;DR

**目标**：让模型专注创作判断，把确定性行为全部下沉。

四层职责严格分离：

| 层 | 文件位置 | 形态 | 是否参与创作判断 |
|---|---|---|---|
| A. Orchestration | `skills/workflow-advisor/` | Skill | 不（只建议下一步） |
| B. Cognition | `skills/{drama-analysis, rewrite-trope, character-design, long-arc-planning, episode-writing, script-polish}/` | Skill | **是**（唯一参与） |
| C. Infrastructure | `infra/lib/`, `infra/mcp_server/` | Python lib + MCP server | 不（runtime） |
| D. Hooks | `infra/hooks/pre_state_write.py` | Claude Code hook | 不（硬边界） |

---

## A. Orchestration（经验层）

**定位**：创作导演 / 制片统筹。负责"下一步该做什么"。

**唯一 skill**：`workflow-advisor`

**职责**：
- 状态诊断（这个项目当前在哪一步）
- 推荐 cognition skill（不够爽 → drama-analysis；人物扁平 → character-design）
- 判断是否返工
- 检查前置 artifact 是否齐备（写第一集前要求 long-arc-planning 已 release_ready）

**不负责**：写剧情、写对白、写分镜、做 QC。

**核心结构**：
```
Current State
    ↓
Next Action Suggestion
    ↓
Skill Routing
```

---

## B. Cognition（创作认知层）

**核心思想**：skill ≠ workflow node。skill = 一种**创作思维方式**。

**少量高内聚 skill + 大量 references / few-shot + 薄 scripts**。

### B1. drama-analysis（爆款拆解 / 剧本诊断）

合并了 hook、reversal、emotion、pacing、reveal 五种分析——它们本质都在回答**"为什么观众会继续看"**。

| 输入 | 输出 |
|---|---|
| 爆款脚本片段 / 已有剧本 | `analysis.json`（hook_structure / reveal_schedule / emotional_wave / pacing_notes / reusable_patterns） |

**内部 references**：
- `hook-patterns.md`
- `reversal-patterns.md`
- `emotion-curve.md`
- `pacing.md`
- `reveal-patterns.md`
- `short-drama-tropes.md`

### B2. rewrite-trope（类型迁移 / 工业化换皮）

保留爽感机制，替换题材、人设、关系、行业。**不是同义改写**。

典型映射：战神 → 豪门；赘婿 → 真假千金；复仇 → 甜宠；男频 → 女频。

| 输入 | 输出 |
|---|---|
| analysis.json + 目标类型 | `trope_mapping.json` / `rewrite_seed.json` / `mapping_report` / `similarity_risk_notes` |

### B3. character-design（人设 + 关系张力）

人设服务于关系冲突，关系服务于爽点释放。

| 输出 |
|---|
| `characters.json`（surface / real / flaw / drive + 在爽点结构中的功能） |
| `relationship_map`（压迫 / 误会 / 亏欠 / 隐藏身份） |

### B4. long-arc-planning（长线结构）

设计 20 / 40 / 80 / 100 集结构，阶段性高潮，reveal 节奏，cliffhanger 分布。

**不是**简单分集标题；**不是**普通 outline。

| 输出 |
|---|
| `outline.json`（act_structure / reveal_schedule / cliffhanger_schedule / episode_beats） |

### B5. episode-writing（单集展开）

根据 long-arc-planning 展开单集：场景 / 对白 / 动作 / 结尾钩子。

**不负责**：重做长线、重做人设、写镜头分镜。

| 输出 |
|---|
| `episodes/E{nn}.md` |

### B6. script-polish（中文短剧语言强化）

| 改之前 | 改之后 |
|---|---|
| "你没有资格这样对我说话" | "你也配？" |
| "请你向我道歉" | "跪下，道歉。" |

更短、更狠、更像演员说的话。

---

## C. Infrastructure（Creative Runtime）

**核心原则**：lib 是唯一事实源。MCP 和 hooks 都消费 lib。

### C1. `infra/lib/`

| 文件 | 定位 | 不负责 |
|---|---|---|
| `paths.py` | state / artifact / episode / qc 路径解析 | schema、versioning、创作 |
| `schema.py` | JSON 校验（只判断合不合法） | 好不好看、爽不爽 |
| `registry.py` | 项目状态索引 / artifact 注册 / latest version | 创作判断 |
| `audit.py` | 留痕（JSONL：skill 行为 / hook block / runtime 写入） | — |
| `artifact_store.py` | runtime 门面：自动 versioning / atomic write / registry update / audit | LLM 调用持久化 |
| `diff.py` | 版本差异 | — |

### C2. `infra/mcp_server/`

**只暴露查询 + 预检能力**：

| 工具 | 用途 |
|---|---|
| `get_project_status` | 项目当前阶段 / 已有 artifact 概览 |
| `list_artifacts` | 列出某类 artifact 的所有版本 |
| `load_artifact` | 读取某个 artifact 的具体版本 |
| `validate_draft` | 预检 LLM 准备写入的内容是否合 schema |
| `diff_versions` | 两个版本的差异 |
| `log_decision` | 留痕一条创作决策 |

**不暴露**：save_artifact / atomic_write / register_artifact。
**理由**：持久化由 runtime 自动完成，而不是由大模型决定。

### C3. Runtime 自动持久化链路

```
Claude 用 Write/Edit 工具
    ↓
PreToolUse hook → pre_state_write.py
    ↓
schema / boundary 校验
    ↓ 通过
原 Write 继续执行
    ↓
PostToolUse hook → post_state_write.py
    ↓
runtime 自动：version bump / registry update / audit log
```

---

## D. Hooks（少而硬）

**核心思想**：用最少硬约束保护系统边界。

### Hook 只做四类事

1. **边界隔离（必须）**
   - 剧本层 artifact：拒绝 `camera` / `lens` / `framing` / `storyboard_grammar` 字段
   - 视频层 artifact（v1 无）：拒绝 `drama_structure` / `dialogue_beats` 字段

2. **artifact 完整性（必须）**
   - required fields 齐全
   - JSON 合法
   - id 存在

3. **成本 / 风险控制（建议；v1 无 render，预留）**

4. **DAG 合法性（建议；promote 时检查）**
   - depends_on 存在
   - 无循环依赖

### Hook 明确不做

- "这集不够爽" / "节奏差" / "不像红果" — 这些是**创作判断**，由 reviewer skill 输出 review artifact，不由 hook block。

---

## 状态与生命周期

### Lifecycle

极简两态：`draft` / `release_ready`。

- `save_*` 默认写 `draft`
- 显式 `promote_to_release` 转 `release_ready`，期间检查 DAG
- Reviewer 输出 = review artifact（不修改原 artifact 的 status）

### Project state 目录布局

```
projects/<slug>/
├── project.json                        项目元数据
├── state/
│   ├── analysis/<id>.json              drama-analysis 输出
│   ├── characters/<id>.json            character-design 输出
│   ├── outline/<id>.json               long-arc-planning 输出
│   ├── episodes/E<nn>.md               episode-writing 输出
│   ├── trope_mapping/<id>.json         rewrite-trope 输出
│   ├── rewrite_seed/<id>.json          rewrite-trope 输出
│   └── review/<id>.json                reviewer skill 输出
├── versions/
│   └── <type>/<id>.v<n>.{json,md}      历次版本
├── registry.json                       artifact 索引（每条 artifact 的 latest version / status）
└── audit.jsonl                         留痕
```

---

## 便携性

- Skill 用标准 SKILL.md（frontmatter + body）
- MCP 用 stdio 标准协议
- 不依赖 Claude Code 特有特性的部分集中在 `.claude/settings.json`（hooks 配置）；其他宿主（如 fast-agent）替换该入口即可
