---
name: workflow-repo-skill-thin-wrapper
description: 把别人仓里的 skill 装进家目录用的固定做法——薄包装（正文只指真源 + 绝对路径 + 我们的铁律叠加），不复制不 junction；含为什么、怎么写、装前必做的两项冒烟
metadata:
  node_type: memory
  type: workflow
  originSessionId: 4b567d8c-e6f8-4f82-a8a3-5cf2d4bbe986
  modified: 2026-09-23T07:54:36.639Z
---

# 仓内 skill → 家目录「薄包装」（2026-09-23 装 x3-project 5 个 skill 时定型）

**问题**：项目仓里的 `.claude/skills/*` 只在该仓目录起 cc 才加载；我们平时在家目录起。三种搬法里两种有坑：
- 复制 → 仓一更新就分叉（igame-*/datain/x3-media 已分叉过），且 SKILL.md 里 `../../../AIDocs/...` 相对链接全断。
- junction → 相对链接照样按家目录解析断掉；同名 skill 在仓里起 cc 时会双载抢触发。

**做法 = 薄包装**：`~/.claude/skills/<前缀>-<name>/SKILL.md` 一个文件，三段：
1. **frontmatter**：`name` 加前缀（如 `x3-repo-`）避免与仓内同名双载；`description` 抄原 skill 的触发词，再补我们的说法（用户会怎么说）。
2. **真源指针**：第一句「真源在 `C:\<repo>\.claude\skills\<name>\SKILL.md`，先读它，本文不复述」；相对链接注明「相对 X 目录解析，从家目录读手动拼绝对路径」。
3. **从任意目录怎么调 + 我们的铁律**：脚本一律绝对路径；脚本找仓根靠 cwd 的（`git rev-parse`）要先 `cd 仓根`，靠 `__file__` 的在哪跑都行——**装前必查这一点**；再叠我们和它冲突的规则（只改 tsv/走 MR/老仓禁用…）。

**装前两项冒烟（缺一不装）**：① 脚本 `--help` 跑一遍，把真参数写进包装（F:handbook_commands_verify_argparse）；② 用真数据跑一条最小命令。2026-09-23 靠②抓到 `config_repo.py` 在本机因 gdconfig 嵌套老仓 checkout 拒跑，必须 `--no-checkout`、且写命令会动老仓 ⇒ 包装降级为「只查」。

**装后**：MEMORY.md 对应指针加一句「已装薄包装 …」；盘点文档里记「装/不装/按需读」的裁定，让冷启动 agent 不重装。

例：`~/.claude/skills/x3-repo-{config-query,displaykey,bi-dashboard,characters,numeric-dashboard}`。关联 [[reference_x3_project_repo]] · [[reference_x3_gdconfig_truth]]
