# C040 · T0061 圣诞 W3 MR 增量复审

**静态复审通过，暂不合并。** T0044 P1–P4 与本轮三项修复均已在配套差异中找到，未发现需退回的确定缺陷。未实查两端编译、合后导表、R1、实装、线上库存和实单。配置 38 行未核，代码 C03/C08 未核，均不作为发布通过依据。本人 Unity 验证前合入岗一律 ask。仅审 !7947 → !7930，不代审整合 !7952/!7953、另线 !7633 或已审 !7929。未使用共享 Unity、改项目、合入或部署。

2026-12-22 16:07:23 +08 回读 GitLab，两个 MR SHA 与源 tip 分别一致。上游没给完整 SHA，无法与未提供值独立核对。

|MR|源 → 目标|head|提交时间 +08|审查|
|---|---|---|---|---|
|[!7947](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7947)|fix/C040-T0050-config → fix/C040-T0028-master|baee4788d030bb120bc31b8273911362e5f48f22|12-22 15:38:53|配置、16语通过|
|[!7930](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7930)|fix/C040-T0028-master → master|c74af8c1533eeaf8791078d7cba44d35119e716c|12-22 15:38:46|代码通过，原资源未变，须配 !7947|

## 一、真问题与复核

**新增退回 0 项。** 以下为原问题复核结果。!7930 单支仍缺 !7947 的标题键、顶栏及转盘配置，不能单独发出。

|项|结论与可复核证据|
|---|---|
|P1 C05/R10/R11/G-16|已修。git diff 3a84b8cf90784ded8786217c269a059fdd3b8fc9..61378cf6c161ac5b6053eb90f420d9373abfd345，ActivityMeta.PayGachaTier.cs:124–176、390–444 主奖和余奖先验，严格传回入库失败，业务拒绝走退款并返回，179–216 后占格计次。StorageMeta.Endow.cs:94,228–231。当前组4的24条均非藏品。普通档位路径不变。此为返回错误路径保证，异常部分入账、退款自身失败无事务证明，需注入失败复验。|
|P2/P3 K05 AO-02/03|已修。ActvOnline:1069 ID106903，MailID 空→101109，Mail__MailTemplate:32 为通用活动奖励补发，ServerMergeShield 空→1。未改原池。|
|P4 K17|已修。原 Text:66743 对应 TXT_ActvOnline_ActvDesc_106903，CSV 逻辑记录65869。AO 和16语去掉限定。|
|回收页 C06|已修。UICardBookRecycleMain.cs:94–97 改 Math.Min(count,3)，不再超量报错。CardMgr.cs:1630 仍读全局6件。230000/1/2 是碧波、紫辉、鎏金宝箱，非圣诞店11090011–13的1114014–16活动包。按本人指定保留前三，不能据此认定与节日货架相同。|
|抢购 K19|已修。10072161/8235 TopResource 9820047→1057，82144 中四档确实发罗盘，8234 未改。|
|开盒 C07/K17|已修。UICardGetReward.cs:149–156,169,197 单卡用 ID、多卡按首卡归册。1081003 读 lc_cardbook_xmas_collection_received 获得藏品。旧主题及解锁标题保持，共16语。|
|附加增量 C06/C07|UIModule.BackKey.cs:87 委派沉浸页，Host.cs:105 请求期拦返回。Pass6.cs:259 标签改剩余百分比，未改奖励阈值。|

**上线条件**　master 的 UIPayGachaRerun 调用传0，旧 Meta 原样发出。新客户端 PayGacha:378–385 传池累计+1，新服务端 Tier:43–47 对0或过期序号返回参数错误并推数据。MessageMgrEx.cs:114–129 统一错误提示。旧 DLC 会话无法在新服务端抽取。本人批准后需先让测试账号更新配套 DLC 并重登，再同步热更、配置，开放前确认无旧会话混入。勿单切服务端。老母包5133与旧 DLC 是两个版本维度。

### 证据边界及合入提醒

队列 acquire 返回 PermissionError 13，未取得主仓写锁，未在主仓更新引用。两次 gitlab_mr.py show 均 Draft，取 GitLab diff_refs、源分支、compare 与文件 API 补齐。主仓本地引用滞后，未把脚本旧终点当实时头。

- !7947 merge-base 61378cf6c161ac5b6053eb90f420d9373abfd345。本地到 67ef9a05cf17c9500940bcdf4d59dc9788686571 的 numstat 两表各1/1。再核 acfc6752、baee4788，按实时 blob 全表 CSV 对基线，AO 两条共四字段，Text 改一增一。目标新增 0e51bcc8、c74af8c1 只动两份 CardBook C#。无同格丢失或同键新增。见[字段台账](实时差异台账.md)。
- !7930 merge-base 15aa421b680882f43efdab2753bddc057e3b75b4。上次头到本地61378cf6六份 C#，GitLab compare 再核两份 UI。git log --oneline 61378cf6..origin/master 按完整路径命中三笔，逐笔 git show。6374ca81752 在 Text 增 SuitGroup 40 两键，b5aae45fdbe 在 Festival.cs:1857 恢复黄钮，04c2f639b0a 在同文件:441 换纪念令与换装图标。均与增量不同位置，合入保留。master=1fb16c09b27bbf28e0d3cf35b242f5d7b924d65a。
- [95796](https://git.tap4fun.com/x3/x3-project/-/pipelines/95796) success，head status 仅 preflight_gate。[95797](https://git.tap4fun.com/x3/x3-project/-/pipelines/95797) 截至回读 running，quick-check running，未见 compat-review。pf-robot 可见两份仅 diff 未报问题，不能证明覆盖新头。独立生效脚本两次 --no-jenkins 均指旧区间，补差分类见 R15。
- 无单独资源 MR。displaykey_gate --pre-build 在本地 !7930 引用 objPath、四文件均 PASS exit 0。registry 在 !7947 引用查两活动图标、背景、两个日历及转盘，均 Display=Path=1、guid/path OK，0/7 未就绪。末两笔无资源差异。T0044 五图 LFS、meta 与概率 prefab 结论沿用。无新增视频或打包标记。
- 报告依据[代码台账](代码台账.md)、[配置数值补审](配置数值补审.md)。30003 按4.99美元×500÷50约49.9钻/枚，2026510 每枚10钻，满购零消费上限114000钻/人，实存100万枚即千万钻。待本人拍板，不阻塞审查。

## 二、未核与台账验收

build_review.py --ao 106903,10072161 --ref origin/fix/C040-T0050-config --out T0061/formal。历史单索引 Jira 拉取于 2026-12-21。

```
范围 2 个活动（ActvType 69,84）
条目 548（机检预填 80）：must-check 169，precheck-list 72，bug-lib 18，gate-config 9，gate-festival 13，bug-index 187
```

[机检](formal/precheck.md) 按本地67ef9a05展开10024组23项。AO-04 旧值按实时覆盖。四片初验164/40/344。复核不通过行，按 git show 67ef9a05 的未变表和 GitLab baee4788 两份实时表以只读内存输入运行 x3_autokey_i18n_audit.py，全库148个缺键候选，本次范围另拆首列核对28键×16语。precheck-list-015、gate-festival-008 补证通过。verify_ledger.py 再验 exit 0。

```
通过 166 / 不通过 38 / 不适用 344
✅ 台账完整
```

38条证据均注明未核，并无38个产品问题。K/N 补审重复项不叠加。复核明细见[片1](formal/ledger_part1.csv)、[片2](formal/ledger_part2.csv)、[片3](formal/ledger_part3.csv)、[片4](formal/ledger_part4.csv)。

- verify 核实单、正式服范围和排期、TC6903 的9999d占位、TC0抢购独立单、同窗投放及重置、镜像与合后导表、R1 和实机日志。无真实窗口不判互斥。
- 另两条代码未核 C03/C08。本人 Unity 验证后再按授权安排 beta 5133 新 DLC 实测。含转盘主补奖、重复旧请求、背包溢出、断线跨轮、回收页三格、单双卡和旧主题、抢购500钻与罗盘、德语、卡包在线同步、返回栈、大富翁弱网跳过和后台释放。
- numeric 补166005当前最高箱价及余币库存，原奖池保留。

## 三、历史单

逐条比对 T0044 [同号提交索引](../T0044/历史单提交索引.csv)，187行编号完全一致，180个不同单号。109个单号（114行）在前次索引未检出同号非合并提交，不能等同于未修。bug_library.py 已列84，转盘仅10/60/509，缺69。原有 C04、C05、R05、R15、K17 和 G-16 覆盖本轮情形，未新增清单。


**交棒复读**　2026-12-22 16:10:23 +08 两 MR head 未变，流水线 95796、95797 均已 success。!7930 最新状态 [('preflight_gate', 'success'), ('mr_atlas_paging_m4', 'success'), ('quick-check', 'success')]。不替代 Unity 验证。
