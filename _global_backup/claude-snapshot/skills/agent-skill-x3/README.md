# agent_skill（X3）

X3 岗位技能库，按岗位分目录：`UX/ gd/ qa/ programmer/ server/ client/ Tools/`。

## 使用方法

1. 把本仓库 clone 到 Claude Code 的技能目录下（放这里才能被自动发现）：

```bash
git clone git@git.tap4fun.com:skills/x3/agent_skill.git ~/.claude/skills/agent-skill-x3
```

2. 之后在 Claude Code 里直接说想用哪个技能即可，例如：

> 想用 L2_prefab_builder，按这张图出个 prefab

首次使用时 Claude 会自己读该技能的 SKILL.md，与你确认必要信息（如目标工程路径）后自动完成安装与后续操作，不需要手动敲命令。

各技能的能力与触发词见各岗位目录下的 `SKILL.md` 索引。
