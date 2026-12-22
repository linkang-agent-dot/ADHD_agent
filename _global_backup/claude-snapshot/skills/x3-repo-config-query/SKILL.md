---
name: x3-repo-config-query
description: >-
  X3 配置表（gdconfig tsv）查/改一条命令入口——包装 x3-project 仓内 skill `query-config-table` + `local-config-crud` 的 `config_repo.py`：
  列表名 / 看表结构 / 按条件查行 / 跨表搜关键词（本机**只用它查**：gdconfig 是嵌套老仓 checkout，它的写命令会动老仓；改配置仍走 x3-config-export）。
  触发：查X3配置、查一下XX表、这个ID是啥、字段含义、某个DK被哪些表引用、搜配置里的关键词、schema、表结构、
  哪张表有这个字段。家目录起 cc 也能用，不必到仓里起。
---

# x3-repo-config-query（薄包装，真源在仓里）

**真源**：`C:\x3-project\.claude\skills\query-config-table\SKILL.md`（查）和 `C:\x3-project\.claude\skills\local-config-crud\SKILL.md`（改）。**先读真源，本文只补「从家目录怎么调 + 我们的铁律」**，不复述。

## 第 0 步：读知识库
`C:\x3-project\.claude\skills\query-config-table\KNOWLEDGE.md` —— 6 人维护的表名 / ID 分布 / 字段陷阱 / 引用关系，查之前先翻。

## 从任意目录调用（2026-09-23 实测可跑的形态，照抄）
脚本用 **cwd** 找仓根（`git rev-parse --show-toplevel`），所以必须先进仓；**每条命令都带 `--no-checkout`**（原因见下）：
```powershell
cd C:\x3-project; $env:PYTHONUTF8=1; $env:X3_GDCONFIG_ALLOW_STALE=1
python .codex\skills\local-config-crud\scripts\config_repo.py list --no-checkout
python .codex\skills\local-config-crud\scripts\config_repo.py schema <表名> --no-checkout
python .codex\skills\local-config-crud\scripts\config_repo.py query <表名> --where 字段=值 --limit 10 --include-row --no-checkout
python .codex\skills\local-config-crud\scripts\config_repo.py query Pack --sheet PackTypeInfo --where ID=115 --include-row --no-checkout   # 多 sheet 限定
python .codex\skills\local-config-crud\scripts\config_repo.py search "<关键词>" --limit 50 --no-checkout
```
输出 UTF-8 JSON，头部 `branch` 块报它读的是哪个分支（= 本地 code 分支）。

### ☠ 这台机器为什么必须 `--no-checkout`、且**只用它查不用它改**
`C:\x3-project\gdconfig` 目前是**老配置仓的嵌套 checkout**（自带 `.git`，停在 `feature/marble-limit-…` 分支、964 个脏文件，见 R:x3_gdconfig_subtree_migration）。脚本一见 `gdconfig/.git` 就按「独立配置仓」逻辑走：不带 `--no-checkout` 会先查干净度 → 直接拒；**写命令（add-row / update-row / delete-row / export）会在那个嵌套老仓里 checkout / stash**，等于动老仓 —— 我们已裁定老仓禁用。⇒ 改配置照旧走 `x3-config-export`（改 tsv → MR → jolt_verify），这个包装**只当查询器**。等嵌套 `.git` 清掉、gdconfig 变成主仓普通目录后，脚本会自动短路成「代码分支即配置版本」，那时写命令才可考虑。

## 我们的铁律（覆盖真源里和我们冲突的说法）
- ☠ **本地 `C:\x3-project` 工作区可能落后远端几百个提交**（2026-09-23 落后 314）。查「线上/远端到底配了什么」时，脚本读的是本地 checkout；要真源就 `git -C C:\x3-project show origin/<分支>:gdconfig/tsv/<表>.tsv`，或先 `git fetch` 再 `git checkout origin/<分支> -- gdconfig/tsv/<表>.tsv`（会动工作区，先看 `git status`）。
- ☠ 改配置只改 tsv、不碰 xlsx，改完走 MR 不直推（W:x3_protected_branch_mr）。脚本的 `export` 本地导表要显式传 `--tableprotogen-root`（默认路径是别人的本机路径）；我们平时不用它导表，走 `x3-config-export` 的 jolt 流程。
- ☠ 老仓 `C:\x3\gdconfig` 全禁用；这个脚本只认 x3-project 仓内 `gdconfig/`，正好。
- 列位速查仍用我们的 `KB\方法论\tools\x3_tsv_cols.py`（`--ref origin/dev_festival` 直接读远端）；两个工具分工：它查远端列位，`config_repo.py` 查本地行内容 + 跨表搜。

## 关联
盘点与取舍：`C:\ADHD_agent\KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md` §一 A 组 · memory `reference_x3_project_repo.md`
