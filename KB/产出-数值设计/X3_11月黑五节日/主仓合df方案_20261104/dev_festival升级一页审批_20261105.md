# 共享主仓升级至dev_festival：一页审批（未执行）

调度续接：11:03派单恢复本环境方案单，所有df11合并/MR工作继续停止。12:17只读复核T仍04cd27a、H仍ef3、1318条、index未变、driver非空、D余31.04GiB，详见environment_resume_dispatch_1103.json；本次只更新方案及回报，未执行升级。

**11:28备份口径更新**：按leader新指令，仅备在途文件＋patch和必要Git状态，不再要求整仓/Library原像。12:22已完成只读准备备份：1318文件636.07MiB、tracked.patch75.70MiB，含index/状态及SHA清单总计748.61MiB；D尚余30.31GiB，**本备份容量门禁已通过**。未执行任何主仓升级；旧53.12GiB门槛作废，不再作为本单阻断。

**请leader审批的结果**：共享主仓及Center65/Game3080/Map3080运行最新dev_festival的3735专属界面和自由切档，同时保全全部在途；失败恢复本次冻结的ef3＋1318原字节。最新派单明确退役df11环境，本版覆盖此前df11直升方案，!5101不操作。当前只读复核，未登记占用、未stash/merge/导表主仓、未连接Unity、未起停服。

**固定候选及现场（12:07～12:08）**：T=`04cd27a91f51eea1945d42d0c3f6aa374e110f2d`，来自远端`dev_festival`。df11源S=`f32baeb0b1d5461a36b515cbfd4b76796fe02d2d`已是T祖先，`T..S`全部提交数=0、非merge列表=[]；!4997 befae561945、!5084 ae67b836e7e、!5099 f32baeb均为T祖先。因此派单中的9条待带入已被并行整合吸收，**第1步无需再建空合集MR**，不是另行重合或cherry-pick。证据`dev_festival_retarget_live_20261105.json`及`dev_festival_retarget_sourcecheck_20261105.json`，T的proto/msgid实际已有自由切档Req/Ack。执行获批后重拉并固定T，tip改变先重做演练/证据再应用。H=`ef3fedabe6ca7e258ecf5afd08da5bc69e8e7304`，原分支不切，12:02只读1318条且index不变；tsv3way非空：`python gdconfig/scripts/tsv_merge_pro.py %O %A %B %A %P`。最新目标H→T的.unity增量为0；正式冻结仍须独占重测。

## 1．保全与执行门禁

leader批准后、首次连接或主仓写入前，重读归属JSON，登记`current_owner=01a1a18e`并追加history，确认全部共享写入者停用；只走bridge，不控桌面、不另开Unity。已按“够的话照做”在主仓外创建`D:\X3MainInflightBackup_01a1a18e_20261105_1221\`：files/存1318个在途文件，manifest.json逐项size/SHA256/原状态；tracked.patch为HEAD到工作区的tracked二进制完整patch；1035个untracked由独立原像保护，不能宣称patch覆盖它们。git-state/保留index本体、porcelain原始NUL、ls-files-stage、HEAD/ORIG_HEAD。本次无.unity在途，不复制场景。备份前/复制中/最后逐文件SHA、两次patch SHA、HEAD/branch/status/index均一致。

这是**已验证的准备备份，不是独占冻结**；获批、拿到独占后，对全部文件/status/index再验，不同即建新备份，绝不覆盖旧像或恢复后来新改动。运行偏好/MVID/进程命令与cwd届时经bridge补存小型JSON，未保存编辑由owner先处理。clean tracked文件依靠本地H/Git及LFS对象恢复，事前验证必要对象齐全并保护H、禁止GC；不另拷Library、全部bin或ignored。由此不再承诺这些生成输出“逐字节/MVID还原”，回退须从恢复的H＋W重生成/重编，旧源码能完整重建是执行前置；若无法重建，列具体缺失对象/必要补备量交leader，不擅自扩成整仓备份。H→T有.unity增量仍停报，业务不改场景。

容量证据见inflight_measure_dispatch_1128.json及inflight_backup_receipt_1128.json：实测784973886字节（含manifest），D余30.31GiB。备份脚本保留8GiB操作余量，未来生成/编译前继续按实际预计增量做容量门禁；现在不需要换盘或清理。四张在途表ActvGiftCoupon/ActvSlotMachine/DailyTask/Reward正式输入仍未齐：先找功能WT、!4876及既有生成链，缺源交owner补证，禁止猜值或导表覆盖在途字段。

## 2．真三方与五文件裁决

先在隔离目录演练H＋完整W＋T：H→T是真双父三方merge；W按H/W/结果逐成员复施，禁止批量选边、整格覆盖或cherry-pick TSV。TSV确认属性实际调用driver；白名单逐成员并集，Reward完整组，Text逐key×语言；L1双向丢行/L2值级/L3串列/L4撞号及原1318与H历史差分逐项去向，未知丢失为0。演练、备份与回退测试全过后，显式stash-u固定对象/保护引用（不pop/drop），原分支`git merge --no-ff --no-commit <固定T>`，审计后产本地merge M、不推主线；按journal复施必要W，不整份stash apply。正式源和全部在途融合后的候选才是最终导表/编译对象。

|文件（client/Assets/下）|处理|
|---|---|
|TFWConfig/Protobuf/gift.proto|逐message/字段三方：保留W的多倍券Prepare/Cancel、BuyGiftCouponExtraInfo和couponExtraInfo=15；带入T的GetTierPricePreferenceReq/Ack，核对应依赖和字段号，不覆盖整个文件。|
|TFWConfig/Protobuf/msgid.def|按编号及名称双向唯一并集；保留多倍券5条，同时含2550220130 Req、2549928125 Ack。任一同号异义/同名异号停报。|
|Scripts/CSSharedHotfix/Common/Protos/gift.cs **及** Scripts/Protos/gift.cs|均为双方改过的生成物；不手拼注册/序列化，从统一proto/msgid用正式生成器重生两份及全部服务端消费方，双向检查字段、消息、注册无损。|
|Scripts/CSSharedHotfix/Game/Gift/GiftUtils.cs|逐方法/partial三方融合，多倍券与目标切档/礼包逻辑调用闭包共存；复查重复成员、局部变量和赋值分支，不用空实现糊编译。|
|Scripts/CSShared/Game/Const/GiftConst.cs|逐常量/枚举成员按H/W/T保留双方新增；同数值不同含义或同名不同语义交owner，不整文件取一侧。|

**本目标已有两处同号异义，按派单门禁停报，不能直接升级**：activity.proto的W `fishingGameData=78` 对T `kvkSupplyData=78`（T的fishing=80）；ConstCfg.proto的W `CitySkinShieldList=796` 对T `VisitExploreFirstGiftNum=796`（T的屏蔽表=805）。新目标词法门禁`dev_festival_protocol_preflight_20261105.json`为passed=false、1个activity78冲突、22继承warning，未做staged验证；该工具只扫描TFWConfig/Protobuf，范围外的ConstCfg796另由sourcecheck逐行证明，不混称机器报了两处。旧df11词法0冲突结果不适用本T。程序须裁决旧网络/持久化兼容、唯一正式字段号及迁移，slotMachineData=81和全部在途语义不得丢；ConstCfg按同名正式源键融合后统一重生，不拷旧schema回盖新字段。未明确前不应用；正式源补齐、最终overlay门禁、生成和双端编译须再过。

## 3．验证、交付与回退

最终M＋全部W官方ExportTable exit0；从本次真实导表输出给client、Game、Map、Center四个ProtoGen消费点全量喂表，解析junction/实际cwd去重，逐bytes（含16语）及AllTableDataMd5对账。正式生成统一协议、服务端/客户端离线编译0错后再应用；安全退出Play，按实际参数优雅停本组三服，不全局杀进程/清etcd。Center就绪→Game→Map，新时刻Success日志、同MessageVersion/MD5；唯一共享Unity经bridge重编0错、实际登录30978/3080。新HEAD/status/SHA基线、日志/协议MVID及原在途去向交leader，owner/history交回；成功后不恢复旧ef3，linkang-eb按新基线录屏。

**一键回退拟定入口（尚未实现/演练，当前不可执行）**：
```powershell
pwsh -File C:\ADHD_agent\KB\方法论\tools\Restore-MainSnapshot.ps1 -Snapshot D:\X3MainInflightBackup_01a1a18e_20261105_1221\manifest.json -RunId <获批本轮runId>
```
首次写主仓前必须实现并在隔离样本通过“merge未提交/已提交、生成编译中断、起服失败、恢复自身中断续跑”五故障测试。事务校验owner/根/备份SHA和expected-old→停本轮进程→封存失败现场→按journal将本轮新增文件移入隔离保留区、未知SHA拒覆→只恢复本local ref到H、本工作树index/事务元数据及1318原像；本次改过且原先clean的tracked路径从H及已核LFS对象逐项恢复，不扫回其它文件，不覆盖其它WT公共引用。HEAD、index、status NUL及全部在途SHA须精确一致；ignored/Library/三服生成输出按记录的写入范围从H＋W正式重生/重编，恢复偏好，再验旧协议与30978/3080登录，不承诺旧DLL的物理MVID不变。该重建链必须在升级前演练通过，不能拿源码恢复替代运行回退。禁clean/reset盲覆；数据库写入兼容及本sid必要数据保护须先确认，文件恢复不冒充Mongo/etcd回滚。**方案批准、正式源/字段裁决、回退演练与独占条件齐全且当次生成空间够后才执行**。
