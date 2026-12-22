---
name: project-x3-festival-h5-fallback
description: "X3 11月节日「没拉到DLC→网页版活动,拉到→原生」H5兜底案;入口、已核事实、推荐路线、待拍板"
metadata:
  node_type: memory
  type: project
  originSessionId: af58d7dc-7474-48e5-a6f2-e96a6fa10df0
  modified: 2026-11-10T09:57:31.340Z
---

入口=`C:\ADHD_agent\KB\产出-交互原型\X3_节日活动H5兜底_20261026\方案_v0.1.md`(+同名html)。10-26 起，v0.1 只有摸底和选路线，没写代码。

已核事实(换人接手不用重查):
- demo `demo.tap4fun.com/x3-halloween-h5_80b84023/` 只有发布产物(34MB activity.js,配置+图全内嵌),**源码作者/位置未知**;协议=snapshot/action/selectActivity/navigation/close,通道预留 iOS `X3ActivityNative`/安卓 `X3ActivityAndroid`/父页 postMessage/本机HTTP桥。
- x3-project 各分支**无**对应C#桥。
- 老包唯一WebView=TGS礼包商城 `SDKGiftWebView`(07-15进master),只回opened/loaded/closed/error,**不能往网页发消息**⇒老包做不了客户端转发。UniWebView只在`origin/dev_webview`且走Packages=必须整包。
- 游戏服登录不上报DLC号(只TGS有);DLC里含线上配置⇒没拉到DLC=新活动配置行都没有。

- H5**打包时**把真实配置表(ActvOnline/ActvLogin/ActvCraftingReward/ActvVoyageOtherReward…,字段=tsv表头)以JSON快照内嵌,运行时不读游戏;进度部分是浏览器假数据。⇒测万圣不需要源码(注入X3ActivityNative垫片即可);换节日需源码(打包脚本)重打,并做配置版本比对。
- 服务端现成外部入口=**door**(Go独立仓,无权限)→GameServer `[MsgHandler](AsyncResponse,cspb.XxxReq)`,样板`DeliveryModule.OnOapTokenOrderReq`;对接人疑似liuweiwei(OAP代币/累充作者)。

10-26 第一版本地跑通(签到+金砖买福箱链礼包+重启进度保持),代码 worktree `C:\x3p-wt-webactv` 分支 feature/web-activity-h5-20261026 三个本地提交未推(含许愿池单档保底重复领修复f5e9091f200,用户说修但不推)。本地跑法/决策记录见 KB `_目录说明.md`。
☠坑:①离线临时加载的玩家改完不 SaveEntityAsync(AT_LEAST_ONCE) 停服即回滚 ②PayData.availableStores 不存盘只登录时算,离线为空→金砖店误判关闭 ③worktree 起服 -WorkingDirectory 必须 server\Resource(Hotfix dll 按 cwd 找) ④H5 进面板自动发 craftRecords 等只读动作,回失败=整页 bootstrap failed。
10-26 网页实点通过(签到补签/福箱免费档/扭蛋券1999金砖档);H5前端两BUG待源码:签到底部「立即完成」价写死模板350(实扣按配置)、福箱链礼包窗 slice(0,3) 只显前3档。浏览器插件没连时用 playwright+本机 chrome 无头点(脚本思路:等 #app data-native-bootstrap=ready 再按坐标点)。
10-26 金砖闭环:☠可靠消息(网页买金砖/IAP发货)只在登录或实体在内存时拉,网页离线玩家要 WebActivityService 补拉 MessageMeta.NotifyReliableMessageHint(5s限频);金砖不足回 WEB_NEED_GOLD_BRICK{balance,cost,url},宿主外壳 x3_webactv_host.js 弹窗(H5 fetch 传的是 URL 对象,判 /rpc 要取 .href);GM 加减金砖 GMAdd/RemoveInnerCurrency 参数单位=美元(×100);标题缺 title 字段会显示面板默认字「万圣狂欢」。🔴H5 内嵌文案只有中文。
10-26 全活动逐个对比(工具 KB/方法论/tools/x3_webactv_audit_shots.py,demo vs 真数据,判读:demo也错=前端,只真数据错=快照):☠绑定子活动(庆功宴)配置GroupId=0,网页会把全部无分组常驻活动当同组页签→读不到图标整页崩;☠服务器新开活动只同步在线玩家,网页离线玩家要补建;☠任务文案客户端独有(UIHelper.GetTaskDesc),服务端照搬默认分支+901价格档;本地开跨服活动要 --csid GMAddCrossServerActivityByCfgId。结论表在 KB 入口文档。
10-26 用户问「能不能自己做不要网页作者」→ 改走自己给 H5 压缩包打补丁:KB/方法论/tools/x3_webactv_patch.py(精确替换,每条须命中恰1次),网关自动套;已修 P1~P5(签到价/万圣之约价/阶梯礼包3档/福箱列表滚动/FullBg背景)。☠H5 前端 BUG 共性=写死的节点路径和真实 prefab 对不上,先去 ee.panels 查路径;☠网关改补丁表后要 importlib.reload(已做)。未做:DK_Video 入场视频。☠P6:Unity 导入被 maxSize 等比缩小的图(sprite rect=缩后像素,导出的是原图),H5 当图集子块放大裁→扭蛋机机身放大10%按钮座错位;核 UI 偏移用 Unity NewPreviewScene 渲 prefab 当基准+同路径节点矩形逐个比(工具 x3_webactv_unity_diff.py;☠同名兄弟节点按路径配对会误报)。☠H5 导出丢了自定义组件 RectTransformScaler(背景铺满)→P7 补;☠H5 的 _a 复制行只追加不删→列表越刷越长+阴影叠成黑线→P8;用户要求网页按手机比例不拉伸→网关首页套 9:19.5 iframe 外框(?raw=1 给工具)。
10-26用户拍板:付费第一版=金砖直扣不走平台(临时切金砖模式派发 BuyGiftReq 再换回);路线B认可;万圣当测试模板先做;**礼包要卖**;TGS入口/支付先试;源码问不到也不阻塞。
10-26晚无DLC网页购买实测(30978,8笔$285.92)全到账,报告=KB入口目录`实测_无DLC网页购买到账_20261026.html`,工具`x3_webactv_buytest.py`;10-27改判:每日礼包可重复买=本地GM直开(非ark)才有的测试假象,线上iGame部署不受影响(ark复测再买被拒1010005)。
10-27:分服开放=ConstCfg.WebActivityServerList(服号int[],不在列表回WEB_SERVER_CLOSED,热更生效),本地4项实测过;付费录屏webactv_pay_20261027;WebActivityService须实现IPreReloadEvent/IReloadEvent否则ReloadGameServer后调试口空引用+钉旧程序集;⏳缺11月6个服号/door路由/beta多服实测。
10-27:多语言=游戏i18n表换H5内嵌中文(x3_webactv_lang.py+P0)+服务端按lang,4语×50页残留中文0;☠弹珠H5物理≠原生(每颗85~89 vs 75.8)→网页一律走OpenMarbleGameReq按标定结算(76.6);大富翁服务端随机,1000次一致。
10-27入口:老包现成可跳网页的三条(都不用新DLC):①邮件正文<a href>(RichTextHrefHandler,2024-11起;服务端逐人发可带登录凭证,待实测邮件正文是否原样渲染)②TGS公告带link按钮(UIBulletinBoardPop,2025-08起;全服统一URL,网页要自己登录)③TGS礼包商城入口(显隐/图标后台控,URL固定商城站,标题固定Text_RecommendGift_EntranceTitle,要TGS站内挂跳转)。28号DLC里仍应加「认不得就开网页」逻辑,管以后的DLC断档。
10-27用户定方向:通用节日HUD=旧客户端(服务端开着的网页可玩活动本地无配置,UIMainLeftPart里GetActivityCfg==null那支)就显示→点开要一次性链接进网页;服务端没开网页就不显示。☠只覆盖拿到该DLC的人,11月仍靠邮件/公告。
10-27 14:26 网页活动服务端已合 dev_festival(!4439,merge 3b7d71c9f54;11提交,不含许愿池修复f5e9091f200;用户明确不进黑五分支dev_festival_11)。含主程序文件(PlayerMetaBase/ServerPlayer/ServerConst)⇒需部署重启;ConstCfg.WebActivityServerList线上默认只有3080。机审修复!4443已合(AsyncLocal绑定截获+存盘失败回错);导表#1234 SUCCESS。
推荐路线B=H5带角色JWT直连服务端HTTP网关,进度天然一致(服务端唯一真源);判"没拉到"用"本地有无该活动配置行+界面",不比DLC号。
**Why:** 需要兜底的恰恰是没拉到新DLC的人,任何需要新客户端代码的方案对他们都无效。
**How to apply:** 继续本案先看方案§七待拍板(路线/网页是否卖礼包/TGS入口能否挂外链+支付/11月活动清单/demo源码)。

- 10-27 超哥 !4459=H5源码进dev(游戏内WebView版)；对照页`KB\产出-交互原型\X3_节日活动H5兜底_20261026\H5双方案对照_问题与结论_20261027.html`。定:内容放CDN/物理放客户端/分服灰度要做(认服务端WebActivityServerList)。☠TGS SDKGiftWebView无网页↔游戏消息通道,新原生窗口=整包；他客户端Host/State未入库
- 10-27 用户定：H5 代码以 dev 为准；我们 df 的服务端(!4439/!4443)确认后和超哥的一起提 dev。"老包"=功能老包(无网页外壳)，节日内容走CDN无资源老包
- 10-27 用户定：功能老包(无网页外壳)不显示网页入口，取消浏览器兜底(浏览器通道/door凭据/金砖直扣/邮件公告链接都不再需要;df已合代码先留)。HUD显示=没拉节日DLC+有外壳+本服在WebActivityServerList
- 10-27 用户：网页订单仍要区分(后期做数据)；游戏内支付时外壳带"网页来源"、服务端写订单/BI，字段待看WebActivityHost再定
- 10-27 用户定：快照走做法B=服务端出，客户端只转发+支付+跳转；我们加客户端转发网页请求的协议(复用HandleWebRequestAsync)。对照页已重排为「超哥确认C1~C5/我们要改7条」置顶给超哥过
- 10-27 服务端提 dev：!4479（abcda26f2db），等合；worktree C:p-wt-webactv-dev（含 temp_dev 427M）
- 10-27 晚 !4479 机审三条已修（eebf3f8a1ef 推同分支）：买礼包限本活动(IsWebActivityGift)/锁等待15s回WEB_BUSY/锁计数归零删+限频表10分钟过期；df 同份 !4482（698a3505b46）。☠热更模块字段不能用Hotfix内定义的类型(RA1007)。运行时未测：3080 当前跑主仓 local/bf-df11-merge 代码，不含网页活动
- 10-27 21:39 机审第四条(限频表并发)已修：lock(mThrottleLock) 包读写+清理，游戏逻辑调用放锁外；dev da71d87b47a(!4479) / df 5e17f83ae96(!4482)。注：实际请求走 AsyncJobModule 主线程调度器，现状不会并发
- 10-27 21:5x 机审第五条：mPlayerLocks 改回 ConcurrentDictionary（热更按字段名+类型迁移状态，类型变了旧锁丢）+删锁前判 CurrentCount==1；dev bcacf6a1ea7 / df 697fbc0c847。☠热更模块已有字段别改类型
- 10-27 22:0x 机审热更挂账两条已修：OnPreReload 摘 ServerPlayer.WebMsgCapture(静态集合登记)+取消调试口在途请求(CTS)；dev a7911d9e5ed / df 116cffefbda；已重触发审查
- 10-27 22:2x 机审第三轮：回调挂载+登记同锁；调试口排队中热更回 WEB_RELOADING；「不能纯热更」=发布方式已写；dev 6a6497c52e4 / df b263007b57e，再次触发审查
- 10-27 22:01 !4482 机审过(✅无问题)已合 df：merge d18ab9b7ff8；!4479 仅剩「不能纯热更」=发布方式已说明，待 Maintainer 合 dev
- 11-10 用户令「单独落地网页版灰度:第一周内容抽几服,DLC拉不到→点进网页参加,超哥master都做完了」。实查origin/master(11-10 fetch):✅只有`web-activities-h5/`(万圣H5页面+CDN发布脚本,发到WebGL站`/activities/halloween/<ver>/`,最后改10-28)；❌README说的客户端入口+桥`client/Assets/Scripts/WebActivity/`和`StreamingAssets/X3WebActivities/`在master/dev/df/df11/全部webgl分支都不存在；❌服务端无网页网关、`WebActivityServerList`只剩占位键无代码读(df 10-28已revert,dev !4479已关)。⇒「master有」与实查不符,已向用户确认前提。上周讨论在Claude/Codex会话记录里都搜不到(线下)
- 11-10 用户定走路线A(超哥游戏内WebView方案),不做浏览器/邮件兜底;☠uniwebview只在dev_webview⇒必须跟整包;卡超哥(整包时间+两C#文件)
- 10-27 22:1x 清理(用户确认)：删 worktree C:p-wt-webactv-dev / -df11（先 rmdir 18 个 junction 再 remove）+ 本地分支 webactv-dev/df11/df/review-df；保留 C:p-wt-webactv（本地服源）；远端 !4479 分支保留待合；C 盘 2.5G→4.3G
