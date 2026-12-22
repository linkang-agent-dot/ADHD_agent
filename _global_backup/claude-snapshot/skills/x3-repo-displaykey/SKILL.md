---
name: x3-repo-displaykey
description: >-
  X3 客户端 DisplayKey（DK）新增 / 迁移 / 合并 / 排错的统一门禁——包装 x3-project 仓内 skill `displaykey` 的 `displaykey_gate.py`，
  四档：--pre-save / --pre-commit / --pre-build / --feature-done；比我们家目录的 x3_dk_audit / x3_dk_registry_check 多查 objPath 存活 + guid 悬空。
  触发：加DK、注册DK、DK查重、界面显示成别的活动的图、资源进不进包、tableResInfo 白名单、合并后 Display/Path asset 冲突、打AB包前 DK 检查、DK 死链。
---

# x3-repo-displaykey（薄包装，真源在仓里）

**真源**：`C:\x3-project\.claude\skills\displaykey\SKILL.md`（操作清单 + 铁律）→ 权威详档 `C:\x3-project\AIDocs\common-rules\displaykey.md`。先读真源，本文只补调用与我们的经验。

## 从任意目录调用

> ☠ 2026-10-26 实测：仓内脚本已于 10-19（c659e78d823）迁到 `.agents/skills/displaykey/scripts/displaykey_gate.py`，`.claude/skills/displaykey/` 下只剩 SKILL.md；下文旧路径一律换成 `.agents/...`，稀疏 worktree 记得 `git sparse-checkout add .agents/skills/displaykey`。
脚本用 `__file__` 往上 4 级找仓根，**用绝对路径在哪跑都行**：
```powershell
python C:\x3-project\.claude\skills\displaykey\scripts\displaykey_gate.py --pre-save        # 改完 asset 保存前
python C:\x3-project\.claude\skills\displaykey\scripts\displaykey_gate.py --pre-commit      # 提交前
python C:\x3-project\.claude\skills\displaykey\scripts\displaykey_gate.py --pre-build       # 打包前
python C:\x3-project\.claude\skills\displaykey\scripts\displaykey_gate.py --feature-done    # 功能收口，最全
```
2026-09-23 实测 `--help`（四档互斥必选一）：`--pre-save` 孤儿扫描 / `--pre-commit` 四文件完整性 / `--pre-build` objPath 存活+完整性 / `--feature-done` 漏注册+完整性（配 `--files a.cs b.cs` 指定要扫的 .cs）/ `--all` 全跑；`--ref <git ref>` 用该 ref 的 tracked 集判 objPath 存在（CI 口径）；`--strict` WARN 升失败；`--staged-only` 进 hook 用。版本变了先重跑 `--help`（`F:handbook_commands_verify_argparse`）。它编排四个子脚本（唯一性 + 跨文件对位 / Path 孤儿 / 白名单 / 实体存活），单独跑子脚本见真源。

## 我们的经验叠在上面（W:x3_dk_registration 摘要）
- ☠ 只写 Path 不写 Display 会被 Unity 重导出清掉；挪图必同步 objPath；纯代码 DK 进不了 `tableResInfo` 白名单 → 显示成上一张图。
- ☠ X3 的 DK 目录是 `client\Assets\Editor\Config\`，不是 X2 的 `Assets\P2\`。
- 「配置对但界面错」先查 DK 注册，再查配置。
- 家目录三个脚本 `x3_dk_audit.py / x3_dk_registry_check.py / x3_dk_register.py`（`KB\方法论\tools\`）退为备用：仓门禁没覆盖的「按图片路径反查注册」还用它们。

## 关联
`C:\ADHD_agent\KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md` §一 B 组 · memory `workflow_x3_dk_registration.md`
