# 搬运案用到的工具（参数已于 2026-09-23 对过 `--help` / argparse 源码）

`T\` = `C:\ADHD_agent\KB\方法论\tools\`。只列本 skill 各步用到的；全目录见 memory `reference_x3_kb_tools_catalog.md`。

## ☠ 先读：读哪个仓

- **2026-09-23 已修**：下表工具的默认值/示例已全部切到 `C:\x3-project`（共用 `x3_repo_root.py`：传 `x3-project\gdconfig` 自动回退仓根、表路径加 `gdconfig/tsv/`；老仓路径拒绝 exit2）。
  改过的：`x3_id_crossbranch_check`（`--repo` 默认 x3-project，老式 `tsv/` 前缀自动规整）/ `x3_dk_audit`（`X3_TSV` 默认新仓）/ `x3_find_referrers` `x3_item_drop_map` `x3_activity_audit`（`--repo` 默认 x3-project）/
  `x3_pack_rate_compare` `x3_pack_dump`（带 `--branch` 时不再静默读老仓）/ `x3_id_freescan`（新增 CLI `--table --col --range [--need]`）。
- 自检（任何**没在上面名单里**的工具第一次用）：`git -C C:\x3-project\gdconfig rev-parse origin/dev_festival` 与
  `git -C C:\x3-project rev-parse origin/dev_festival` 两值不同 ⇒ 前者是老仓；约 32 个未修工具仍默认老仓，见 R:x3_kb_tools_catalog。

## Step 1 摸底

| 工具 | 签名 |
|---|---|
| `C:\ADHD_agent\skills\unity-prefab-tools\prefab_code_binding_map.py` | `--assets <Assets绝对路径> --prefabs <相对Assets,逗号分隔> --keyword <模块词> [--code-root <子目录>]` |
| `T\html_extract_assets.py` | `<单文件.html> <输出目录> [--skip-existing <目录>]`（美需内嵌参考图反导出） |

## Step 3 数值

| 工具 | 签名 |
|---|---|
| `T\x3_pack_rate_compare.py` | `{item,chain,group,bptrack} [target] --repo <gdconfig> [--item ID] [--track 免费/高级/至尊] [--vs ChainPack] [--branch ref]` |
| `T\x3_pack_dump.py` | `{pack,reward} <ids…> --repo <gdconfig> [--branch ref] [--item ID]` |
| `T\x3_item_drop_map.py` | `<道具ID…> --repo <gdconfig> [--name 关键词] [--verbose]`（☠不扫 `Shop__ShopItemCfg`） |
| `T\x3_currency_channel_map.py` | `<道具ID…> --repo <gdconfig或tsv目录> [--json out]` |

## Step 4 配置

| 工具 | 签名 |
|---|---|
| `T\x3_id_crossbranch_check.py` | `--spec <spec.tsv> [--branches origin/dev,origin/dev_festival] [--repo C:\x3-project]`（2026-09-23 起默认 x3-project，不再需要 `X3_GDCONFIG_REPO`）；spec 每行 `gdconfig/tsv/<表>.tsv<TAB><0基列><TAB><ID或a-b><TAB><说明>`（**已实测**：108501 在 dev / dev_festival 均★已占） |
| `T\x3_id_freescan.py` | `--table gdconfig/tsv/<表>.tsv --col <0基列> --range <lo>-<hi> [--need N]`（2026-09-23 新增 CLI；实测 108495-108520 已占 [108501]） |
| `T\x3_find_referrers.py` | `--id <ID> [--repo C:\x3-project] [--exclude 表名子串,…] [--with-self]`（2026-09-23 起 `--repo` 默认 x3-project，读 `gdconfig\tsv` 磁盘） |
| `T\x3_clone_group_align.py` | `--file <相对repo的tsv> --group-col N --value-col N --src-base B --dst-base B1,B2 --span N [--assert-cols c1,c2] [--repo R] [--apply]`（默认预演） |
| `x3-config-export\scripts\tsv_edit.py` | `[--repo R] {show,set,remove,add,delrow,clonerow}`；`clonerow --file F --from <模板ID> --new-id <新ID> [--after 锚] [--set COL=VAL]… [--dry-run]`（⚠️主仓有隔离闸门，须在 worktree 里跑） |
| `x3-config-export\scripts\jolt_verify.py` | `<分支名> [其余参数透传]` |
| `T\x3_row_sync_branch.py` | `--src-repo --base --head --dst-repo --files <tsv…> [--key-col 0] [--dry-run]`（跨分支搬行，替代 cherry-pick/stash pop） |

## Step 5 美术 / DK / prefab

| 工具 | 签名 |
|---|---|
| `C:\ADHD_agent\KB\方法论\活动程序开发\tools\x2x3_asset_port.py` | 子命令 `index` / `plan`(默认预演, `--go` 写盘) / `paths` / `stripcomp` / `dupes` / `dangling`(收口必跑) / `scripts` |
| `T\x3_dk_register.py` | `--ns <命名空间> [--add DK=png] [--anchor DK=锚DK] [--repoint DK=png] [--objdir D] [--repo <client根>] [--verify-only]`（不传 `--repo` 会落主工作区，别省） |
| `T\x3_dk_registry_check.py` | `[dks…] [--ref R] [--file F] [--ns NS…] [--fast] [--refresh] [--only-bad]`（Display key 不带 `DK_` 前缀） |
| `T\x3_dk_audit.py` | `[--grep G] [--keys K…] [--only-bad]`；tsv 位置靠环境变量 `X3_TSV`（默认指老 worktree，必设） |
| `T\x3_img_compare.py` | `--images <ref> <候选…> --out <png> [--box l,t,r,b 相对坐标, 可重复] [--labels …]` |

## Step 6 i18n

| 工具 | 签名 |
|---|---|
| `T\x3_reskin_audit.py` | `--repo <gdconfig> --old <旧主题词,…> [--keyprefix TXT_xxx_] [--refsrc 引用表,…] [--max N]` |
| `T\x3_i18n_key_audit.py` | `[--tables T…] [--all] [--ids ID…] [--min-cov X]`（在 gdconfig 根目录下跑） |
| `C:\ADHD_agent\KB\方法论\活动程序开发\tools\x2_i18n_to_x3.py` | 子命令 `check` / `land` |

## Step 7 交接

| 工具 | 签名 |
|---|---|
| `x3-festival-precheck\scripts\precheck.py` | `--repo C:\x3-project\gdconfig --group <G[,G]> [--ref origin/dev_festival] [--prev-kw 上期词] [--prev-id cfgID] [--client C:\x3-project] [--scope IDs] [--scope-from-diff base] [--numeric-diff 本期:上期,…] [--out F]`（内部已把 `gdconfig` 回退到仓根读） |
| `x3-festival-precheck\scripts\bug_library.py` | `[--type 玩法] [--since YYYY-MM-DD] [--list] [--refresh]` |
