# 合并审计工具：签名 / x3-project 布局兼容 / 假阳性

2026-09-23 逐个核过源码和 `--help`。KB 工具目录 `T=C:\ADHD_agent\KB\方法论\tools`。
gdconfig 2026-09-18 并入 x3-project 后表路径多了 `gdconfig/` 前缀，**多数工具是按老仓 `tsv/` 布局写的**。

## 兼容矩阵

| 工具 | 真实签名（argparse / sys.argv） | 在 x3-project 原样跑 | 用法 |
|---|---|---|---|
| `x3_merge_lossaudit.py` | `base ours theirs [--merged REV]`；不给 `--merged` 审**当前工作区** | ✅ 2026-09-23 已修：认 `gdconfig/tsv/`，`--repo` 默认 cwd；无配置改动 exit2 / 前缀不匹配 exit3 / rev 错 exit4，不再假绿 | 直接用原件，`--repo <worktree 根>` |
| `x3_merge_valueaudit.py` | `<merge_sha> [...] [--repo] [--max-report]`，自己算 base=merge-base(^1,^2) | ✅ 2026-09-23 已修：`--repo` 默认 `C:\x3-project`；rev 错 exit4、0 张表 exit2 | 直接用原件；仍要**看回显 `表数=` 是否 >0、提交是不是你那笔** |
| `x3_merge_id_collide.py` | `[since日期] [branch] [--repo] [--family Pack]`，扫 branch 上 since 起的 first-parent 合并 | ✅ 2026-09-23 已修：`--repo` 默认 `C:\x3-project` | 直接用原件；`$(date +%F) HEAD`，在输出里找自己 sha 前 8 位；换表族用 `--family` |
| `x3_i18n_key_diff.py` | `rev_a rev_b [--repo] [--prefix] [--expect k1,k2] [--limit]` | ✅ 2026-09-23 已修：读 `gdconfig/tsv/i18n/…`，`--repo` 默认 `C:\x3-project` | 直接用原件，`--repo <worktree>` |
| `x3_merge_serial_scan.py` | `ours_before theirs merged [--now REV] [--table] [--key-cols 1,3] [--skip-cols] [--repo]`；或 `--rowid-check REV_A REV_B` | ✅ 显式传 `--table gdconfig/tsv/<表>` 和 `--repo` 即可 | 默认全列比，**别用 `--skip-cols` 缩小**；`--rowid-check` 给「几百行 diff 是不是只是行号平移」定性 |
| `x3_merge_reward_group_resolve.py` | `--repo REPO [--file] --base --ours --theirs [--apply]` | ✅ 传 `--file gdconfig/tsv/Reward__Reward.tsv` | 不带 `--apply` 只报告；`--apply` 按三个 rev 重写整表（覆盖工作区里的手工改动），写盘前自检组内连号 |
| `x3_merge_asset_loss_check.py` | `[merge] [--range A..B] [--list]`，git 在 cwd 跑 | ✅ cwd=worktree 或主仓 | 客户端侧：零内容合并 + 逐父被吞的实体资源 |
| `x3_tsv_content_diff.py` | `path old_ref [new_ref] [--key-col N] [--id-mode]`，git 在 cwd 跑 | ✅ path 写 `gdconfig/tsv/<表>` | 按内容多重集比，忽略行 ID 平移；主键稳定的表加 `--id-mode` |
| 官方 `gdconfig/scripts/pre_push_check.py` | `--dry-run [local_ref [remote_ref]]` | ✅ 两种布局都认；git 在 cwd 跑 ⇒ cwd 必须是主仓根或 worktree 根，**不能是 gdconfig/** | 硬拦截 = 0 |
| 官方 `gdconfig/scripts/i18n_check.py` | `{keys,refs,codertid,override,all}` | ✅ 按脚本位置读盘上 tsv | 合并动过 i18n 必跑 `override`，命中 0 |

（2026-09-23 起上面 4 个工具原件已修，不再需要 `mono_copies.py` 补丁副本，该脚本已删除。）

## 三类常见假阳性（红了先排除这些）

1. **让号**：`row_add_conflict` 让号后 L1 必报「我方侧丢 N 个主键」。判据 = 旧号行和新号行除 col0 外逐字节一致（conflict_audit「⑯补二 坑3」）。
2. **对侧有意删除**：三方比，`目标有 && HEAD 有 && 结果没有` 才是真丢；对侧删的要用 `git log -S'<id>' origin/<对侧> -- <表>` 看删除那笔的 message，写「下架/移除」= 有意，是 Merge/Revert = 事故（overwrite_audit「第二个盲区」）。
3. **跨行 cell / 打包 key**：报出来的「主键」是一段中文正文 = 跨行 cell 的续行；i18n col0 是 `A|B|C`，必须拆 key 比（overwrite_audit「三个必踩的假阳性」）。

## 各层盲区

| 层 | 查不出 |
|---|---|
| L1 丢行 | 组还在但组内少行；行还在但值被换回旧值；串列 |
| L2 值级 | 两侧各建同 ID 不同内容（撞号）；结果「变成第三值」时混在待判定里 |
| L3 串列 | 丢行、撞号；只扫一张表（默认 Reward），别的表要换 `--table` |
| L4 撞号 | 只扫 Pack 家族；换号后引用方被后续合并合回旧值（要比「被引用的行是不是引用方期望的东西」） |
| 全部 | 组内 DisplayOrder 重复、ID 不连续 → 靠 `pre_push_check` 硬拦 + `ExportTable.py` 兜底 |

## 相关但本 skill 不默认用的
`x3_merge_row_audit.py` / `x3_merge_postcheck.py` / `x3_i18n_keyset_diff.py` / `x3_merge_conflict_triage.py` / `x3_ref_integrity_check.py`
2026-09-23：前三个（row_audit / postcheck / keyset_diff）已切 x3-project 默认（`--repo` 默认 `C:\x3-project`，`gdconfig/tsv/` 前缀）；
后两个（conflict_triage / ref_integrity_check）仍是老仓写法、未改，要用先读源码。
