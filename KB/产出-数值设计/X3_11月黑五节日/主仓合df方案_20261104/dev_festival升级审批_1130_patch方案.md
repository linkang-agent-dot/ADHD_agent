# dev_festival主仓升级：11:30 patch口径审批版（未执行升级）

审批目标：共享Unity及Center65/Game3080/Map3080运行最新dev_festival，全部在途意图保留；失败能恢复原H＋1318项。用户最新明确“不做整仓备份”，本版覆盖此前全工作区/Library备份及容量门槛。所有df11合并/MR工作停止，!5128交力总，不再跟进。

## 1．目标与本地保护数据

执行目标为获批时固定的`origin/dev_festival`最新T；最后观测候选`04cd27a91f51eea1945d42d0c3f6aa374e110f2d`，不是dev/df11。获批后若tip变化先更新离线演练及审计，再应用。原H=`ef3fedabe6ca7e258ecf5afd08da5bc69e8e7304`，分支`local/bf-df11-merge-20261027`，1318条（283 tracked修改＋1035 untracked），原index SHA=`9ef430ceb07c9f3d518e892caa7072dc15873531e7aad0d417ce92e0970ca2f7`。

**新保护包已生成**：`D:\X3MainInflightPatch_01a1a18e_20261105_1231\`，只含完整`all-inflight.patch`、`files-sha256.json`（1318路径/原状态/size/SHA256/模式/原H）、必要Git状态及验证日志，不拷整仓/Library/bin。patch **455.41MiB**，SHA256=`355edb71ba0192023040feaa0e1aaa377200eb1697fde1204fd56f5e53bb5237`，包含全部1035 untracked的实际二进制内容，不是只给文件名或LFS指针。

在独立Git对象目录与临时index从H真实应用该patch后，生成树`b661d570c9c58a5e5c860d4312af66acd4e35d21`与预期完全相同，逐个解码1318个恢复blob核size/SHA256全过。patch实际1306条路径差异；余12条虽在porcelain中为M，但物理内容本来就与H相同，已逐项从H核SHA，并未漏保。实际1318清单不减少。主仓HEAD、branch、index、status前后未变。收据`inflight_patch_receipt_1130.json`。

**取消本单D盘备份容量门禁，不再以53GiB、8GiB余量或换盘/清理为前置。** 旧636MiB在途文件原像系11:28已获授权准备，现保留不删除、不扩成整仓；临时对象/索引仅用于patch验证，位于`D:\X3InflightPatchScratch_01a1a18e_20261105_1231\`，不写主仓对象库。当前是准备包，非独占冻结；正式写入前复核全部源SHA、index/status/H，漂移则重做patch包，不能用旧包覆盖后来编辑。

## 2．三方整合及五文件

获批且共享写入者全部停用后，先重读归属JSON，登记`current_owner=01a1a18e`并写history；此后才连接唯一Unity bridge，保存实际Play/编译、偏好、MVID、进程参数/cwd的小型状态JSON。只走bridge、不控电脑、不另开Editor，不业务修改或复制.unity。最后候选H→T场景差异为0，执行时重查，有增量停报。

先在隔离目录演练真实三方H/W/T，保留原H本地历史及全部W意图；主仓不切分支、不批量提交在途。merge前检查`git config --get merge.tsv3way.driver`非空（最后实读`python gdconfig/scripts/tsv_merge_pro.py %O %A %B %A %P`），查属性和真实driver日志；TSV按英文字段/业务键，白名单逐成员并集，Reward完整组、Text逐key×语言。禁止批量ours/theirs、整格选边、cherry-pick TSV。L1双向/L2值级/L3串列/L4撞号和1318逐项去向全部有证据，未知丢失为0。

|client/Assets/内文件|具体处理|
|---|---|
|TFWConfig/Protobuf/gift.proto|保留W多倍券Prepare/Cancel、BuyGiftCouponExtraInfo/couponExtraInfo=15，融合T的GetTierPricePreferenceReq/Ack；逐字段核号及调用闭包。|
|TFWConfig/Protobuf/msgid.def|按编号与名称双向唯一并集；保留多倍券5条及切档Req2550220130/Ack2549928125，同号异义或同名异号停报。|
|Scripts/CSSharedHotfix/Common/Protos/gift.cs及Scripts/Protos/gift.cs|两份都是生成物，从融合后的正式proto/msgid统一重生全部消费方，不手拼注册/序列化。|
|Scripts/CSSharedHotfix/Game/Gift/GiftUtils.cs|逐方法/partial融合，核多倍券及切档依赖闭包、重复成员/局部变量/赋值路径。|
|Scripts/CSShared/Game/Const/GiftConst.cs|逐常量/枚举融合，同数值不同义交owner，不整文件取一侧。|

演练通过后才在原分支显式stash-u并保护对象，不pop/drop；`git merge --no-ff --no-commit <固定T>`生成真实双父本地merge，按审定journal复施W，不整份stash apply，不推该本地分支。

## 3．尚需裁决的真实内容门禁

activity.proto：W fishingGameData=78，对T kvkSupplyData=78（T fishing=80）；ConstCfg.proto：W CitySkinShieldList=796，对T VisitExploreFirstGiftNum=796（T屏蔽表=805）。同号异义不得自行定，须程序明确网络/持久化兼容和正式编号/迁移，保留slot81及全部在途语义。机器词法门禁已报activity78冲突，ConstCfg为扫描范围外的定向证据；不是新目标协议已安全。

四张在途表ActvGiftCoupon、ActvSlotMachine、ActvSlotMachineDailyTask、ActvSlotMachineReward正式输入仍未齐，先查现有功能WT/既有生成链，缺源交owner补证，不猜数值、不让全量导表覆盖已有在途字段。上述两类内容未解不应用。

## 4．导表、四份配置与运行

最终M＋全部W的真实源上官方ExportTable exit0，正式协议统一生成、客户端及服务端离线编译0错后应用。以本次导表实际输出喂client、Game、Map、Center四份ProtoGen，解析链接/真实cwd，逐bytes（含16语）及AllTableDataMd5对账。

按现场参数优雅维护本组三服，不按同名批量杀进程、不清共享etcd；Center就绪→Game→Map，新时刻Success日志、双端实际MessageVersion/MD5一致。唯一Unity经bridge重编0错，实际登录uid30978/server3080。交新HEAD/父T、status/内容SHA新基线、1318去向、四份对账及编译/登录日志，owner/history交回leader。后续录屏用新基线，不再恢复旧ef3。

## 5．一键回退规格与边界

保护patch的**数据恢复**已在临时index实测；完整现场自动回退脚本尚未实现/演练，不能将下列拟定入口称为可运行命令：
```powershell
pwsh -File C:\ADHD_agent\KB\方法论\tools\Restore-MainSnapshot.ps1 -PatchBundle D:\X3MainInflightPatch_01a1a18e_20261105_1231 -Journal <获批本轮journal.json> -RunId <runId>
```
首次主仓写入前实现并通过merge未提交/已提交、生成编译中断、起服失败、恢复中断续跑五故障测试。执行时校owner/HEAD链/包SHA→经bridge退出运行、停本组三服→检查每个journal路径仅为本轮after-SHA或原SHA，未知编辑拒覆→失败现场/本轮新增路径隔离保留→恢复本local ref H及本index/事务元数据→从H和patch临时构造恢复树，按journal逐路径恢复clean文件、1318原字节和原存在状态。保留必要H/Git/LFS对象并先验可读，禁GC、clean/reset盲覆，禁覆盖其它WT公共引用。

由于未备Library/bin/ignored，必须先证明H＋W可正式重生成/重编，再恢复偏好、协议并登录验证；不能承诺旧DLL/MVID物理字节原样，也不能把源码恢复当运行恢复。数据库兼容和本sid必要数据保护须程序确认，不擅自清库或回滚共享数据。**本方案待leader批准；源/编号、回退演练和独占条件齐全后才执行升级**。当前主仓、Unity、三服均未升级，GUI/录屏保持未验。
