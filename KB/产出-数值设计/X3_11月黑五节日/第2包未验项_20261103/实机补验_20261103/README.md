# 黑五第2包实机补验：接管入口

目标：将四类静态已过、未看过实机的内容录成连续MP4。**现在仅离线准备，等待leader交接owner；没有运行验收或新录屏。**

## 当前控制边界

共享协调文件：`../海妖拼图_20261030/共享Unity_20261102.json`（实际绝对路径见runtime_plan.json）。本轮只读到owner=01a19b0c；无Bridge/Play/GM/本地服操作、无主仓写入。leader正式交到01a186ac后，先重读owner与现场指纹，再批量取运行状态。不得用历史30978/3080或旧Play字段当当前观察。

使用x3-feature-test、x3_game_rec.py+x3_review_rec.py；一个主题一条连续MP4，左实机右说明，steps与同次服务端日志/到账记录同行。禁止鼠标、键盘、前台、屏幕坐标、桌面录屏；不执行旧录屏配方的unity_focus.ps1。禁止修改任何.unity场景。

## 四主题拆成七条片

|成片|必须可见的过程|真实数据断言|
|---|---|---|
|3767黑天鹅|原生弹窗/关闭找回→三档依次购买→已购/售罄→重登|106111→907→19408/09/10；三档各$49.99限1；皮肤530594、互动1248×1/1245×2、钻/VIP及养成逐项到账；902白名单计500不双计|
|3767秋林宁芙|同上，独立新号或未购号|106112→908→19411/12/13；皮肤5304004、互动1246×1/1247×2；104004显示要求Lv10且106911开始|
|Skin15|装扮获取途径→105609拜访礼包→购买→三件装扮/重登|211173($99.99)→152036/37/38各1；解锁1001015/2001020/3001016。获取图标halloween_icon_7只录不改|
|丰收神殿1025|取得81158→原生解锁→装扮穿戴→主城模型→重登|永久解锁与UsedSkinCfgId；禁止直接写解锁缓存|
|168/173外框HUD|各自主城HUD进入、返回、切页签/选中态|实际活动组、边框与入口图，检查遮挡/留白/旧万圣兜底|
|预购罗盘|真实钥匙活动存在/已关闭状态下预购展示与领取|106911/876；19407钥匙125→31罗盘、19406钥匙60→15；仍有回收1242活动时不替换；不可只改客户端结束flag|
|卡111逐级|L1以后每级真实升级→剧情/私密/动态→返回→重登|增量3/6/12/20/20张，共额外61，起始1+61=62；L2剧情1/L3私密/L4剧情2/L5动态1/L6动态2；不足及满级拒绝|

未满足安全前置的子状态跳过并列具体原因；不为赶成片伪造状态。

## 离线预检结论及证据

目标为已合df11@f771e1a92cd的独立WT，本地全量导表刚通过（上游合入验证目录保留原日志）。[static_audit.json](static_audit.json)按当前版本重核四主题，已去掉旧3733缺配置前提，不复用下午旧结论。

[offline_preflight.json](offline_preflight.json)：

- 相关24处代码均存在；除主GiftMeta.cs现场有独立在途改动外，检查范围的业务源码归一换行后与目标一致。不是在宣称已加载DLL一致。
- memorialCard/furniture/skin/visit协议源与目标一致；gift整份不同（现场多倍券、目标联盟团购扩展），既有BuyGiftReq/Ack和本范围ExtraInfo公共字段相同。**禁止整份覆盖gift.proto或生成协议**。交接后缺所需实际程序集符号就跳过该项，不叠加代码/协议/DLL。
- 卡内容/解锁、预购替换和链式视频所需配置字段在主仓生成类中存在；HeroSkin生成类与目标一致。
- 已核36项主资源文件实际在主仓，LFS按OID比真实SHA、文本按归一换行比，均匹配当前目标；Unity prefab子依赖/实际加载待接管后批量读。
- 卡111八个DK缺主注册，文件本身匹配。只准备本轮可逆注册，不能用旧Play缓存自报通过。
- Skin15图标仍是万圣，保持现状。返场互动1245～1248是UseType0持有门槛物，不执行不存在的“自动使用”；见[interaction_contract.json](interaction_contract.json)。

## 账号与GM步骤（尚未执行）

1. 交接后先核Game/Map/Center、实际登录账号/服/环境、活动IID、已购状态和卡111现有等级。历史3080/30978只是候选，不能假设现场同一号。
2. 礼包若已购或卡已满，使用现役`GMDebug.GMCreateNewAccount`创建专用QA号；不清旧号购买记录或直改卡等级。先快照原登录内存/Prefs，最终恢复原账号选择。QA号ID实际创建后登记，不预造UID。
3. 需要等级时用BasicMeta.SendGmCmd调用`gmaddlevel <到Lv10所需差值>`，再`gmskipallguide`；英雄/家具功能前置缺失时先读原生解锁条件，不能设假flag。
4. 原生玩家GM模板：`Logic.G.Player.GetMeta("basic").SendGmCmd("gmadditem","gmadditem 180111 1",0)`。StorageMeta.GMAddItem第四参数false实际是needOverflow，仍走现役AutoUse逻辑。给卡后核服务端MemorialCard实际L1。
5. 每级分别补卡3/6/12/20/20（GMAddItem180111），再从升级按钮或`MemorialCardMeta.UpgradeMemorialCardLevel(111)`发真请求。发62张一次再直设L6不算本轮验收。L1时可先尝试缺卡升级检查拒绝。
6. 主城皮肤走`gmadditem 81158 1`→AutoUse，原生装扮选择或`SkinMeta.ReqUseSkin(1025)`；核服务端永久解锁、usedSkin及重登。
7. 若缺本地活动实例，先Print/枚举，才调用现役`gmaddserveractivitybycfgid <AO> 120`。只在当前本地服造测试活动，不走iGame；记下本轮新建IID。已存在实例不删不重建。Type63不走直接`GMTriggerChainPack907`，该GM要求MainBtn=true，而907/908为空。
8. 购买走页面UIBtnPurchase/原生委托，对应最终`GiftMeta.ReqBuyGift(activityIID,new BuyGiftExtraInfo{subChainPackID=PackID},callback)`；Editor调试购买标明不是真平台扣款。每单从服端日志与背包/皮肤/互动持有/902任务做前后差。
9. 预购D3/D14受原生链起点和前档条件控制；优先可控本地活动时间/实例方式。若必须不可逆推全局时钟且无法安全还原，本轮跳过该子状态并报告，不伪造结束flag。

## 叠加与还原

完整候选清单见[runtime_plan.json](runtime_plan.json)。当前没有实际叠加：备份/恢复清单为空，不能称“已还原”。

- 候选仅本范围配置行/Reward组、必要cn键与卡111八个DK；先对照现场schema/生效行，没差异则不写。
- 禁止整份覆盖组合ProtoGen、MD5、Display/Path；每次按现有现场为底合并本范围增量，备份原字节/存在性/SHA。代码、协议、DLL、场景一律不在清单内。
- 每片录制使用全新原始帧目录，start前查剩余空间；finally stop并核回调null。D盘当次5.41GiB、E盘0.09GiB，仅D盘记录，预计总原帧预算3GiB，每片开始至少保留2GiB；不足则停录报告，不自行删旧稿。
- 录后按变更逆序恢复原字节/原不存在状态，验证逐SHA及status集合；只清本轮新测试实例，账号测试改动明确列出。不得为还原写.unity文件。

## 当前记录与下一步

[gui-evidence.json](gui-evidence.json)已建七个view，runtime仍空，inspection待共享环境交接后真实导出；不填虚拟节点/截图或假pass。

下一步：leader交owner→运行版本/账号/媒体批量预检→缺代码项跳过回报→按七片顺序录真实流程→自看片/全片解码/到账对账→逐字节还原→交回leader。当前不能报录屏或实机通过。
