# 26周年史诗皮肤礼包 + ActvType87 礼包壳 —— master 侧 revert 的配置改动风险审查（FINAL）

- **审查对象**：`3f67086c`（gdconfig，分支 `revert-actvtype87-master-20260903`，基线 `fa1e1e30` = `origin/master`）
  revert 的是 `3554fdf2`「X3NEW-周年史诗皮肤礼包x2($39.99) 配置+i18n+新ActvType87」
- **审查日期**：2026-09-03　**结论**：**配置层面可推，但推 master 前有 2 个必须先答的问题**（撤除意图 / iGame 是否已有 87 型实例）
- 已 push（`origin/revert-actvtype87-master-20260903` 同 SHA），**未合 master**
- 项目状态见 memory `x3-anniv-skinpack-9999-open-questions`；方法论见 `x3-config-sibling-row-review` 第 11 条

## 0. 环境异常（不影响结论，但要知道）

审查中途 `C:\X3\gdconfig-revert-actv87-master-20260903` 被外部清空（`ls -a` 只剩 `.` `..`，`.git` 指针文件消失）→ 目录内所有 git 命令 `exit 128`。
**commit 对象与两侧 ref 都在主库完好，无数据丢失**。后半程改用 `git --git-dir=C:/X3/gdconfig/.git` 直读对象库跑完全部检查。
这条已沉淀成通用救场链路（memory `x3-config-static-check-gotchas`）并固化进 `x3_actv_crosscut.py` 的 `_gitdir()`。

## 1. 改动是什么（10 文件 / +1 −36）

| 文件 | 撤销内容 |
|---|---|
| `ActvOnline__ActvOnline.tsv` | 删 106106 / 106107（ActvType 87 皮肤直购位，`IsOn=1` `TimeController=0`，col52 `ActivityBoundPacks`=19242/19243） |
| `Pack__Pack.tsv` | 删 19242（赛米拉 $39.99/档113）/ 19243（玛琳娜） |
| `Reward__Reward.tsv` | 删 16104821-830（两组各 5 行：皮肤+20000钻+200VIP点+10钥匙+10罗盘） |
| `Item__Item.tsv` | 删 5301703 / 5303303（皮肤兑换道具） |
| `ItemObtain__ItemObtain.tsv` | 删 100570 / 100571 |
| `Hero__HeroSkin.tsv` | 删 101703 / 103303 |
| `i18n/Text__Text.tsv` | 删 7 组 key（Name/Desc/Tag/CollectTxt/ObtainTips × 皮肤·道具·礼包·活动） |
| `ConstConfig__ConstCfg.tsv` | **删 `ActivityBoundGiftPackTypes`**（横切开关，见 §3） |
| `def/actvonline_def.py` | 删 `ACTV_TYPE_GIFT_SHELF = 87` + 从 `SINGLE_SERVER_ACTIVITY_TYPES` 移除（释放登记簿 87 占号） |
| `PostProcessData.py` | 同步从 `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE` 移除 87 |

## 2. 全绿项（不必重查）

- **残留**：目标分支上 `ActvType=87` 活行 **0** 条；87 的 def 与 TC 豁免名单同步移除，无半截状态。
- **悬空引用**：被删 12 个 ID 无真实外部引用。三处假命中已逐一判掉：
  - `Reward__Reward.tsv` 的 19242/19243 是**该表自己的主键**（回声币/研究加速，赛季声望榜），撞号巧合；
  - `Hero__Hero.tsv:58` col9 的 `101701|101702|101703|101704` 表头第 3 行声明是 **`HeroTalent`**，不是 HeroSkin（`Hero__HeroTalent.tsv:15` 有 101703）→ 不悬空。**光看数字必误报**；
  - `Date__MemoryShowcase` / `ActvPuzzleReward` / `ActvVoyageEvent` 的 101703/103303 均为各表自身主键。
- **i18n 无连坐**：7 组 key 零残留；被删行 col3（中文修改备份）里列出的 36 个**存量** key（`TXT_HeroSkin_CollectTxt_102201`、`Text_Fish_Quality_Epic`、`TXT_Pack_Tag_10502` 等）全部另有归属行，没有存量文案跟着丢。
- **没吞后续修改**：被删行在 `3554fdf2` 版与 `fa1e1e30`(master) 版行 md5 全等；`3554fdf2..fa1e1e30` 之间没人再动过这些行。
- **ActvGroupSchedule**：master / 本分支 / qa 上都没有指向 106106/106107 的调度行（只有 dev_festival 有 2 条，见 §4）。

## 3. 【中】revert 范围横切出了「87 礼包位」—— 结论安全，但要问程序一句

一并删掉的 `ConstCfg.ActivityBoundGiftPackTypes`（`int[]`，值 `1`）**不是 87 专属**：它是 `ActvOnline` col52 `ActivityBoundPacks` 的「活动开启即下发 gift + 拍脸」PackType 白名单，master 上另有 **16 个存量活动**在用 col52：

| ActvType | 活动 |
|---|---|
| 60 | 海妖转盘 106002 / 106005 / 深渊藏珍 106006 |
| 65 | 推币机 106501-106505 |
| 68 | 陨星之争 106801-106804 |
| 74 | 与她同游 10072101-10072103 |
| 81 | 26马戏节-马戏团寻宝 103101 |

**但该 key 是 `3554fdf2`(09-01) 才新加的**，09-01 之前这 16 个活动一直正常跑 → 删回去是**回已知良好态，配置侧安全**。
唯一残留问题：09-01 之后是否已发过读该 key 的客户端/服务端包、且**不容忍 key 缺失**。注释写「留空=谁都不下发」说明代码有兜底，但「留空」与「key 不存在」是两回事 → **问一句程序即可**。

## 4. 【高】撤除只做在 master，dev_festival 是确定的破坏点

| 分支 | Pack 19242 | ActvType 87 活行 | ConstCfg key | 调度行→106106/107 | `3554fdf2` 是祖先 |
|---|---|---|---|---|---|
| master / qa / dev | 39.99 / 113 | 2 | 有 | 0 | 是 |
| **dev_festival** | **99.99 / 115** | 2 | 有 | **2**（10736/10737） | **否**（内容是它自己 commit 的） |
| 本 revert 分支 | 已删 | 0 | 已删 | 0 | — |

⚠️ **判「谁还带着 feature」不能只看 `branch --contains <sha>`**：dev_festival 有全套 87 皮肤位行，但 `3554fdf2` 不是它祖先，`--contains` 查不到它。必须**同时按内容比行 md5**（`revert-audit` 的 ⑤ 已两路都跑）。

`revert-audit` 扫全部 22 条被删行的结果：dev_festival 侧有 **10 行**与 feature 原版不一致 →
`ActvOnline#106106`、`ActvOnline#106107`、`Pack#19242`、`Pack#19243`、`Text#TXT_Pack_Desc_19242/3`、`Text#TXT_Item_Desc_5301703/5303303`、`Text#TXT_ActvOnline_ActvDesc_106106/7`。
revert 把整行删掉 → 后续任一方向合并都会撞两处：

1. **modify/delete 真冲突 ×10 行**：`tsv3way` 是 **cell 级** driver，解不了行级「一边删一边改」，会落 `.merge_conflicts_pending.json` 等人工裁决；
2. **跨表引用悬空 ×2**：dev_festival 的 10736/10737 调度行 ActvID 指向已删活动，导表跨表引用校验会命中。

另需知道：qa 上的 W2 $99.99 涨价**已被显式撤回**（`b43b5f46` Revert，经 `a583a450` 合入 qa），不是 merge driver 静默丢改动。99.99 现在只活在 dev_festival 一处。

### 必须先答（决定怎么推）

**Q1 撤除意图** —— 「87 礼包位彻底下线」还是「master 临时撤、dev 侧继续开发」？
- 彻底下线 → revert 要配套做到 qa / dev / dev_festival，dev_festival 那 10 行 + 2 条调度行按上面手工裁决；
- 只撤 master → `master→qa→dev` 回流时**必须把这个 revert 排除掉**，否则会把 dev 侧成果一起删了。

## 5. 【高】106106/106107 是 TC=0 的 iGame 提单壳 —— 需确认无已部署实例

两行都是 `IsOn=1` / `TimeController=0`，窗口完全在 iGame 侧。若 prod 或 dev 已经提过 87 型活动单，删掉 ActvOnline 行会让**已部署实例指向不存在的配置**。配置仓里查不到这个信息。

**Q2**：推 master 前在 iGame 确认无 ActvType 87 活动实例。（原注释「⚠️登记簿占号待确认」也说明 87 号本身还没定，revert 释放占号这点是合理的。）

## 6. 【中】导表终审缺失

按既有教训「静态推导导表闸门会推错，直接跑 `ExportTable.py` 才是终审」（memory `x3-config-static-check-gotchas`）。工作目录被清空、`Tools/` 也没了，**这一步没跑**。
静态面是干净的（无残留 87 活行 + SKIP 名单同步移除 → TC=0 门禁不会触发），但**没有实跑背书**。重建 worktree 后补一次。

## 7. 开 MR

按 CLAUDE.md 硬性规则**显式带 `target_branch=master`**（本仓 GitLab 默认分支就是 master，这次目标确实是 master，但仍要写死避免歧义）。
自检口诀：`git diff --name-only origin/master...revert-actvtype87-master-20260903 | wc -l` 应为 **10**，MR 页面对不上就是目标选错了。

## 8. 复现命令

```bash
# 环境被清空也能跑（只读对象库）
export X3_GITDIR=C:/X3/gdconfig/.git

# 一条命令跑完五步法（残留/悬空/i18n连坐/吞改/分支矩阵）
python "C:/ADHD_agent/KB/方法论/tools/x3_actv_crosscut.py" revert-audit 3f67086c \
        origin/master,origin/qa,origin/dev,origin/dev_festival

# 单点复核
G="--git-dir=C:/X3/gdconfig/.git"
git $G show fa1e1e30:tsv/ActvOnline__ActvOnline.tsv | awk -F'\t' 'NR>6&&$6==87'          # 残留 87 活行
git $G show origin/dev_festival:tsv/ActvOnline__ActvGroupSchedule.tsv | grep -wE '106106|106107'
for b in origin/master origin/qa origin/dev origin/dev_festival; do
  printf '%-40s ' $b; git $G show $b:tsv/Pack__Pack.tsv | awk -F'\t' '$1==19242{print $7"/"$8}'
done
# 谁在用 ActivityBoundPacks(col52) —— 判 ConstCfg 横切影响面
git $G show fa1e1e30:tsv/ActvOnline__ActvOnline.tsv | awk -F'\t' 'NR>6&&$52!=""{print $1"\t类型"$6"\t"$2}'

# 待补：重建 worktree 后跑导表终审
# python Tools/table_exporter/ExportTable.py   （见 x3_skill_download.md）
```
