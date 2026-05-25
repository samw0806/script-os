# Readiness Checks — 各 cognition skill 的前置 artifact 清单

> TL;DR：激活任何 cognition skill 之前，**永远**先用 `list_artifacts` 验证前置依赖。
> 前置不齐就不要激活，告诉用户缺什么。

## 前置依赖表

| Skill | 必需前置 | 推荐前置（release_ready） | 备注 |
|---|---|---|---|
| `drama-analysis` | — | — | 入口 skill，无前置 |
| `rewrite-trope` | `analysis`（≥1 份） | `analysis` release_ready | 拿 analysis 做映射底材 |
| `character-design` | `analysis` 或 `rewrite_seed` | 同上 release_ready | 拆解结论决定人物 surface/real/flaw |
| `long-arc-planning` | `characters` | `characters` release_ready | 长线服务于人物关系冲突 |
| `episode-writing` | `outline` | `outline` **必须** release_ready | draft outline 上写集会导致后续返工 |
| `script-polish` | 待润色的文本片段 | — | 输入是段落 / episode 文本，不依赖 registry |
| reviewer skills | 待评审的 artifact | — | 输入 artifact_ref（type+id+version） |

## 检查方法

```python
# 伪代码 — Claude 实际通过 MCP 工具调用
status = get_project_status()
artifacts = status["registry"]["artifacts"]

# rewrite-trope 前置
if "analysis" not in artifacts or not artifacts["analysis"]:
    block("rewrite-trope 需要至少一份 analysis，先激活 drama-analysis")

# episode-writing 前置
outline = artifacts.get("outline", {}).get("main", {})
if outline.get("status") != "release_ready":
    warn("outline 还是 draft 状态，写出来可能要返工。要先 promote 吗？")
```

## 失败处理

前置不齐时的标准应答模板：

```
## 前置检查不通过

你想激活 <target-skill>，但缺：
- <missing-1>
- <missing-2>

建议先：
1. 激活 <prerequisite-skill>，产出 <prerequisite-artifact>
2. 通过后再激活 <target-skill>

要现在激活 <prerequisite-skill> 吗？
```

## 状态降级

如果用户强行要跳过前置：
- **明确警告**："这样做的风险是 X，后续可能要返工 Y"
- 不替用户拒绝；最终决定权在用户
- 把这条创作决策用 `log_decision` 写进 audit.jsonl

---
*骨架占位版。新增 cognition skill 时同步加一行依赖。*
