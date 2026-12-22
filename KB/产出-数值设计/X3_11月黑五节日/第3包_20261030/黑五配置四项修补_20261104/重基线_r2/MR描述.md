> **按用户20:40指令去掉WIP，提交leader linkang-c3验收；尚未合并。** 四项配置处理与验证见下文。完整购买路径复查另确认两处客户端兼容问题仍在：UICombinationPack未读Chain920平行声明，第二/三档被锁；持权益120时显示2081004/$4.99，实际下单按GiftMeta解析2081005/$2.99。最新目标e4280db426c9的该页面仍未修改。去掉WIP不表示这两处问题已修复；必要客户端补丁仅在KB准备，未应用/编译/实机，由leader决定后续处理。

## 问题与结果
黑五珍宝集市仍按每勋章3钻回收，星璃英雄基准互动行缺二/三层解锁道具，卡册每日组合礼包没有商城页签。本单只修这三处；星璃私密皮104405创建时明确有意隐藏，按用户“有意则不改”保留IsHide=1。

## 配置改动
- ActvOnline 101357.ItemRecycle：1243,2102 → 1243,2100，复用现役Reward2100=1002×1，不修改共享Reward。完整同表扫描未发现其它2102回收记录。
- HeroClubInteract 44（Hero1044、Dress0）：WhisperUnlockItem、IntimateUnlockItem各0→1230，现存万能互动信物。二层1个/三层2个消费不动，皮肤行不动。
- PackTypeInfo新增2081001：IsOn1、MallType9、Content2081001，按19374/19377/211145首档商城行的骨架，取AO106113本期图标，Sort9999。GiftNavigator.TryBuildChainRoute要求ID=Chain920.PackList[0]；UIRecharge.ShowSubShop识别mode5后走现有UICombinationPack。只需首档一行，不给各档重复建页签，不改Shop兑换货架。
- Text新增别名TXT_PackTypeInfo_Name_2081001，复用TXT_Pack_Name_2081001现有16语，原key及译文不改。

## 隐藏意图
8ab8bd71020b正文明确“HeroSkin ... 星璃104403/104404/104405（私密=界面不展示）”。万圣同类后来曾明确开放，但没有查到星璃同样的决定；本单不把它定性为漏改，不改HeroSkin。

## 验证
- 自有稀疏WT C:/x3p-wt-bf-four-items-20261104，基线2efc0c74e5e7；提交c41ab5068515，4表净4增3删。本人源分支已推送，PostToolUse PUSH-VERIFY与远端SHA一致，未合入目标。
- cwd=该WT/gdconfig/Tools/table_exporter，python -X utf8 ExportTable.py exit0、0错误、348警告行（未用proto import及会所101705/103603素材提示）。最终日志/导表回执在KB任务目录/重基线_r2；首轮因稀疏缺DK目录失败的日志保留，最终校验使用本人WT正确DisplayKey注册表。
- bytes反查：AO101357.ItemRecycle=[1243,2100]、HCI44两道具1230、Item1230存在、PackTypeInfo2081001/MallType9/Content首档；16语bytes新key与原key逐字一致。既有非目标行/字段保真，新增商城ID在dev/df/df11/qa已查无撞。
- 回收现算：已估值货架比值5~25钻/勋章；补偿1钻符合用户上限。TRINO_HF最新2026-11-04活跃余额快照Item_1243记录/持有人/余额均0，本快照补偿敞口0钻；不代表非活跃玩家或活动结束余额。期末N枚新补偿N钻、旧3N钻，减少2N；期末仍须重新核余额，$1万警戒线按500钻/USD为500万枚。
- x3-config-review：最终c41的2AO/432条台账已verify exit0、完整；131通过/50不通过/251不适用。50行去重含2项已确认商城业务阻断、既有最贵货架排第三/顶部钥匙展示意图及43条未核（含13条历史单复验证据缺口），不是50个BUG。独立配置字段/bytes8/8成立，但补充独审确认2项购买路径block，当前不可合；最终阻断报告优先。

## 交付边界
只有配置源表，无C#/协议/资源变动，不需要C#编译；未改Unity/主仓工作区、未访问iGame、未热更或触发Jenkins。商城展示、女仆解锁实际扣减、活动回收均未实机验证。本MR按最新用户指令去掉WIP，交leader验收决定；本窗口不合并。

本MR替代冲突的初版!5068；在最新目标重落业务字段，保留目标新白名单与译文，不cherry-pick、不合目标分支、不强推。

KB入口：产出-数值设计/X3_11月黑五节日/第3包_20261030/黑五配置四项修补_20261104/README.md
