# X3 节日封包前机检 — AO 10072513 @ 13ace2338531e06381e4cfdf2938fa686ab9dc56

**BLOCK 7 · WARN 8 · OK 20**

读取基准：origin/feature/xmas-cannon-nikke-df-20261212 -> 13ace2338531e06381e4cfdf2938fa686ab9dc56；配置及Server代码均来自该tip，iGame仅GET。
本次范围：GroupId=，共 **1** 个活动

| ID | 备注 | 活动名 | Type | IsOn | TC | Group |
|---|---|---|---|---|---|---|
| 10072513 |  | 圣诞炮击 | 513 | 0 | 0 |  |

| | 检查项 | 结论 |
|---|---|---|
| 🔴 | AO-02 MailID 兜底 | MailID 为空（未领奖励会被服务端静默吞掉）：10072513 |
| 🔴 | BUG-01 历史单未转成检查 | 141 条 A/B 级历史单在复查项/清单/机检里都没有：逐条判「换个活动会不会再犯」，会就按 bug_library_by_type.md §3 写复查项或加机检，再重跑。双倍券折扣券 X3NEW-4075 [B] 【双倍券礼包】优惠券被未完成订单占用时切购其他礼包报通用 Invalid par；双倍券折扣券 X3NEW-4078 [A] 【黑五双倍券礼包】金砖不足时无法现金直购或进入快捷网页支付；外显皮肤头衔 X3NEW-1116 [B] 【线上问题】付费购买「糖杖小红帽·弗莱彻」皮肤礼包，皮肤(Item_530300；外显皮肤头衔 X3NEW-1183 [B] 【集卡册】大收藏家头像框奖励无法获得；外显皮肤头衔 X3NEW-1353 [B] 【首充自选礼包】英雄皮肤获取途径位置的礼包与首充自选第3挡礼包购买需要互斥；外显皮肤头衔 X3NEW-1374 [A] 【线上问题】IAP支付模块-iOS玩家Pack19084($39.99刹那丰收)；外显皮肤头衔 X3NEW-1530 [B] 英雄本体+皮肤打包礼包：解锁时未主动弹出礼包界面，仅显示HUD；外显皮肤头衔 X3NEW-1531 [B] 英雄本体+皮肤打包礼包：点击礼包界面中的英雄或皮肤图片未弹出皮肤详情；外显皮肤头衔 X3NEW-1533 [B] 英雄本体+皮肤打包礼包：礼包内奖励道具排版样式需对齐海妖界面排版；外显皮肤头衔 X3NEW-1534 [B] 英雄本体+皮肤打包礼包：副标题硬编码中文，应从本地化配置表动态读取；外显皮肤头衔 X3NEW-1535 [B] 英雄本体+皮肤打包礼包：后续档位购买按钮未置灰，应按顺序解锁；外显皮肤头衔 X3NEW-1688 [B] 【英雄酒馆】换上皮肤后，拼图游戏玩不了了；外显皮肤头衔 X3NEW-1690 [B] 【玩家信息】玩家信息界面(UIPlayerInfo)角色形象不显示——有Spin；外显皮肤头衔 X3NEW-1706 [B] 【女仆俱乐部】部分英雄穿戴皮肤后，交互报错；外显皮肤头衔 X3NEW-1736 [B] 皮肤礼包购买界面文本单词重叠显示异常 |
| 🔴 | I18N-01 活动名/描述 key | Text 表里没有：TXT_ActvOnline_ActvName_10072513 |
| 🔴 | PAY-F00 数据未核 | iGame分页不完整/重复页，拒绝按最近300条报缺单 |
| 🔴 | SKIN-01 皮肤展示 SBS 非空 | 可获得但 DK_Video 与 DK_Spine 都空（预览只有静态图）：<br>103005 圣夜猎红·弗莱彻（道具 5303005）<br>DK_Video 未注册或文件缺：<br>102803 圣夜星辰·维奥莱特 → DK_video_102803<br>103407 圣夜兔影·霍普金斯 → DK_video_103407<br>100890 无价之约·克里斯塔尔 → DK_video_100890<br>101190 初酿之誓·哈珀 → DK_video_101190<br>104790 海誓山盟·艾琳娜 → DK_video_104790<br>100490 海誓山盟·鲁比 → DK_video_100490<br>101403 翡翠大学士·柳柳 → DK_video_101403<br>104005 猎魔女侯·爱莉希雅 → DK_video_104005<br>104290 海誓山盟·夜玫瑰 → DK_video_104290<br>104390 海誓山盟·凌霜 → DK_video_104390<br>101690 海誓山盟·艾丽丝 → DK_video_101690<br>103690 海誓山盟·哈妮 → DK_video_103690<br>102890 海誓山盟·维奥莱特 → DK_video_102890<br>100990 海誓山盟·琥珀 → DK_video_100990<br>101706 霜银·赛米拉 → DK_video_samira_skin06_entrance_sbs<br>101708 圣夜绯骑·赛米拉·至尊 → DK_video_samira_skin08_entrance_sbs<br>101709 曜夜猎王·赛米拉·至尊 → DK_video_samira_skin09_entrance_sbs<br>101710 霜银·赛米拉（酒红蔷薇） → DK_video_samira_skin10_entrance_sbs<br>104305 金绣旗袍·凌霜（圣夜松翠） → DK_video_frost_skin05_entrance_sbs<br>103003 糖杖小红帽·弗莱彻（霜夜雪莓） → DK_video_fletcher_skin03_entrance_sbs<br>103004 糖杖小红帽·弗莱彻（曜夜甜心） → DK_video_fletcher_skin04_entrance_sbs<br>104010 冬日公主·爱莉希雅（冰蓝银霜） → DK_video_elysia_skin10_entrance_sbs<br>101790 微醺密约·赛米拉 → DK_video_101790<br>101090 银夜之契·莎拉 → DK_video_101090<br>101490 海誓山盟·柳柳 → DK_video_101490<br>101390 海誓山盟·斯特拉 → DK_video_101390<br>104705 皇家狩猎女王·艾琳娜 → DK_video_104705<br>102990 海誓山盟·奥黛丽 → DK_video_102990<br>100690 海誓山盟·茉莉 → DK_video_100690<br>102103 金缎礼匠·贝拉 → DK_video_102103<br>101404 极光灵鹿·柳柳 → DK_video_liuliu_skin05_entrance_sbs |
| 🔴 | TITLE-02 铭牌三图 DK_np_* | 210 孤光所向 缺 DK_np_210,DK_np_210_other,DK_np_210_map<br>342 并肩入林 缺 DK_np_342,DK_np_342_other,DK_np_342_map<br>327 海誓之约·鲁比 缺 DK_np_327,DK_np_327_other,DK_np_327_map<br>343 夜色玫瑰 缺 DK_np_343,DK_np_343_other,DK_np_343_map<br>344 收势之后 缺 DK_np_344,DK_np_344_other,DK_np_344_map<br>345 海誓之约·哈珀 缺 DK_np_345,DK_np_345_other,DK_np_345_map<br>346 海誓之约·克里斯塔尔 缺 DK_np_346,DK_np_346_other,DK_np_346_map<br>347 炉火长明 缺 DK_np_347,DK_np_347_other,DK_np_347_map<br>348 最好的那颗 缺 DK_np_348,DK_np_348_other,DK_np_348_map<br>349 并肩听钟 缺 DK_np_349,DK_np_349_other,DK_np_349_map<br>350 把名字刻进去 缺 DK_np_350,DK_np_350_other,DK_np_350_map<br>358 狂猎·璀璨冠 缺 DK_np_358,DK_np_358_other,DK_np_358_map<br>359 狂猎·黄金冠 缺 DK_np_359,DK_np_359_other,DK_np_359_map<br>351 狂猎·白银冠 缺 DK_np_351,DK_np_351_other,DK_np_351_map<br>352 永冬·璀璨冠 缺 DK_np_352,DK_np_352_other,DK_np_352_map<br>353 永冬·黄金冠 缺 DK_np_353,DK_np_353_other,DK_np_353_map<br>354 永冬·白银冠 缺 DK_np_354,DK_np_354_other,DK_np_354_map<br>334 圣夜鉴藏家 缺 DK_np_334,DK_np_334_other,DK_np_334_map<br>355 圣诞工坊主 缺 DK_np_355,DK_np_355_other,DK_np_355_map<br>356 金铃巧匠 缺 DK_np_356,DK_np_356_other,DK_np_356_map<br>357 雪花工匠 缺 DK_np_357,DK_np_357_other,DK_np_357_map<br>360 海誓之约·赛米拉 缺 DK_np_360,DK_np_360_other,DK_np_360_map<br>361 海誓之约·莎拉 缺 DK_np_361,DK_np_361_other,DK_np_361_map<br>362 海誓之约·柳柳 缺 DK_np_362,DK_np_362_other,DK_np_362_map<br>363 这一回，先抱我 缺 DK_np_363,DK_np_363_other,DK_np_363_map<br>365 把喜欢说给你 缺 DK_np_365,DK_np_365_other,DK_np_365_map<br>366 这一缕香，留给你 缺 DK_np_366,DK_np_366_other,DK_np_366_map<br>364 星海·璀璨冠 缺 DK_np_364,DK_np_364_other,DK_np_364_map |
| 🔴 | TITLE-04 铭牌道具文案 | 铭牌道具名/描述写成「头衔」：<br>82080 孤光所向<br>82081 海誓之约·赛米拉<br>82082 海誓之约·莎拉<br>82083 海誓之约·柳柳<br>82084 这一回，先抱我<br>82085 把喜欢说给你<br>82086 这一缕香，留给你 |
| 🟡 | AO-01 IsOn=1 | IsOn≠1 ⇒ 整行不导出。确认是有意下架；☠ 63 类「配好暂不上架」靠删 PackTypeInfo 行，IsOn=0 拦不住商城入口：10072513 |
| 🟡 | AO-03 合服屏蔽 | shield 为空（现行政策=节日活动一律 1；历史上被错误改动冲空过三次）：10072513 |
| 🟡 | AO-09 需单独提 iGame 单 | TC 空且无绑定行 ⇒ **必须逐个出现在提单清单里**，漏一个该活动就不开：10072513 |
| 🟡 | CODE-01 上期活动ID硬编码 | 未提供 --client 或 --prev-id，跳过（换皮必查） |
| 🟡 | ENTRY-01 入口链路 | MainEntrance 与 Calendar 都空 ⇒ 入口不走 AO 这两个字段，确认它走哪条链路（商城 PackType / 宿主界面 / 自有面板），真机点一次：10072513 |
| 🟡 | PACK-02 付费包全集 | 没圈到任何包（白名单和 ChainPack 都空？） |
| 🟡 | PAY-B04 上期对比未核 | 未传--prev-group，缺上期同玩法对比；不据此报完全覆盖 |
| 🟡 | TITLE-03 NameplateDeco 登记 | sMapBorder/sNodeExpand 未登记（走默认外扩，装饰可能被压/裁）：210,342,327,343,344,345,346,347,348,349,350,358,359,351,352,353,354,334,355,356,357,360,361,362,363,365,366,364 |
| ✅ | AO-04 顶部展示道具 c33 | 组内取值一致：（全空） |
| ✅ | AO-05 道具回收 c44 冲突 | 无「同源道具、不同转换目标」的冲突 |
| ✅ | AO-06 规则文本独占 | RuleTips 未与组外活动共用（通用规则 1017/15007 已豁免） |
| ✅ | AO-07 入口排序 | Priority 无重复 |
| ✅ | AO-08 活动图标 复用 | 无复用 |
| ✅ | AO-08 活动背景 复用 | 无复用 |
| ✅ | ATLAS-01 图集分页族一致 | 各分页族收录与文件夹一致 |
| ✅ | BG-01 活动背景尺寸同类一致 | 本期背景与同类往期一致 |
| ✅ | BIND-01 绑定意图 vs 实际 | 无「备注称绑定但实际没绑」的活动 |
| ✅ | BP-01 BP 档位行 id=组×100+等级 | 1988 行全部满足 id==组×100+等级 |
| ✅ | BP-02 BpFund 档位行 id=组×100+等级 | 160 行全部满足 id==组×100+等级 |
| ✅ | ENTRY-02 HUD 入口有图标 | 有 HUD 入口的都配了图标 |
| ✅ | ENTRY-03 日历背景 | 上日历的都配了背景 |
| ✅ | EX-01 兑换 SKU 排序 | 本节日无 ActvExchange 行（或 ContentID 未识别） |
| ✅ | I18N-02 逐语言完整 | 命中的 key 16 语无空列 |
| ✅ | PACK-01 阶梯礼包商城入口 | 本节日无 ActvType=63 活动 |
| ✅ | PAY-E00 读取基准 | 全部配置及Server代码读取固定commit 13ace2338531e06381e4cfdf2938fa686ab9dc56；不读取工作区作为存在性依据 |
| ✅ | PRICE-01 价格档位存在 | 0 个包的价格档位全部有效 |
| ✅ | PRICE-02 既不卖钱也不卖钻 | 付费包都有价 |
| ✅ | TITLE-01 Category 只许 1/2 | 全部为 1/2 |