# 审查报告 · 弹弹乐榜奖重构 + 80000 档 + 宝箱 DK，qa 基线重做（gdconfig `523e92dc`，分支 `qa_marble_20260907`）

**日期**：2026-09-07 ｜ **基线**：`origin/qa` = `81818c58` ｜ **改动**：4 tsv（ActvMarble / ActvMarbleReward / Item / Reward），+29 −44
**性质**：dev_festival 三笔（656d8fd1 / 9314c581 / d0a389f1）在 qa 基线按「组 + ItemID」重做，非 cherry-pick（Reward 行 ID 两分支已分叉：qa 41001400~429 vs dev_festival 41000612~658）。

## 1. 结论
配置与 dev_festival 逐行一致、导表实跑与静态校验全绿。**2 个合并前待确认项**都在 tsv 之外：① 已开活动实例上的下标漂移（同 `审查报告_FINAL.md` F1，本次在 qa 服务端代码确认为下标存储）；② 宝箱 DK 依赖未合 qa 的客户端 MR。

## 2. 已验证
| 检查 | 结果 |
|---|---|
| 对齐 dev_festival | ActvMarble / ActvMarbleReward / Item 1231 逐行一致；Reward 2075~2082 按组+ItemID 内容一致，仅 2081 组 Order 列 qa 1/2/3 vs dev_festival 2/3/4（展示排序，无功能影响） |
| 导表终审 `Tools/table_exporter/ExportTable.py` 直跑 | exit 0、零 Exception、protoc + i18n + MD5 三签名；产物 16:17 晚于 commit 16:00；`ActvMarbleData.py` TaskTargets 12 档、`ServerRank: 0`；`ActvMarbleRewardData.py` 含 8501414；`ItemData.py` 含新 DK |
| `pre_push_check.py --dry-run HEAD origin/qa` | 全绿（不带 ref 会因 origin 上无该分支报「解析 ref 失败」，是脚本行为不是校验结论） |
| ServerRank 清空 | qa 客户端 `UIActvMarble.RefreshRanks` 对 ≤0 走 Hide；qa 服务端 `ActivityMeta.Marble.cs` 仅 >0 时 UpdateActivityRankScore；CircusGacha / LuckyWheel / MechaWheel / Crafting 同列留空是惯例。Rank 2009 + 奖励组 2083~2090 成孤儿配置，不阻塞 |
| 引用完整性 | 删除的 16 行 Reward 行 ID 全库无引用；15170 / 15165 / 52003 在 qa 已存在；85014 组 idx0~11 与 12 档一一对应；ActvOnline 101030 仍指 ContentID 8501 / RankID 2008 |

## 3. 待确认（合并前）
**F1 · 下标漂移（条件性 P0）**：x3-project `origin/qa` 的 `server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Marble.cs:527` 用 `taskRewardIdx` 下标 while 推进。qa 环境若 101030（iGame 部署，TimeController=0）已开且有账号累计弹珠币 ≥100000：idx=10 会重领 100000 档 52003×15，永远拿不到 80000 档 15170；≥140000 再重领 140000 档。60000~99999 段无影响。**本次未查 iGame**，合并前先查；推 master 时重复确认。

**F2 · 客户端 DK**：`DK_icon_global_marble_chest` 在 x3-project `origin/qa` 不存在，只在 `feature/anniv-marble-chest-icon-qa-20260907`（`1d885ba`，改 Display_Item.asset / Path_Item.asset + png + meta，内容完整）与 dev_festival。配置 MR 与该客户端 MR 必须同批合 qa，否则道具 1231 图标空白。

## 4. 复现命令
```
git diff --stat origin/qa...HEAD
diff <(grep -P '^\d+\t20(7[5-9]|8[0-2])\t' tsv/Reward__Reward.tsv | cut -f2- | sort) \
     <(git show origin/dev_festival:tsv/Reward__Reward.tsv | grep -P '^\d+\t20(7[5-9]|8[0-2])\t' | cut -f2- | sort)
cd Tools/table_exporter && python ExportTable.py          # 产物在 temp_dev/
python scripts/pre_push_check.py --dry-run HEAD origin/qa
G="git --git-dir=C:/x3-project/.git --work-tree=C:/x3-project"
$G grep -c DK_icon_global_marble_chest origin/qa -- client/Assets/Res/Config/DisplayKey/Path_Item.asset   # rc=1 → 未注册
$G grep -n 'targets\[marbleData.taskRewardIdx\]' origin/qa -- server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Marble.cs
```
> 坑：worktree 会话里 `cd C:/x3-project/... && git …` 会被重置回 gdconfig 主 worktree 并静默给出 gdconfig 的结果（分支名同为 qa_marble_20260907 时以假乱真），必须用 `--git-dir`。
