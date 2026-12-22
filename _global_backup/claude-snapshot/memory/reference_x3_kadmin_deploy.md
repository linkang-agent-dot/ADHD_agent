---
name: reference_x3_kadmin_deploy
description: X3 测试环境部署/GM/构建/数据查询权威 skill=test-env-prepare-x3(QA官方)；含kadmin双key+部署铁律+拓扑
metadata:
  node_type: memory
  type: reference
  originSessionId: 017c4e8e-3703-4ff7-860a-ac0f2c07151e
  modified: 2026-09-15T03:23:30.301Z
---

# X3 测试环境部署链路（kadmin/GM/Jenkins/Mongo）

## ✅ 权威工具 = `test-env-prepare-x3`（QA 官方 skill，2026-06-25 装好）
位置 `~\.claude\skills\test-env-prepare-x3\`，源 `git@git.tap4fun.com:skills/qa/test-env-prepare-x3.git`。
**X3 测试环境的唯一入口**，一站覆盖：kadmin 部署/workflow、GM 指令(iGame 网关)、改时间(GM+物理机 JumpServer)、跨服活动(GVG/KVK/ZVZ)、Jenkins 构建打包、Mongo 玩家数据查询、Jira。脚本全在 `scripts/`：kadmin_api / gm_execute / jenkins_api / mongo_query / igame_activity / jira_api / jumpserver_client / config_query。
- ⚠️ `npx skills add` 会**只拷 SKILL.md 且因 cwd 装歪**到 `.agents/`；正确做法=直接 `git clone` 到 `~\.claude\skills\test-env-prepare-x3`（带 scripts）。
- 前置（SETUP.md）：`~/.igame-credentials.json`(token+clientId，会过期)；`~/.jira-credentials.json`；依赖 `pip install openpyxl asyncssh requests pymongo`(2026-06-25 asyncssh 已补装)；Jenkins(172.20.110.29:8080)/Mongo(x3-beta-nlb.a3games.com:27017) 需内网/VPN；kadmin/Mongo 凭证已内置脚本。
- 🪤 **iGame dev/beta 是两套独立登录/token，不通用**（2026-06-25 实测）：`.igame-auth.json`（igame-gm-send 用，默认 dev）是 **dev token**，拿去打 beta 网关(`ms-inner-gateway-qa`)→**401**（非过期，JWT exp 还在；是环境不对）。beta token 要单独登 **https://igame-qa.tap4fun.com** F12 取 `ark_token`/`ark_clientId`。test-env skill：beta 读 `~/.igame-credentials.json`、dev 读 `~/.igame-credentials-dev.json`（igame_activity.py:110 按 env 选文件）。kadmin 不受影响（走自己的 access_key）。
- **`.igame-credentials.json` 可从同环境 `.igame-auth.json` 派生**（仅当两者同环境时）：（后者是 igame-gm-send 用的，含 token/clientId/gameId1090/regionId201，就是 X3 token）：`$a=gc .igame-auth.json|ConvertFrom-Json; @{token=$a.token;clientId=$a.clientId}|ConvertTo-Json|sc .igame-credentials.json`。token 过期时先更新 .igame-auth.json 再重跑这句，不用单独登 igame-qa 取。

## kadmin_api.py 实操调法(2026-06-26 部 master 到 220 实测)
- **是函数模块、无 CLI**：`python kadmin_api.py query` 不工作；必须 `import`：`sys.path.insert(0,"scripts"); import kadmin_api as k; k.query_app(name=[...])`。
- **查现状**：`k.query_app(name=["default_PlayService_220","default_MapService_221","default_CenterService_62"])` → `r["info"]["list"]`，每项关键字段 **`Name` / `LastDeployTag`(=分支tag) / `Status`(Run/Down) / `ConfigStatus` / `LastDeployTime`**（`ApplicationImages` 常为 None,看不到可用tag）。
- **部署**：`k.deploy_app(name=["default_PlayService_220","default_MapService_221"], tag="master")` → 返回 `nameStatus[].status=false`(=已提交未确认,**不是失败**)+`applicationDeployHistoryId`。**别信即时返回**,等~20s `query_app` 看 `LastDeployTag==目标 && Status=="Run"` 才算成(铁律3);`app_history(ids=[...])` 看 `status:1`=成。tag 直接用分支名(master/qa/dev/dev_festival)。
- **220 现状基线(2026-06-26)**：220/221/Center62 默认在 **`qa`**(非旧 memory 写的 dev_festival,那条已过时);Play_220+Map_221 部 master 成功 Run,Center_62 留 qa。⚠️镜像 commit 从 kadmin 拿不到→无法确认某 tag 镜像含哪个提交(取决于 Jenkins 构建时间),要确认配置含某改动得另查构建/导表时间。

## kadmin 双 key（SKILL.md；kadmin_api.py 只内置 beta，dev 要手改 BASE_URL+ACCESS_KEY）
- **beta = `5df3d84a-6960-11f1-ac6a-0242ac130002`**（TeamId=25，服 110-510，api-kadmin-beta.tap4fun.com）
- **dev(inner) = `bcd84309-6f93-11f1-acba-0242ac1f0003`**（服 100-105/1530，api-kadmin-inner.tap4fun.com）
- ⚠️ 禁 import P2 的 kadmin api（P2 是 TeamId=7，会打错组织）
- kadmin_api.py 函数：query_app / deploy_app(name,tag) / offline_app / restart_app / app_history(ids) / execute_workflow(name=) / query_workflow / workflow_history。execute_workflow **只认 name 不认 id**。

## ✅ 验「某 MR 已进 beta 部署」证据链（2026-07-13 储蓄罐 MR!718 实操，无法读 beta 日志/无版本GM 时用这条）
kadmin 看不到镜像 commit（旧坑），闭环走四步：① GitLab API 拿 MR `merge_commit_sha`+merged_at ② Jenkins `x3-server_rebuild` 找合并时间**之后**的 SUCCESS 构建，读 `consoleText` 里 `gitCommitID=<sha>`（构建实际编译的 commit）③ 本地仓 `git fetch` 后 `git merge-base --is-ancestor <merge_commit> <gitCommitID>` 验包含 ④ `deploy_app` 后 query_app 看 **LastDeployTime 刷新为刚刚**（同 tag 重部署会拉 registry 最新镜像，时间不刷=没真部）。注意：registry `dev` 镜像由 game-server-bin CI 异步出，token 看不到该仓（404），只能靠②③间接证；构建 push bin ~构建开始后 10min，镜像再晚几分钟。附：服务端**无模拟购买礼包 GM**（搜遍 GMHandler 充值/购买/支付），验购买写库行为只能客户端真买+Mongo 反查。🪤**在线玩家 Mongo 数据是滞后快照**（定期存盘），刚发生的状态变更查不到→GM `trysaveanddestroy`（BasicMeta.Gm.cs「存盘并尝试销毁」）强制刷盘再查，存盘先行、销毁有状态守卫，在线测试号安全（07-13 验储蓄罐时间戳实测）。

## ⚠️ 部署铁律（我 2026-06-25 部 22 区漏过 Center，记牢）
1. **Play+Map 必须同批部署**：MapID=PlayID+1（Play 320→Map 321），一次 deploy_app 调用一起发。
2. **换分支时同主机 Center 也要一起**保证版本一致。死结：Center 被同主机多区共用，多区不同分支时 Center 只能一个版本→必然不一致。单服测试这种不一致**被容忍**（部前 220 在 dev、Center_62 在 qa 就已混）；只要目标分支没改 Center 侧跨服协议/序列化就 OK。
3. **部署后必复查**：deploy 返回成功≠存活，等 ~20s 用 query_app 确认 Status=Run，Down 重试一次。
4. workflow（热更/清服）**内部参数写死按服绑定不能跨服复用**；清服会清 MongoDB 不可逆。

## 🔴🔴 配置热更 workflow 会打断 iGame GM 网关注册 → 玩家进不去（2026-07-15 踩坑·亲手救回）
- **配置热更走 kadmin workflow**（不是 deploy_app）：`query_workflow(page,limit)` 必带分页；执行 `execute_workflow(id=)`（内部按 id 查回 name 再发，绕开中文名经 GBK 终端乱码）。**330 = id 1250「beta-330-热更配置+代码」**（两阶段：同步配置+代码 / 热更）；`workflow_history(workflow_id=1250)` 看最新一条 status=success + 两 task executeResult=success 才算成。
- **🔴 同主机有同名「beta-330-清服」(id 1234)**：清 MongoDB 不可逆。执行前**必按 id 查回 name 断言 `'热更' in name and '清服' not in name`** 再发，绝不硬抄 id。
- **🪤 热更是进程内热重载（deploy_app 时间不变，容器没重启）→ 会把服务端↔iGame 内网关的注册弄丢**：热更后 `gm_execute` 全部报 **`serverID:330 error: POST_/ark/gm not support`**，等 2-3 分钟不自愈；**玩家也可能因此登录不进（"游戏进不去"）**。
- **✅ 恢复 = 对该服 `deploy_app(tag='dev')` 整机重部署**（容器重启重新注册网关），~35s Run、再等 **~75s** GM 从 not support 恢复到 Success。**注意重部署后玩家被踢下线**：`opengiftntf` 等在线态 GM 会返回 `Success: []`（空=没在线玩家收到，非成功推送；成功时是 `Success:[{uid,gmResult:"errCode:0"}]`）→ 让用户先登录再重推。
- **口径**：改测试用户配置想生效，别只热更（会踩上面这坑且展示未必变，见下条）；单服测试直接 `deploy_app` 重部署最稳（顺带保证进程重启加载新配置）。
- 🔴🔴**热更 workflow「配置重读」会静默不生效——已实锤(2026-07-16 船只手册D7)**：330 连跑两次 id1250 全 success(两 task 都 success)，服务端实际仍跑旧 ActvOnline/TimeCycle(新玩家身上创建的活动实例窗口=旧 TC 语义)。**workflow success ≠ 配置生效，验证配置类改动必须 deploy_app 重部署**。
- ✅**零副作用「服务端配置新旧」探针 GM**：`removeserveractivitybycfgid <新加的活动cfgId>`(需 playerIds)——返回 `activity config not found`(1017001系)=配置旧；返回 `player X has no activity for cfgId=`(1017012)=**配置已含该活动**=新。不改任何状态(玩家没实例时)。同 GM 也能**下掉玩家个人级活动实例**(自动识别个人/服务器/跨服,`removed N player activities`)，清测试号残留实例用。
- ✅**验「注册相对开启」类活动(TriggerType=3 TC)标准姿势(2026-07-16 船只手册D7全程踩通,四条缺一不可)**：
  1. GM `setplayercreatetime <2026-07-26/00:00:00>` 拨建号时间(getplayercreatetime 先记原值可回拨)。**拨的方向有讲究**：登录补触发守卫(`TimeCycleMeta.cs:478 if(startTime<=lastStartTime) return`)会吞掉"新算开始点 ≤ 已记录上次触发点"的事件——**必须让 新createDate+N天 落在(已记录lastStart, 服务器now]区间内**(即比上次触发记录更晚且窗口已开)。往更早拨(想"更老账号")反而永远不触发。
  2. 先清该号旧活动实例(`removeserveractivitybycfgid`)，否则 BaseActvID 互斥挡新活动创建(兼容设计;还有死缝:TC fire 时旧实例在→挡掉,之后清旧实例也不会补建,本周期错过)。
  3. **活动补建只在玩家实体冷加载时跑(`TimeCycleMeta.OnPostInit`→InitPlayerCreateTimes+InitTimeCycleInfo)**：`setplayercreatetime` 的 OnPlayerCreateTimeChanged 只重算时间**不建活动**。⚠️实体缓存极粘(2026-07-16 实测)：客户端杀进程重开/切服再切回/GM `trysaveanddestroy`(反复 success)**全都没让实体真正冷加载**——**唯一确定性手段=deploy_app 重启该服进程**,重启后随便一次 GM 调用把实体拉起即完成补建(不用等用户登录,GM 拉起→trysaveanddestroy 落盘→Mongo 查 activityDict 即可闭环验证)。
  4. **反推服务器当时跑哪版配置**：看玩家身上活动实例 startTime=建号日零点(D0语义)还是+N天(DN语义)。注册类 TC 的 StartTime 导表时由 timecycle_def.py 转毫秒(`7d 00:00:00`→604800000)、服务端 long.TryParse——机制正确,别怀疑这层。
  - ⚠️`setplayercreatetime` 副作用：所有按注册天数走的内容(新手七日/开局限时礼包/引导期活动)立刻按新号龄处理,新手期内容会消失——**看起来像清号**,对用户自己的号做之前先说明并留原值。
  - 🪤**Unity 编辑器客户端的配置=本地 x3-project 工程 `client/Assets/Res/Config/ProtoGen`**,不跟服务端热更走——服务端建了新活动实例但编辑器客户端配置里没这行(如新增 ActvOnline 行)照样不渲染。验证前让用户 pull 客户端仓(jolt 导表会把新 ProtoGen bytes 提交进 client 仓对应分支)。服务端真相以 Mongo activityDict 为准,展示别当证据。

## 🪤 礼包/奖励类配置验证：展示 vs 到账两条线（2026-07-15）
- **礼包四格「展示」由客户端用客户端自己的配置画**（客户端 build 配置旧→展示还是旧道具，跟服务端热更没关系）；**「到账」（买了发什么）才由服务端配置决定**。→ 验 Reward 改动是否生效，**以到账为准，别信展示**。
- **服务端权威验证 GM**（免真买、免 Mongo 也能先验配置）：`endowreward <RewardID>`（`GMEndowReward(cfgID)`，直接按 Reward 表 ID 投放该奖励到玩家；配 Mongo 反查背包看发的道具 ID 实锤 52003 vs 7002）。
- `opengiftntf <PackID>`（`GMOpenGiftNtf`，仅对 `GiftConst.TriggerPackTypes` 触发型礼包有效）= 给在线玩家推礼包弹窗，方便测展示，不用等自然触发。

## Beta 拓扑（主机→Center/Play/Map/Kvk）
| 主机 | Center | Play | Map | Kvk |
|---|---|---|---|---|
| beta-001 | 61 | 110,120 | 111,121 | — |
| beta-qa-001 | 62 | 210,220,230 | 211,221,231 | — |
| beta-qa-002 | 65 | 500,510 | 501,511 | 900 |
| beta-qa-003 | 63 | 310,320,330 | 311,321,331 | 930 |
igame serverId == kadmin PlayService 编号（serverId 330 = PlayService_330）。物理机改时间走 JumpServer(x3-beta-qa-00N-sv-x3a3)，改前先 disable_ntp。

## X3 微服务架构（与 X2 的 default_game_<id> 不同）
`default_PlayService_<N0>`(逻辑)+`default_MapService_<N1>`(地图)成对=一个区；`default_CenterService_<id>`跨区；`default_KvkMapService_<id>`；基础设施 webtool/beta-door/beta-gate。query name 过滤用 `default_PlayService` 等前缀，`default_game_`/`x3` 返 0。

## GM 关键规则（gm_execute.py / iGame 网关 ark/gm-operate/add）
- gmCommand 内 `serverIds`/`playerIds` 是**字符串**逗号分隔非数组；cmd 全小写(服务端补 gm 前缀)；**禁中文分号**(JSON 反序列化报错)；玩家级指令必须带 playerIds 否则走服务器级分支(`entity is not existed`)。
- **iGame success≠GM 成功**，必查 detail 接口 `contents[].returnInfo`。errCode:6=该进程缺此 GM(版本旧需重部署)。
- 改时间：单服 `setservertime`(Play+Map,需playerIds)+`setcenterandkvkservertime`(Center,数秒内组合)；永久改走物理机 JumpServer。完整 GM 列表见仓库根 `x3-gm-commands.md`(471服务端+109客户端)，常用 ID 见 `ID_REFERENCE.md`。

## 🔴 iGame 部署活动用 110 服当「配置校验源」（2026-06-25 破案·重大坑）
现象：iGame 部署世界杯 5 活动(开箱101516/累充100597/签到101403/兑换101339/BP102243)到 220，提交 success 但 deploy detail = `deploy:"failed", deployMsg:"cfg is empty", serverId:"110"`，活动不落 220 的 ServerActivity。
根因：**iGame(X3 beta)拿 110 服的已载配置来校验活动 activityConfigId**。110 当时跑 `master`(无世界杯 dev_festival 配置)→校验"cfg is empty"失败→连带不部到目标服。serverId:110 是**校验源服**不是部署目标。
**修复**=把 110 切到含该活动配置的分支：`deploy_app(name=['default_PlayService_110','default_MapService_111'], tag='dev')`(dev/dev_festival 都有 WC 配置)→ 再重发活动到 220(failed 记录不自动重试，必须重 submit)→ 5 个全部 OK 落 220(ark 10462-66)、GM `GMPrintServerActivityByCfgId 101516` count=1。
**铁律**：iGame 部署任何 **dev_festival/feature 分支独有的活动**前，先确保 **110 服在含该配置的分支**(查 `find`/query_app 看 110 的 LastDeployTag)，否则 cfg-empty 静默失败。110 是 X3 beta 的 iGame 配置参照服。
附：活动落库验证=Mongo `gs_game_<服>.ServerActivity` 查 cfgId(有 `arkActivityId`=iGame 部的)；窗口按服游戏时间(getservertime,需 playerId)设、宽窗避时区歧义。

## 竞猜(type71)iGame 部署配方(2026-06-25 跑通·可复用)
ark/activity/submit 提交体每个活动项加字段 **`customParam`**(JSON **字符串**)=`{"packIdA":<A队base+档>,"packIdB":<B队base+档>}`。服务端链路:iGame `customParam`→`activityData.customParam`→`arkCustomParam`(存 ServerActivity)→`WorldCupGuessCustomParam`反序列化(内层 key=`packIdA`/`packIdB` camelCase,ServerActivityWorldCupGuessMeta.cs:39)。
- activityConfigId = ActvOnline 6位号 **102920-102992**(73实例,≠ContentID 2920)。一实例=一场一档两包。
- 礼包号=`894000+队号×10+档位`(队号=FIFA三码字母序1-48,ALG=1…UZB=48;档 0免费/1=$4.99/2=$9.99/3=$19.99)。生成器 `KB\产出-数值设计\X3_世界杯\世界杯竞猜_对阵生成器.html`(脚本 `_gen_对阵生成器.py` 读 live Pack 验证)。
- igame_activity.py 的 submit_activity **没有 customParam 字段**,要直接拼 body urllib POST(_headers 复用)。验证:Mongo 查 ServerActivity.arkCustomParam 有值 + GM `GMPrintServerActivityByCfgId <cfg>` count=1。本地 GM `GMAddServerActivityByCfgId` 不带 customParam→开不出对阵,竞猜只能走 iGame 测。
- 已部 4 测试场到 220:102920 巴西vs德国免费/102921 阿根廷vs法国4.99/102922 英格兰vs西班牙9.99/102923 葡萄牙vs荷兰19.99。
- 竞猜礼包奖励=**按档共享、与队伍无关**(Pack.Reward[col13]:免费→291335/4.99→291101/9.99→291330/19.99→291399,任意队同档同奖)。$9.99(291330)=40券1146+5000钻+50VIP+**1148世界杯自选助威头像框宝箱**(开箱291201,任选各队框)。**小组赛档位发的是自选框宝箱1148,队伍专属框803xx是淘汰赛轮次才按队投**。

## 🔴🔴 iGame 部署 deploy:failed 错误码速查 + beta 服时钟时移坑（2026-06-27 破案）
- **`deployMsg` 是数字=服务端 ErrCode**(定义 `client/Assets/Scripts/CSShared/Common/ErrCode/ErrCode.Activity.cs`)。常见：**1017050=`ErrCodeArkIdActivityEndTimeLessNow`(结束时间<服务器当前时间)** / 1017001=ActivityCfgNotFound / 1017011=ActivityCreateFailedServerNotSupported(CreateNewServerActivity返null) / 1017045=ArkIdActivityNotExisted / 1017048= DataError / 1017049=NoActivityConfigId。
- **★beta 服游戏时钟被时移到未来(测节日用)**：2026-06-27 实测 **220 时钟≈2026年8月底**(现存活动窗口 08-15~08-29 status=5进行中、酒馆到09/10月)。**iGame 部署窗口必须设在目标服游戏时钟的未来**,用真实当前日期(如06-28)=对该服是过去→`deploy:failed 1017050`。**查目标服当前游戏时钟法**=读该服现存活动窗口(`activity/list` 看 status=5/进行中那批的 start/end 区间)或 GM `getservertime`(需playerId)。
- 🔴🔴**中文name乱码坑(2026-06-27·prod实锤)**：官方 `submit-cross-server.js` 用 node `JSON.stringify` 发**原始UTF-8中文**body→iGame服务端按**GBK**解→后台活动name全乱码(`ʤ��Ԥ�...`)。UI/其他工具部署的中文name正常(读回`name`字段对照:别人的13726"酒馆争霸"正常、我的13733乱码)。**修=body里中文转`\uXXXX`纯ASCII**(编码无歧义,服务端怎么解都对)：**最稳=改用python提交 `json.dumps(payload,ensure_ascii=True).encode('ascii')` urllib POST**(原生输出\uXXXX,实测name读回正常),或给node脚本submit body加 `.replace(/[-￿]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0'))`(注意JS源里是`'\\u'`双反斜杠·易写错)。⚠️注:iGame读回`name`字段是准的(乱码就是真乱码),但读回`cn`字段(活动配置名)永远GBK乱码=API读取quirk别混淆。
- 🔴🔴**血泪教训:prod 绝不能用 API `batch_offline` 清理活动(2026-06-27踩坑)**:prod **submit 免审批**(即生效),但 **`batch_offline` 提交的是「下线申请」→status=8 进审批队列**,**API 撤不掉、连提交者UI也撤不掉**(`batch_offline`再调返success但还8;`submit`带id只会新建一条不更新原记录·徒增垃圾)。**status=8 只能由有下线审批权的人在 iGame 后台审批队列 通过/驳回**才能离开。**所以:prod 清理测试/误部署活动一律走后台UI下线,别用API batch_offline**(beta可以·beta下线直接生效无审批)。误造的status8实例若只在个别测试服(如1910)且与正式批重复=基本无害,等审批人处理即可,别再API折腾。
- ✅**部署前 double-check 已固化进 `submit-cross-server.js`(2026-06-28,防重复+判B状态)**：每次 submit 前自动拉 activity/list 查：①**重复**=同 activityConfigId + 同 serverId + **时间窗重叠**(`s1<e2&&s2<e1`) + 对方 status∈{2待开,5进行中} → 真发 ABORT(exit3)。⚠️**时间不重叠不算重复**(同cfg顺序复用如R32用完R16再用是合法的,只按cfg拦会误杀)。②**B状态**=同cfg+server 有 status8 卡单(下线申请待审批·API清不了·需UI审批)→ 一并拦+提示。dry-run 只报不拦;`--force` 强过。**实测:对已有13750(live)+13792(status8)的cfg102920 dry-run 正确报出两者**。→ 杜绝"没核实旧的就重上撞一堆重复"(2026-06-28 撞16重复的根因)。
- 🔴🔴🔴**铁律(用户2026-06-28定):每次下线/撤回活动必做三步审查,违反=事故**：① **操作前查 status**(`activity/list` 按 id/cfgId 看当前状态);② **按 status 选对接口**(未上线/审批态 status2→**recall** `/activity/recall/{id}` / 上线中 status5→**cancel** `batch_cancel` 或 offline;**严禁无脑 batch_offline**——它对 status2 会造成 status8 审批卡单更难清);③ **操作后复查 status 确认真生效**(prod batch_offline→status8≠完成;recall/cancel 后该变 19/7)。别只看接口返回 success(网关 success≠真生效)。
- ✅**X3 活动操作正确接口(2026-06-28 审查·权威源=`~\.claude\skills\igame-skill\igame-routes.json`)**：均 webgw-cn + `/ark` 前缀。
  - **下线 offline**：POST `/ark/activity/batch_offline` {ids,reason} →prod 进 **status8(下线申请待审批)**。
  - **撤回 recall**：POST **`/ark/activity/recall/{id}`(id 在 URL 路径,不是 body!)** ,单 id。←之前 404 是因为我用错路径 `/activity/operation/recall`+body。
  - **取消 cancel**：POST `/ark/activity/batch_cancel` {ids,reason}（上线中用）。
  - **删除 del**：DELETE `/ark/activity/{ids}` {reason}。
  - 调用可走 `~\.claude\skills\igame-skill\scripts\igame-query.js`(自动加 /ark + 填 {id} + 用 .igame-auth.json 的 gameId1090):`node igame-query.js write activity/recall/{id} '{"id":13792}'`。
  - **状态→操作映射**：未上线/审批态(status2)→**recall**(撤回申请);上线中(status5)→**cancel**或offline。**误部署的 status2 该 recall 不该 batch_offline**(batch_offline 会进 status8 审批态更难清)。
  - ⚠️旧 memory `[[feedback_igame_cancel_vs_recall]]`(operation/recall 路径)是别项目旧口径,X3 别用,以本条 igame-routes.json 为准。
- 🔴**prod 重部署活动前必查旧实例真 status=19,别信"已撤回"(2026-06-28 撞16重复踩坑)**：prod 撤回只到 **status8(下线申请待审批,不终结)**,用户说"撤回了"可能只撤了部分/没生效。不核实就重上→旧的还 live(status5)+新的=**整批重复**。**铁律:重上前 `activity/list` 按 activityConfigId 查,确认旧实例都 status19 才上;残留 status5/8/2 的先处理**。误造的重复用 `--offline` 提下线(进status8 审批队列拦住不激活,但终结仍需审批人/UI)。
- **status=11 = 下线申请被驳回后的死状态(2026-06-28实测)**：deploy=0、无运行时activityId、没落到任何服=**不 live、废条目**。下线申请(status8)被审批人驳回→status11。判一个实例是否真 live 别只看 status,看 **responses[].deploy=='success' + 有运行时雪花 activityId**(真落服)才算 live;status5+deploy55/55+雪花id=真 live。
- **iGame 活动 status 码**：**2=已排期待开始(startTime未到,per-server responses还空·正常)** / 5=进行中live / 14=? / 19=已下线/撤回。**未来开启时间的活动提交后=status2**,per-server deploy结果到startTime激活才回写→要核deploy成功须等激活后复查(别看到status2/responses空就以为失败)。
- **★gateway success / activity/list 里有 customParam ≠ 部署成功**：必看 responses[].deploy=="success" + activityId 非空(雪花号),或 Mongo `gs_game_<服>.ServerActivity`。deploy:"failed"+activityId:""=服务端建活动失败,看 deployMsg 错误码定位。
- ✅**竞猜 API customParam 部署 220 实证成功**：现存 10467-10470(cfg102920-923,customParam齐,deploy=success,窗口08-15~08-29)。失败案 10500=同 cfg102922 但 endTime 用了06-28(过去)→1017050。**修=窗口改对齐220时钟(如08月)重发**。
- ✅**2026-06-27 整套竞猜 beta220 跑通(B方案)**：首批4场窗口取 **08-15~09-20(开启=220已过去→马上生效·结束=220未来→保持开)**,deploy全success(各自customParam正确)。**最终结构=4场×4档=16实例**(用户定:每场都4档免费+4.99+9.99+19.99)=活动ID 102920-102935,部署单号10513-10528。批量改结构流程=`--offline --ids <旧全部>`下线→python行表生成16实例payload→`--env beta --no-aggregate`重发→读回校验deploy=success。免费档packId=队基号(队号×10+894000),+1/2/3=$4.99/9.99/19.99。**"跑配置/马上上线"逻辑=不必精确对齐服钟,窗口设(过去开~足够未来关)即可全绿**(220当前钟∈08-15~09-28之间:08-15活动live、09-28活动status4未开)。批量payload生成法=python按(cfg,对阵,packIdA,packIdB)行表+统一窗口→喂 submit-cross-server.js `--env beta --no-aggregate`。
- 🔴**拨真实时间(A方案)被JumpServer权限挡**(2026-06-27):`reset_time_to_now_sync`/`check_time_sync` 连 JumpServer 成功但主机资产 `x3-beta-qa-001-sv-x3a3` 报"没有资产/不存在"(林康账号无该资产授权或名变)→改不了物理机时间。GM回拨路:`setservertimebydhms`不支持回退、`setservertime`绝对时间需220的playerId且往回拨有风险。**要拨真实时间得先解决JumpServer资产授权/正确资产名**。

## 深海节 iGame 部署记录（2026-06-25·220 beta·10/10 OK）
深海节 10 个 AO 全部部到 220(窗口同 WC 08-15→08-29,acrossServer=0)：累充100598/BP102244/转盘101025/兑换101340/大富翁兑换101341/装饰阶梯106103/拜访105605/酒馆10071704/大富翁102802/许愿池105013。前置=110(dev)有全部 10 AO(校验过)。
- ✅ **许愿池(type50 跨服)在 beta 能 iGame 部署成功**(220 有 CenterService_62)——区别于本地单服开不了(缺 Center,见 [[project_x3_deepsea_festival]])。跨服活动 iGame 部署会 forward 到 center(ActivityMgr.Ark.cs:152)。
- 大富翁 102802 = TimeController=0 deploy-驱动,靠 iGame 部署控时(非自动开)。

## 🪤 排查坑：客户端连错环境 → 追错服的状态（2026-06-25 实例）
现象：beta 220 部了 dev_festival 后，Unity 里看到「航海之路大富翁(102802)开了」，但 Mongo 查 beta gs_game_220 的 ServerActivity **没有 102801/102802 记录**。
根因：**Unity 客户端当时连的是 dev 环境**，看到的是 dev 服状态，不是 beta 220。一路顺着服务端 Type28/空 TimeController 逻辑挖是白挖。
教训：排查「为啥某服显示某状态」**第一步先确认客户端(Unity)连的环境(dev/beta)与你查的服务端环境一致**，再往服务端逻辑挖；客户端连 dev 时 beta Mongo 查无记录是正常的（不是 BUG）。
附带学到的 Type28 开启逻辑(ActivityMeta.cs:418-458)：按绑定 TimeCycle.TriggerType 分支——TT=4 海域开放走 IsOpen(海域时钟)；TT=5 触发后计时走 firstTriggerTime；其它走 IsTimeCycleOpen。**空 TimeController→triggerType=0→走 else 分支 IsTimeCycleOpen(空,now)**(待确认空 cycle 返回);102802(深海航行/成就礼包版)TimeController 空,102801 绑 TC2702。

## ⚠️ feature/dev_festival 分支测不了 beta（无 docker 镜像）→ 用本地服（2026-06-28 实证）
- `deploy_app(tag='dev_festival')` 报 `manifest ...:dev_festival not found`=**不存在该分支 docker 镜像**。`x3-server_rebuild` job **不建镜像**,只编译+把 bin 提交到 `game-server-bin` 仓对应分支并触发下游 `x3-server_local_rebuild`(常卡巨长队列)→feature/dev_festival 分支镜像短期拿不到。**结论:要在 beta 测 feature/dev_festival 代码或配置,基本走不通;改用本地服 3080。**
- 🔬**镜像产线真相(2026-06-29 查清·已写进 `test-env-prepare-x3` SKILL.md「单独分支构建部署流程」段)**：kadmin 部署=拉 `t4f.io/x3/gameserver-new:<分支>`;**没有任何 Jenkins job 直接 docker build/push 这镜像**(实测 x3-server_rebuild/x3-server_local_rebuild/x3-server_rebuild_qamaster/x3-serverbuild2 控制台都无 docker/buildx/gameserver-new 推送)。镜像由 GitLab 仓 **`x3/deploy/game-server-bin` 的 CI** 构建,**CI 大概率只 gate dev/qa/master**→feature 分支 push 进去不一定建镜像=manifest not found 的根因。
- 🧪**"硬试建 feature 镜像"流程(用户 2026-06-29 要走)**：①X3导配置 branch=目标分支(~3min) ②x3-server_rebuild branch=目标分支 publish=Debug(~8-14min,push bin 到 game-server-bin 同名分支) ③等 game-server-bin CI 异步出镜像 ④`deploy_app(tag=目标分支)` 带重试。**赌点=步骤③的 CI 会不会给非主干分支建镜像**;若④仍 manifest not found 即坐实 CI 不覆盖 feature 分支→转本地服。🔴**本次 dev_festival 硬试结论(2026-06-29·失败)**：导配置#1370 OK→rebuild **#26841 FAILURE**,失败点**不在 CI gating 而更早**=`git push` bin 到 `game-server-bin` 被 **pre-receive hook 拒**(`LFS objects are missing, try "git lfs push --all"`→`remote rejected dev_festival (pre-receive hook declined)`)→bin 没进仓→无镜像。Jenkins push 步骤没跑 `git lfs push --all`。**硬试走不通,feature/dev_festival 用本地服 3080 测**;220 未受影响(deploy 步因 rebuild 失败自动跳过,仍 master/Run)。
- **JumpServer 林康账号对 `x3-beta-qa-00N-sv-x3a3` 报"没有资产"→读不了 beta 服日志**(只能 Mongo 间接证)。要字面日志只能本地服。
- 🔴**「不合 dev 单独部某 feature 配置到某 beta 服」走不通(2026-07-16 航海之路 r2 问 330 实证)**：beta 单服的部署+热更都**绑定该服在跑的分支、无分支参数**。① `deploy_app(tag=<feature>)` 无镜像(feature 不建镜像)；② 热更 workflow(如 330=id1250「beta-330-热更配置+代码」)「同步配置+代码」步**拉的是该服绑定分支(如 dev)的 gdconfig，无 branch 参数**(SKILL.md:475-477，task 参数写死绑应用名+路径 `/data/x3/reload/Resource/330/`)→拉 dev 配置不是你的 feature；③ 手动改 workflow 参数/往物理机 reload 目录塞 bytes 要 JumpServer 物理机权限(林康账号无 beta 资产授权)。**即便服务端代码零改(纯配置换皮)、330 跑 dev 镜像已含新逻辑(如 BaseActvID)，配置也进不去**——330 认的配置源就是 dev。**结论：要在 beta 单服验 feature 配置=先合进该服绑定分支(dev)；不想合就本地服 3080(feature 配置直接 cp bytes,纯配置够验)。**
- 🏗️**服务器构建产线换代（2026-07-16 实证）**：`x3-server_rebuild`/`x3-server_rebuild_qamaster` **已禁用**（trigger 报 409 not buildable），新入口=**`x3-serverbuild2`**（参数 branch/publish=Debug，近期 #10 dev SUCCESS）。⚠️当天构建节点标签 `x3-server-build` **无任何在线节点**（x3-dev-cd/x3-online 全离线）→全队列瘫，任何分支都建不了（队列项会一直挂着等节点）。serverbuild2 是否修了 06-29 的 LFS hook 坑未验证（等节点恢复+构建成功+deploy 真拉到镜像才算通）。deploy_beta 试拉不存在 tag 安全：目标服保持原 tag 继续 Run，不会弄坏。
- **本地服验 dev_festival 配置最快**：`cd Tools/table_exporter && python ExportTable.py`(从 `C:\x3\gdconfig\tsv` 当前分支导出)→`cp temp_dev/ProtoGen/<改的>.bytes client/Assets/Res/Config/ProtoGen/`(schema没变仅加数据行就行)→重启本地 Game+Map(`--no-build`)或 `!gm ReloadGameServer` 热更。日志验 `StartPreloadData...` 无 `InvalidProtocolBufferException`=配置干净。
  - 🪤**导表产物在 gdconfig 仓根 `C:\x3\gdconfig\temp_dev\ProtoGen\`,不是 `Tools\table_exporter\temp_dev\`**(EXPORT 输出路径相对仓根,别在 cwd=Tools 下找会扑空)。i18n 16 语言 bytes 在 `temp_dev/ProtoGen/i18n/*.bytes`→对应 client `Assets/Res/Config/ProtoGen/i18n/`。ExportTable 打印 `protoc 成功/generate localization bytes success/MD5 written` 且无 Exception=成功(红色的 `Import CustomMessage.proto unused` 是 warning 非错)。
- ✅**「部署 feature 分支到本地服 3080」完整流程(2026-07-01 X3NEW-hero-handbook-deluxe 实操)**：① `cd /c/x3-project && git pull --ff-only origin <分支>`(client 是子目录一起更新;gitlink gdconfig 跟 hook 走)② 本地导表(上条,从 `C:\x3\gdconfig` 当前分支)→ cp 有差异的表+i18n+`AllTableDataMd5.txt` 到 `client/Assets/Res/Config/ProtoGen/`(只 cp 差异表·i18n 大文件跳 cmp 直接全量 cp 省时)③ `stop_gs.py --server_id 3080`④ 重编 `GameServer.Hotfix.csproj`+`MapServer.Hotfix.csproj`(**必看 0 错误**)⑤ 先起 Game 等 `PlayService started` 再起 Map 等 `MapService started`⑥ 复查:两进程在+telnet 端口 26080/26081 LISTENING+启动段无 `InvalidProtocolBufferException`。⚠️**并发合并坑**:若正好有人/别进程在同仓 `git merge dev_festival`(有 `UU` 未解文件/`VersionControl.cs` 冲突标记 `<<<<<<<`),重编会报 `CS8300 遇到合并冲突标记`——**先等冲突解完(git diff --diff-filter=U 空)再编**,别硬改冲突文件(在途合并·`[[feedback_confirm_before_touching_inflight_repo]]`)。⚠️配置源若选「C:\x3\gdconfig 现状」而它落后 origin N 提交=测试服跑的是本地 WIP 非最新全量,口径要跟用户说清。
- 🔴🔴**本地服代码分支必须跟配置同谱系,否则 cp 新配置崩 UTF-8(2026-07-16 航海之路 r2 血泪 1.5h)**：3080 当时跑 `feature/siren-hud-hide-fix`(落后 dev 66 commit),往它 cp dev 最新配置 bytes 起服→`InvalidProtocolBufferException: String is invalid UTF-8`(`DecoderFallbackException bytes[96]`)崩在 `CfgHelper.StartPreloadData`。根因=代码分支服务端 proto 落后→dev 在其 fork 后改过多张表 schema→新 bytes 按旧 proto 解字段错位→字符串读到二进制。**只 cp 自己改的表也防不住**(落后太多多表 schema 变);**还原成该分支自己的 client ProtoGen 也崩**(环境早脏)。**判据+正解**：本地服验 feature 配置前先 `git -C C:\x3-project rev-list --count origin/dev...HEAD` 看落后多少;落后就先 `git stash push -u`(收 Unity .meta 噪音)→`git checkout dev && git pull --ff-only`→重编 GameServer.Hotfix+MapServer.Hotfix→再 cp 我的表 bytes→起服(dev proto 匹配 dev+我的改动)。别硬 cp 新配置到落后的旧代码分支。
- 🐛**stop_gs.py 杀不干净**：只杀 `dotnet run` wrapper,不杀子进程 `GameServer.exe`/`MapServer.exe`→老服仍占端口跑旧配置。必须 `Stop-Process -Name GameServer,MapServer -Force` 按名杀。
- 📁**本地服真实日志在进程 cwd**：`server/GameServer/bin/Debug/net8.0/logs/game-3080.<真实日期>.log`(不是 `server/logs/`);文件名真实日期、行内带 game-time 戳(本地服钟在未来)。

## 历史：手搓的 `x3-kadmin` skill 已被官方覆盖（冗余，建议删）
本会话曾手搓 `~\.claude\skills\x3-kadmin\`（仅 deploy/find，单 beta key）。官方 test-env-prepare-x3 全面覆盖且更完整，x3-kadmin 冗余。

## inner dev 集群「全体 Down」诊断链路（2026-07-20 实证）
- **症状**：客户端卡 loading 75%（连不上 Gate 172.20.90.171:10011）+ 本地服 3080 起不来（etcd 172.20.90.151:2379 gRPC DeadlineExceeded）。
- **诊断**：inner kadmin API `POST /api/application-key/query-application-info`（BASE=`https://api-kadmin-inner.tap4fun.com`，Access-Key 见本文件 dev 行；body `{"page":1,"limit":300}` 全量 / `{"name":[...]}` 点查 / `{"fuzzyName":"etcd"}` 模糊）。本次 39 应用 37 Down、仅 mongo/webtool 活 = **宿主机重启容器未自启**（这批应用 restartPolicy=no）；宿主机本身 HeartbeatTime 正常 = 不是机器挂。
- **判「有没有人在修」防撞车**：看 `LastDeployTime`/`LastDeployTag`——有分钟级新鲜的 deploy 记录 = 运维正在操作，**别插手抢 restart**，挂端口监控等恢复。
- **依赖序**（若确认没人修需自己拉）：etcd → nats/redis → Gate_1 → Door_51 → Center/Play/Map。Gate 在 etcd 未起时 deploy 会起了就退（状态回 Down），先起 etcd。
- **实战陷阱（2026-07-20）**：运维修一早上没通=漏拉 nats（lastDeploy 停在 2025 年=从没被碰）——上层 Gate/Play/Door 反复拉反复退。**排查全 Down 恢复卡住时，先按依赖序核每个底层组件的 lastDeploy 新鲜度**，谁没被动过谁就是漏项。另：CC auto 权限闸会拦 kadmin restart 远程操作，需用户授权或用户在 kadmin 界面点。**恢复实操已全程验证（07-20）**：`/api/application-key/restart` 一次可批量传多个 name（Gate/Door/Center 一把全拉、25s 后全 Run）；nats 起后上层应用重拉即活，全链路当场恢复。
- 客户端连本地服 3080 也要过共享 Gate+etcd（本地服注册共享 etcd、Gate 路由），所以共享基建挂 = 本地服链路也全断。

## beta330 热更配置workflow不可靠, 需config时优先走全量重构建+重部署（2026-07-21 实证，X3NEW-792验证期间）
- **现象**：`beta-330-热更配置+代码`(workflow id=1250)多次报`success`，但GMAdd探针仍返回`config not found`——跑success≠配置真的进了330的运行态。且如果紧接着又做一次`deploy_beta.py`容器重启，两个操作前后顺序不同会让状态在"能用"和"config not found"之间反复翻转（怀疑热更workflow的"同步配置"步骤读的source ref跟容器重启后resource mount实际生效的source不是同一路径/时序）。
- **可靠路径（本次两次验证都成功）**：① kadmin对`x3-server_rebuild` job `enable`→`buildWithParameters branch=dev`触发编译（job默认disabled，用完记得disable还原）② 等~5-6分钟GitLab CI基于新bin出`t4f.io/x3/gameserver-new:dev`镜像 ③ `deploy_beta.py --server <sid> --tag dev`重部署(不要再跑热更workflow，跑了反而可能把刚生效的config状态搞乱) ④ GMAdd探针复验。
- **判据**：拿一个跟改动无关的老活动（如酒馆10071704）做探针对照——若它返回`1017012`(config在只是没实例)而目标活动返回`1017001`(config not found)，说明不是全局配置加载崩了，是目标改动没被这条路径带进来，该走上面的重构建流程。

## GM时间跳跃：单步大跳规避双开、但可能不触发结算tick（2026-07-21 X3NEW-792验证实证）
- **两步跳（23:59:00→次日00:05:00）在跨"活动开启边界"时，短时长(如24h)TC比长时长(7天)TC更容易双开**：同样两步法，7天TC的活动跨界后count=1，24h TC的活动跨界后count=2(两个实例窗口完全相同)。判定为引擎对短窗口TC创建缺去重的已知限制(同类precedent见7-15)，不是配置bug。
- **改用单步原子跳（一条命令直跳到边界之后）确实避免了开启双开**，但代价是可能不触发`OnDayUpdate`结算tick(ServerActivity.lastDayUpdateTime不更新，结算/发奖没跑)——这与更早记录的"大跳不逐日触发结算"是同一现象在不同尺度上的复现。
- **结论/建议顺序**：①测"活动开启"选单步大跳（防双开）②测"活动结算/发奖"仍需额外补一次贴近午夜的小步跨天(前一天23:59→次日00:05)才能确保触发tick，即使已经身处"边界之后"很久了，光是时间数字过了不代表tick被触发过。

## 🔧 功能分支构建镜像「卡在 env.json」= Dockerfile sed 分隔符撞分支名里的 `/`（2026-09-14 查清·可一行修）

**症状**：`server/docker/Dockerfile`(Release) 与 `Dockerfile_debug`(Debug) 第 ~217 行那步
`Inject git info into env.json` 报 `sed: -e expression #1, char 49: unknown option to 's'` 构建中断。

**根因**（本机复现实证，非推测）：该步是
```
sed -i "s/\"gitBranch\": *\"unknown\"/\"gitBranch\": \"${GitBranch}\"/g" "${ENV_JSON}"
```
用 **`/` 当 s/// 分隔符**，而 `GitBranch=$(git rev-parse --abbrev-ref HEAD)`。
主干名 `qa`/`master`/`dev`/`dev_stress` 不含 `/` → 一直没暴露；
**功能分支 `feature/xxx` 含 `/` → 替换串把表达式劈开 → sed 语法错**。`GitCommit` 是十六进制所以只炸 gitBranch 这一行。
⇒ 「只有功能分支卡、主干不卡」这个现象由此完全解释，**不是 CI gating、不是 LFS**（那是 2026-06-29 另一个坑，见上文）。

**修法**：换个分隔符即可（两个 Dockerfile 各一行，共 2 处）：
```
sed -i "s|\"gitBranch\": *\"unknown\"|\"gitBranch\": \"${GitBranch}\"|g" "${ENV_JSON}"
```
**自检**：`GitBranch=feature/x sed "s/a/${GitBranch}/" <<<a` 报错 / 换 `|` 不报错。

## 🔍 「热更带不带配置表」——代码侧是带的，断点在同步步骤（2026-09-14 读码查清）

一直以为「热更不带配置表」，**读 `server/ServerCommon/GameService.Reload.cs` 后订正：服务端热更链路本来就带**：
- `CopyFiles()`(L319) 从 `Config.CommonCfg.reloadDir`(env.json，容器内 `/home/reload/Resource`) 拷 **`Assets` + `Hotfix` 两个目录**；
  配置表 bytes 在 `Assets/Res/Config/ProtoGen/` 下 ⇒ **在拷贝范围内**。
- `ReloadTable()`(L295) 读 `Assets/Res/Config/ProtoGen/AllTableDataMd5.txt` 跟内存里上一版 md5 **逐表 diff**，
  只把**变了的表名**交给 `ReloadTableFunc = CfgHelper.ReloadAllLoadedCfgByFilenames` 重载。
- 所有真实 GM 入口(`PlayPreloadModule`/`CenterPreloadModule`/`MapPreloadModule`)都传 **`copyFiles: true`**；
  传 false 的只有 L682 的 reloadTest 自测路径。

⇒ **「配置没生效」的断点在上游**：kadmin 热更 workflow 的「同步配置」步没把新 bytes 放进 `/data/x3/reload/Resource/<sid>/`
（它拉的是该服**绑定分支**的 gdconfig、无 branch 参数，见上文 2026-07-16 条）→ md5 跟容器内一模一样 → diff 为空 → 一张表都不重载，
而 workflow 照报 success。这就是 07-16 / 07-21 两次「success 但配置是旧的」的机理。

**☠ 决定性探针（以后别再猜，直接看这行日志）**：
```
** ReloadTable finished, {N} tables reloaded, usedTime: ...
```
- **N=0** ⇒ reloadDir 里的配置跟容器里的一样 = **同步步骤没送到**，问题在 workflow/路径/分支，别怀疑服务端。
- **N>0** ⇒ 表真重载了，配置还不对就往业务侧查（活动实例已按旧配置创建、客户端自带旧配置画展示等）。

## ❌❌ 订正（2026-09-15 实测推翻下一节）：林康账号 JumpServer **零资产**，跳板机这条路彻底走不通

菜单级实测（只在 `Opt>` 里发菜单命令，**没登录任何机器**）：
- `p`(全部资产) / `h`(主机) / `/x3` / `/2740` / `/gs007` / `/gs0` / `/10.` / 直接输 `x3-beta-qa-001-sv-x3a3` → **一律 `没有资产`**
- `g`(节点树) → 只有 `└── 1.Favorite(0)`；`d` → `无数据库`；`k` → `没有kubernetes`；`r` 刷新后依旧
⇒ **`run_on_host_sync` 对任何主机都会 RuntimeError**（连得上跳板机，但进不去任何资产）。
与本文 2026-06-27/06-29 两条旧记录一致（那两条才是对的）。**要用跳板机必须先找运维开资产授权。**
🪤 另：跳板机输出是 **GBK**，`jumpserver_client.py` 里 `decode("utf-8")` 会出乱码，自己写探针要按 gbk 解。

## ✅ 查「线上服 N 跑在哪台物理机」= iGame `start-server/pages`（2026-09-15 打通，替代跳板机菜单）

kadmin 只有 beta、跳板机没资产 ⇒ **线上 serverId→hostName 的唯一可查口 = iGame 开服记录**（纯 GET 只读）：
```bash
cd ~/.claude/skills/igame-skill/scripts
node igame-query.js read "serverMgr/newServer/getPageList" '{"pageIndex":1,"pageSize":300}'
```
每行给 `serverId / serverName / hostName / hostId / dbName / dbUrl / configTag / imageTag / params`
（`params` 里有完整容器定义：`default_PlayService_<sid>`、启动命令、`/data/x3/reload/Resource` 挂载点）。
⚠️ 返回体**明文带 Mongo root 密码**，转述/贴报告前必须打码。
- 配套：`serverMgr/newServer/getHost` = 主机名清单（gs001-gs034 + gate001/002 + pushgateway）；
  `serverMgr/serverList/getServerList` = 导量/开服时间/注册数（**无 host 字段**）。
- **布局规律（175 条实测）**：主机 `gs001`…`gs034` 循环轮转，Play(N0)+Map(N1) 同机；
  2010-2400 在 x3-db01、2420 起在 x3-db02。
- **实例**：**2730→gs006 / 2740→gs007 / 2750→gs008**（均 x3-db02、master tag）。
- 注意行有缺漏（如 2741 在 pages 里没有独立行），判主机以同区 Play 行为准。

## 🔑 跳板机可跑任意只读命令查日志（⚠️ 已被上面一节推翻，保留作反例；2026-09-15 发现，SKILL.md 里被"改服务器时间"的标题埋住了）

`C:\Users\linkang\.claude\skills\test-env-prepare-x3\scripts\jumpserver_client.py` 的
**`run_on_host_sync(hostname, cmd)` 是通用 shell 执行器**，不是只能改时间——
机制＝asyncssh 连 `j.tap4fun.com` → 在 `Opt>` 输主机短名 → 落到目标机 shell → 跑命令 → 回收输出。
⇒ **`grep` / `tail` / `zgrep` / `find` 查 GameServer 日志全都能用**。SKILL.md 只在「永久改时间」一节演示了
`shift_days_sync` / `set_absolute_time_sync` / `disable_ntp_sync`，**查日志这个用法文档里没写过，极易漏掉**。

```python
import sys; sys.path.insert(0, r"C:\Users\linkang\.claude\skills\test-env-prepare-x3\scripts")
from jumpserver_client import run_on_host_sync
print(run_on_host_sync("x3-beta-qa-001-sv-x3a3", "grep -n 'Rank' /path/to/log | head -n 200"))
```

**已知主机只有 beta/QA 三台**：`x3-beta-qa-001-sv-x3a3`(10.22.64.80) / `-002-`(10.22.64.83) / `-003-`(10.22.64.82)。
⚠️ **`kadmin_api.py` 的 `BASE_URL = https://api-kadmin-beta.tap4fun.com` 只覆盖 beta，查不到线上服的 hostName**
——查线上机器名别在 kadmin 上浪费时间，只能从 JumpServer 菜单里找（`Opt>` 一般支持 `/关键字` 搜主机、`p` 列全部）或问运维。

**上生产的红线（自定，每次照做）**：只允许 `ls/cat/tail/head/grep/zgrep/zcat/find/date/df` 只读命令；
禁写改删重启 kill sudo；**尤其禁碰这个脚本自带的 `set_absolute_time_sync`/`disable_ntp_sync`（在生产上是事故）**；
单条命令一律加 `| head -n 200` 限流；每条上机命令记进报告可逐条复核。


## 🔧 判「这个改动能纯热更，还是必须出客户端包」——三条判据（2026-09-21 纪念卡85 实操固化）

被问「这个可以热更吗」时别拍脑袋，按序验三条，**三条全绿才是纯热更**：

| # | 查什么 | 怎么查 |
|---|---|---|
| 1 | 改动是不是**只动配置** | `git show --stat <commit>` / MR 的 changes——出现 `.cs` / `.prefab` / 新 `.png` 任一 = 要出包（.cs 还要分是不是 Hotfix 程序集） |
| 2 | 用到的 DK **已注册**吗 | `grep <DK名> client/Assets/Res/Config/DisplayKey/*.asset`（要同时有「列表段」和「key/objPath 段」两处）+ `grep <DK名> client/Assets/Editor/Config/tableResInfo.txt`（**没进这个白名单的 DK 运行时会显示成上一张图**） |
| 3 | 图/资源**已经在包里**吗 | 拿 objPath 去 `git cat-file -e origin/<线上分支>:client/<objPath>`——在远端分支上才算已随包下发；只在本地工作区 = 要出包 |

**最省事的一类**＝「把**已在用**的资源多引用几行配置」：本次 85 号卡首句 853101/853201 本来就配着
`DK_img_memorial_card_85_memory1/2`，只是第 2 句起被换成了黑图占位；修复只是把这两张图铺满剩下 11 行
⇒ 客户端侧零新增 ⇒ 纯配置热更。

**答完还要补两句给对方（否则会被当成"热更没生效"）**：
- 热更**不用重登**，但**当前已经打开的那个界面/对话不会变**——它在打开那一刻就把配置取走了，关掉重开才刷新。
- 热更任务成功 ≠ 该表生效：确认服务端日志有 `ReloadAllLoadedCfgByFilenames` **点名了你那张表**
  + `ReloadTable finished`。只推 bytes 不同步 `AllTableDataMd5.txt` 会被**静默跳过**
  （详见 [[reference_x3_local_server_truth]]）。
- 🔴**2026-10-08 复核：功能分支上 beta 仍不通**——Dockerfile/Dockerfile_debug 第 217/219 行 sed 仍用 `/` 分隔（09-14 的修法未合入）；且 Jenkins 队列里 `x3-serverbuild2` 三项分别挂了 7~12 万分钟（节点离线未恢复）。⇒ 功能分支测试直接走本地服+Unity，别再试 beta。


## beta 各服当前分支快照（2026-10-23 `deploy_beta.py --server N --query`）
210/220/230/310=dev · 320=qa · 500=master（501 Down）· 330=某 commit sha · 110/120=别人功能分支。⇒ 配置要上 beta 只能合进 dev/qa/master，再跑该服热更 workflow（210=1239）。快照会变，用前重查。

## 2026-10-23 再试节日分支上 beta（dev_festival_11 → 510/511）：仍不通
- Jenkins `x3-server_rebuild` / `x3-server_rebuild_qamaster` 从 07-20 / 07-13 起 **disabled**（触发回 409 not buildable）；`x3-server_local_rebuild` 最后一次 03-09；手里没有能建镜像的 job。
- `X3导配置` branch=dev_festival_11 **能跑**（#1158 SUCCESS，FLOW=new；排队+执行约 55 分钟）——但导配置不出镜像。
- `deploy_app(tag="dev_festival_11")` ⇒ `manifest for t4f.io/x3/gameserver:dev_festival_11 not found`（注意镜像名现在是 `gameserver` 不是 `gameserver-new`）。**拉镜像失败不会停掉原容器**：511 部署失败后仍 Run 在原分支，可放心试。
- ⇒ 节日/功能分支要上 beta，得找服务端/运维确认现在 dev/qa/master 的镜像是谁建的、能不能给该分支建一次；否则只能本地服。

## ✅ 推翻上一节「手里没有能建镜像的 job」：现役镜像产线 = 内网 kadmin workflow 1295（2026-10-24 实证）
- 内网 kadmin（`api-kadmin-inner.tap4fun.com`，access key 见 test-env-prepare-x3 SKILL）workflow **id=1295「Dockerfile-构建服务器镜像-Debug」**，产出 `t4f.io/x3/gameserver:<分支>` + `:<commit>`，单次约 5 分钟；dev/qa 每天几十次都靠它，功能分支（`dev_X3NEW-3694` 等）也常有人打。Release 版是 1345。
- 执行体（参数名照 x2-kadmin `build.py`，☠传 `type/sign` 会立刻失败「分支或Tag不存在」）：`POST /api/workflow-key/execute {"accessKey":..,"name":["<workflow名原文>"],"srcType":"branch","srcTarget":"<分支>","executeParams":"","executeImages":""}`。workflow 名是中文，先 `/api/workflow-key/query` 按 id 取原文再传。
- 查进度：`/api/workflow-key/history {"workflowId":1295,"page":1,"limit":10}`，看 `sign`=分支、`commitId`、`status`。
- ☠分支名带 `/`（feature/xxx、codex/xxx）必挂：Dockerfile sed 分隔符坑（见上文 09-14 节）或 `invalid reference format`。要打就用不带 `/` 的分支名。
- 打完 → beta kadmin `deploy_app(tag=<分支>)`。
- 实跑闭环（10-24）：`build_image.py --branch dev_festival_11` 约 5 分钟 SUCCESS → `deploy_beta.py --server 510 --tag dev_festival_11 --center no` 一次 Run。beta 现状：510/511=dev_festival_11（511 原为 dev_tavern_adventure_tryout_20260914），Center_65 未动。
- Editor 切 beta 登录（10-24）：`TFW.AppInfos.SaveTrickConfig("beta")`（=菜单 Framework/Account/FastLogin 窗口的「服务器环境」）→ 重进 Play 生效；切回本地服用 `"dev"`。☠共享 Unity，测完记得切回 dev。进 Play 会域重载，unity_bridge 断开几十秒属正常。
- Editor 切 beta 后「进不去/看着像还在 dev」（10-26）：先看 Editor 日志 `ConnectServer: serverId=` + `OnConnectServerAck:`——ack **8=ErrCodeServerNotFound**＝该账号默认角色所在服 beta 上没有（10-26 账号默认角色在 3010），**不是环境没切**（判据：日志 gateway2 host 含 `tgsbeta`、`AppInfos.EnvType=Beta`；`AppInfos.Env` 属性恒为 "dev" 是写死的默认值，别拿它判）。修法＝`GameApp.I.GetModule<LoginModule>().SwitchServerAsync(510, 0)`（=GM 面板「切服建号」），在目标服建新角色；10-26 在 510 建出 pid 16431。随后紧跟一次 ack 14 无害。


- ☠10-26 重打同名分支镜像后 `deploy_beta.py --tag dev_festival_11` 部署＝**仍跑旧镜像**（同 tag 不重新拉，510 日志 `reward not configured: oap_topup_39`）。build_image.py 产出的镜像同时带 commit-sha tag（成功行 `t4f.io/x3/gameserver:<40位sha>`）⇒ **重打后一律用 `--tag <40位sha>` 部署**才保证新镜像。判据：logcli 查该服新配置相关日志/行为，别只看 Status=Run。

- 10-26：模拟 beta 单服停机＝`kadmin_api.offline_app(name=['default_PlayService_<sid>'])`（几秒内 Down），恢复用 deploy_beta `--tag <40位sha>`。Unity Editor 已开 Enter Play Mode Options（不重载域）⇒ 切 beta/dev 除 `SaveTrickConfig` 还要反射调 `AppInfos.EnvType` 的 setter，否则进 Play 仍是旧环境。
