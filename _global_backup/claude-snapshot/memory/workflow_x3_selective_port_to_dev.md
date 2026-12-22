---
name: workflow_x3_selective_port_to_dev
description: X3 节日分支只搬部分功能进 dev（不能整支合并时）的做法：以节日分支 tip 为准 + git blame 判每行来源；合并提交里的改号/挪目录是头号坑
metadata:
  node_type: memory
  type: project
  originSessionId: 1dbe1122-3690-45c8-8ffd-b26a129977b8
  modified: 2026-10-28T11:45:12.220Z
---

**场景**：节日分支（如 dev_festival_11）混着这次不上的功能，只搬其中一批进 dev。整支合会带进别的功能，tsv 又禁 cherry-pick。

**做法**（2026-10-28 黑五第1包 → MR !4592，脚本+说明在 `KB\产出-数值设计\X3_11月黑五节日\黑五第1包搬dev_20261028\`）：
- tsv 以节日分支 **tip 的内容为准**，`git blame <merge-base>..tip` 判每行由哪个提交写入：本批提交 → 搬；排除功能 → 不搬；已在 dev 的提交 → 跳过；合并提交写的行按 key/内容认领并逐条复核。
- 被排除功能改过的本批行（如预购 106911 被集卡册加了回收币）→ 取 tip 再把那几格还原。
- Text 按单 key 搬：`TXT_<表>_<字段>_<ID>` 只在该行已搬时才搬；打包行拆开，防 key 重复。
- 拼提交用 plumbing，**底固定成具体 sha**（后台 fetch 会让 origin/dev 中途移动，tsv 算的底和拼的底不一致会冲掉 dev 新行）。最后再正常 merge 一次最新 dev（走 tsv 驱动 + 四层审计）。
- 收口必跑：结果每一行要么 = dev，要么 = tip，例外逐条认领（verify_rows.py）。

**Why**：第一版只追普通提交，漏了合并提交里的让号/挪目录（Skin 1019→1025、头衔 126→132、纪念卡卡面 Resources→Spirits、门头 Skin14→15 等），黑五用了旧号，直接盖掉 dev 上别人的行。撞号改号提交本身也会顺带改别的功能的行（海妖地牢 Reward、钓鱼 EmbeddedTask），blame 会算到本批头上，要人工剔。

**How to apply**：
- 搬之前先查 dev 的资源规则有没有变：**dev 10-21 起道具/活动图标库拆了分页图集，新图必须放 `ItemIcons/New`、`Activity/New`**，放根目录会让提审包打包被 CheckSplitAtlasFolders 拦（guid 不变，挪文件 + 改 Path objPath）。
- 链式礼包（ActvType 63）ContentID 与 ChainPackID 惯例同号，改号两列一起改。
- 相关：[[workflow_x3_config_merge_truth]] · [[feedback_id_collision_yield_to_earlier]] · [[workflow_x3_dk_registration]]

## 整支合并 df11→df（10-29 !4633）补充的坑
- **文本没冲突≠能编译**：合完必须编服务端四个工程（GameServer/CenterServer/MapServer Hotfix + Tests）。本次两处只在编译时暴露：dev 把 `NotifyDeliveryGift` 改成返回 bool，df11 钓鱼还写 `return;`；dev 10-23 新增分析器 RA1018（池化类型引用字段初值必须 null，Initialize 创建/Reset 清空），df11 工会团购的 `readonly SemaphoreSlim Gate = new(1,1)` 触发。
- 合并在稀疏 worktree：检出范围外的冲突文件要 `git add --sparse`；协议生成器还要 `client/Assets/TFWCore`（Editor/ProtogenCore.cs）。
- 配置协议字段号由 GenProto 的排序字典决定：两侧都给同一张表加列时，已发布字段必须排在前面（Skin：UnlockTime=17 在 Preview=19 前）。
- Path_* 合并取并集后，keys 段和 values 段可能顺序不同步，必须按 keys 重排 values（下标配对）。
- pre-commit 的 removed-font 检查会扫 AIDocs 下的 prefab 存档快照；确认 client/server 零引用后用 `SKIP_REMOVED_FONT_CHECK=1`（钩子自带的误报开关），只跳这一项。
- ☠单个代码文件从 df 搬到 master 时，别整文件 checkout，要按源提交的 diff 用 apply -3 打上去（11-13 集卡册整文件搬会删掉 master 的曝光埋点 e630dc9b7ce）。
- 11-13 df→master 盘点（d1）：先按文件 blob 比 master tip（255 个里 168 个已相同），剩下的逐行三方比对。行级 BOTH 多半只是 Text 行打包或白名单顺序不同，必须做去打包、按集合比较后才算真差。还要识别 master 比 df 新的文件（图标修正、图集分页），这类不能搬。工具和范例：`KB\产出-配置生成\X3_df合集提dev_master_20261112\d1_master补11月df内容_20261113\`（tsv3way.py / both_cmp.py）。
- 把几个 MR 并成合集（11-13 !5525）：先从最新目标分支新开分支，旧 MR 分支开着时不往上追加。各 MR 的文件清单要用「它自己的 base..tip」来取，别用「最新 master..tip」，否则会把 master 新进的别人的文件也算进来（实测出现 53 个路径，正确是 22 个）。二进制文件按 blob checkout 搬，搬完核对大小和 LFS oid；tsv 断言旧值后重新改。新单开好后，旧单先留言「已并入 !N」再关闭。

- 11-17 重放未合 WIP 分支到 df 的快判：对分支改的每个文件跑 `git log <WIP基底>..origin/dev_festival -- <file>`；df 上 0 提交的文件直接取 WIP 版（大 prefab 也安全，不会丢 df 改动），有提交的用 `git merge-file` 三方合并；tsv 用 `x3_row_sync_baseline_check.py` 先查撞号/冲突（老虎机第6轮 Reward 行号已被钓鱼占用就是这样查出来的）。
- ☠11-17 两单改「同一行不同列」（!5760 改 ActvOnline 103795 白名单列49，!5765 改同行 ItemRecycle 列44）：`x3_row_sync_branch` 按整行搬会把先合那单的列冲掉，baseline_check 会把这行报冲突 ⇒ 冲突行改为**按列补丁**：断言目标该列==基线，再只写自己改的那列（范例 `老虎机正式数值_20261104/tools/r6_actvonline_fieldlevel_20261117.py`），其余行照常 row_sync。GitLab 无 tsv 驱动，这种同行不同列也判冲突，后合的单必须这样重建。
- ☠11-17 df→master 整合 !5781 两个新坑：①tsv 表头不一定是 6 行——ActvOnline 说明格是多行引号，表头到「ID	」字段名行共 65 行；按 6 行跳表头会漏掉加列 MR 的类型行（导表报 `<列名> attr_name not existed`），还会把表头续行当数据行插入。判表头一律找以 `ID	` 开头的那一行；加列的 MR 在「master 表头==df 基线表头」时整块换成 df tip 表头。②df 的 `ItemIcons/AtlasItmeIcons_P10` 是 zhangli 直推新建的，master 没有；master 惯例是 New/ 图标加进 P8（照 77b9b0fa79e），别把 P10 整个搬过去。③逐列重放脚本 `D:\X3_bf_master\colsync.py`（整行==基线才整行换；否则只改 base→head 变的列并断言目标==基线；白名单列按集合增删补到目标原顺序）。
- ☠11-18 df→dev 整合 !5799 补充：①目标分支做着做着会前进（dev 3 小时进 12 提交）→ 别 git merge（tsv 驱动吞行），把自己的提交当一个整体「MR」在最新 tip 上重放（代码 apply -3、tsv 用 colsync2 逐列），门禁全部重跑；旧提交留本地 backup 分支。②离线客户端编译报 TFWCore 新符号（OrderForAttribute/HasOrderTable）= 工具引用共享主仓旧 TFWCore DLL，不是本单问题：用同工具编「原样目标 tip」对照，错误集合一致即判本单 0 新增。③审计脚本里 `git -C C:/x3-project show HEAD:` 取的是主仓 HEAD 不是 worktree，必须用具体 sha（11-18 一次误报 1000+ 丢行）。④LFS 推全核验：LFS batch API 以 download 查每个 oid，`objects[*]` 无 error 即服务器有。

- 11-23 续册 master→dev 实战做法：功能分支中间合过目标分支时，先求 base=`git merge-base origin/master <功能tip>`，再导出 `git diff --binary --output=feature.patch base tip -- . ':(exclude)client/Assets/Res/Config/ProtoGen'`（用 git 自带的 --output，不要用 PowerShell 管道，会把二进制 hunk 写坏）。然后在新分支（从 origin/dev 切出）上 `git apply --3way --index`，tsv 改动会自动走 tsv_merge_pro。接着在本人 WT 跑 ExportTable，把生成物拷回去。之后跑 `KB\方法论\tools\x3_port_row_loss_check.py` 对 origin/dev 查零丢行，再编译、跑测试。49 个文件约 15 分钟搞定，不用 cherry-pick。
