---
name: project_x3_festival_cardbook
description: X3节日集卡册（CardBook搬P2）10-26用户拉回11月，主题=感恩节+黑金黑五；先出数值v1、美术先行、补节日入口
metadata:
  type: project
---
X3 节日集卡册 10-19 搭过黑五骨架（册1081002），用户随后定「等圣诞再做，先留底」，骨架已在 feature/blackfriday-202611 revert（fb04a7feaed），仓里无节日册行。
入口 = `KB\产出-数值设计\X3_节日集卡册搬运\README_留底.md`（系统机制+大收藏家数据结论+效果判断）。

**Why:** 用户质疑「无用投放还是有效果、多少效果理不清」——数据只证明不赚钱（付费0.8%/P2 T3），对登录/参与/付费的拉动没有因果证据；签到+补缺包是纯福利成本。
**How to apply:** 圣诞开工先让用户定定位（纯福利 vs 节日玩法引流），再投美术；别再按「先试试做」直接铺配置和 66 张美术。相关 `KB\产出-数值设计\X3_11月黑五节日\_决策记录_按模块.md`。


**10-26 更新**：用户「11月多加一个单子，节日集卡册，先做一版数值，美术可以先行，只用补节日入口和美术」+「11月用感恩节+黑金黑五为主题」⇒ 圣诞改回 11 月（df11）。⚠️节日界面入口仍需客户端代码（现只在玩家信息界面），待核有无零代码跳转方案；需新开 Jira（≠3759 大富翁纪念卡）。
- 10-26 用户定：**卡包要卖**（推翻 v0.1「不卖卡包、纯胶水」）；先拆解功能预期，不急着配/出图。
- 10-26 更正：重复卡有出路＝集卡商店 Shop 1601「收藏贸易中心」(币230007)；节日包可纯配置上架(ShowType=3+Timecycle，1204先例)；230007常驻/节日共用→要限购。CardGallaryStore表=X2遗留没人引用。
- 10-26 用户定：节日册要**做新界面**（现有集卡册界面「不太像人，转化低的可怕」），不再是「复用界面+补入口按钮」⇒ 开发量从客户端 1.5~2 天升级为新界面开发+UI美术，11月排期要重估。
- 10-26 用户定：册奖（核心奖励）=装饰物；付费目标=主要消耗钻石+付费玩家约$30~40（1.5~2万钻）。钻石卡包可纯配置上架（ShopItemCfg ConsumeItem=1002 有先例）。
- 10-26 用户定：组奖/册奖照大收藏家（826100~826115 / 825253），养成线（永生玫瑰/金币）换成英雄美酒7001+养成线自选箱（先例4302/9201004/8501003）。⚠️大收藏家奖励含大量钻石（册奖2万），与「消耗钻石」目标冲突，待定。
- 10-26 按用户给的花园世界联动卡册攻略视频(BV1KaMP6jEDd)重构=v0.2 `03_重构_参考花园世界联动卡册_20261026.md`：免费毕业3件装饰物+付费全册至尊装饰物；5渠道。B站视频下载：yt-dlp报412，走 api.bilibili.com view+playurl(platform=html5) 直链+faster-whisper转写可行。
- 10-26 用户定现金付费内容=集卡册付费BP+每日礼包+冲刺限购（三件）；钻石层=钻石商店+自选卡+累计消耗钻石送包；钻石连锁卡包不做。⚠️BP若按集卡星数推进需服务端新事件。
- 10-26 定价：集卡册付费BP $1.99+$9.99（定位做低）；每日礼包 $0.99/$1.99/$2.99；冲刺限购待定。
- 10-26 冲刺限购定 $9.99，卖贵的高价值包。
- 10-26 集卡册BP按开卡包档位推进：积分BP(ActvType22)+ActvScoreTask 任务类型440 ItemUsedTypeTotalCount(参数=卡包道具ID)，每种包配一条不同分值，纯配置；⚠️待实测开包是否触发440。BP包装要换成集卡册主题(建议做进新界面的进度回馈弹窗)。
- 10-26 代码核实：开卡包走 ReduceItemByID→TriggerUsedItem，仅 Item.IsCount=1 才投440；☠常驻卡包230000~005 IsCount为空⇒节日卡包必须填IsCount=1。用户定：节日集卡册独立一套新包装，整套照花园世界。
- 10-26 用户「先开始做包装和界面」：界面产出目录 `KB\产出-交互原型\X3_节日集卡册界面_20261026\`（_目录说明.md 为入口），主界面效果图第一轮 gemini/gpt 两版生成中（x3-media task 20261026-164037-3977 / 164038-7222）。
- 10-26 逐帧拆解竞品=04_竞品界面细节拆解_20261026.md；订正：竞品卡包商店主要是现金直购（元宝是附赠），钻石商店前提要重定；奖励呈现=格子汇总处画宝箱、详情页才展开道具、装饰物组书角画装饰物。GRFal 10-26 16:40 起不通，两张主界面效果图未出。

- 10-26晚用户定:卡包商店=现金直购附赠钻石(钻石商店作废);每日礼包=P2三合一 $0.99/1.99/2.99+一键全买(X3现成=UIRechargeDailyPack BuyAll,现役绑英雄待核);主界面布局v2已出(_refs\主界面_拼装布局_v2.png)
- 10-26 20:05 组详情页/福利卡包页布局草图v1已出(_refs\);主界面效果图v2 gemini+gpt已派(task 20261026-200501-5a1c/200502-9e3b);⏳星星=回收币230007换皮,常驻货币节日结束清不清待数值v1定
- 10-26晚 用户嫌AI效果图不像X3→改直接写代码:UICardBookFestival(.cs+Auto+prefab,克隆UICardBookEntrance)已在Unity实机跑通截图(KB _目录说明末节);文件暂为C:-project未跟踪新文件,提交前搬功能分支;占位:每日礼包/进度回馈=敬请期待,商店→161,福利→回收页
- 10-27 包装v2实机截图已出(照圣诞卡册先例用X3原图AI改主题13张+大奖展示台GrandShowcase);分支feature/festival-cardbook-ui-20261027稀疏worktree C:p-wt-cardbook 文件已同步未提交;DK未注册;主仓留预览用未跟踪文件待清
- 10-27 包装迭代到v12(KB _目录说明 逐版记录):去书页融进黑金大厅背景/标题牌/统一黑金宝箱/X3字体样式(BetterOutline+Gradient2,源=UIActvLoginChoice txt_title)/背景去底部水果;分支worktree C:p-wt-cardbook 未提交
- 10-27 用户定:钻石商店恢复=每日限购钻石买卡包(ShopCfg刷新1=每日,纯配置);BP要跟集卡结合+可视化集卡进度→提案「收藏里程碑」(BP进度=已集不同卡数,并进顶部册进度条),☠服务端无「首得新卡」事件需补~1天,待用户拍板。详见KB 03_重构 第十节
- 10-27 用户定:BP=独立界面+加集卡包装(提案「鉴赏家之路」:54卡缩略墙+双轨+头衔,待选)
- 10-27 用户定:BP积分=新卡+开包双来源(重点在包装);包装成「鉴赏值」,开包走440纯配置,新卡需服务端补事件~1天
- 10-27 用户认可「鉴赏家之路」包装,要做出路感:竖屏S形路感恩大道→黑金长廊,头衔拱门+头像标记;参考UIActvHeroUpRoute.prefab(待开看)。详KB 03第十节
- 10-27 用户改:BP积分=今日任务+本周任务(活跃向),规则进二级界面;开包界面联动鉴赏值图标+获取表现。☠现役积分BP任务表无日/周重置字段⇒需开发。详KB 03第十节第7条
- 10-27 用户定:BP普通档/高级档以鉴赏家身份包装(提案:访客/鉴赏家证/黑金鉴赏家证,蜡封证书购买弹窗+头像换装),见KB 03第十节顶部
- 10-27 鉴赏家之路效果图v1(gpt,风格锚v16)=KB\产出-交互原型\X3_节日集卡册界面_20261026\鉴赏家之路_效果图\鉴赏家之路_效果图_v1.png;只定包装方向,落地仍UI agent拼
- 10-27 用户看v1:不要拱门/路OK/两侧改道具ICON容器/卡册融合不够→v2(路穿6组场景+卡牌路面)生成中
- 10-27 新增开启卡包界面 UICardPackFestival(仪式展台光芒旋转+卡包浮动,开包走SetLastUsedCardPackCfgID+ReqUseItem);主界面有卡包才出右下「开启卡包xN」;已同步worktree未提交
- 10-27 v2两张(v2=奖励对挂路上9节点;alt1=奖励对挂在6组展框下=每组一站)。☠都画了南瓜:根源是v16『秋收集市』组卡本身有南瓜,AI照抄⇒v16组卡也要UI agent改
- 10-27 用户提6章节逐个收集;☠解锁只在册级(OpenReq),组无锁;卡包=静态掉落表⇒章节限池要么每章一套包要么开发。三档方案待选,见KB 03第十节第8条
- 🔒10-27 用户定核心目标:70~80%玩家全收集;前4章好集满白拿,后2章难、买BP更好集满;章节解锁=该章拿到≥1张卡(纯展示)。☠历史大收藏家仅20%全齐⇒必须确定性补缺(自选卡/星星)
- 10-27 用户改:集卡册只做一个BP付费,按中R舒适区选价。实测中R舒适区$4.99~19.99(渗透73~80%),$29.99断崖;$9.99中R80%/小R47%,$19.99中R73%/小R33%。见KB X3_节日集卡册搬运\中R价位舒适区_20261027\README.md
- 🔒10-27 用户定:付费只做一个BP单档$19.99;两档BP/每日礼包/冲刺限购/现金卡包商店全砍;钻石商店保留
- 🔒10-27 用户再改:BP$19.99要带权益;保留每日礼包/冲刺限购;现金卡包→钻石买卡包。权益纯配置路径=Pack.Privilege挂Privilege type2解锁专属商店(+0价每日领包)+购买即送;☠type6双倍BP奖励无代码实现
- 🔒10-27 用户定:BP权益=①每日礼包一键全买额外折扣②冲刺限购额外赠送③钻石买卡包打折(③纯配置,①②需「持有权益→替代礼包ID」小开发);全收集分母=开过卡包的玩家
- 10-27 用户同意BP权益④专属兑换商店(type2解锁,钻石卡包折扣也放这里)
- 10-27 商店用原有1601,部分兑换项需权益;加BP专享「每天1钻买1包」。☠商品级没有按权益隐藏的条件(ExpressTyp无privilege)⇒零开发走type2解锁独立专享小商店+界面合并成分区
- 10-27 用户定:数值要跟日期投放结合;免费玩家必须天天花不少钻石买卡包才能集齐。实测活跃非R日获钻中位8.7k/日耗6.2k/余额66k(见中R价位舒适区_20261027\README.md第二节)。⚠️集卡册进包时间:段1封包10-28已来不及
- 10-27 用户:先做可交互网页原型(不碰Unity);奖励物品直接挂路上,得=实体/未得=半透明;先过结构→结构稿 KB 鉴赏家之路_原型\界面结构_v1_20261027.md(待确认12档/章节牌同屏/购买入口)
- 🔒10-27 用户改BP=鉴赏家手册:每张新卡=1级=免费奖+付费奖,重复不算,可跨级领;免费奖=现成FirstGotRewards+GetCardFirstRewardReq纯配置,付费奖需开发;鉴赏值/日周任务可能不再需要(待确认)
- 10-27 用户定:去掉鉴赏值/日周任务;X3叫藏品不叫卡;手册=书页一页一套。网页原型v1+截图=KB 鉴赏家之路_原型\鉴赏家手册_原型_v1.html(build_handbook.py重建)
- 10-27 用户定:手册每章拆「普通手册/黑金手册」两页签,黑金页整页换黑金皮;手册=集卡册主界面的二级页(组详情),藏品奖+集齐奖都在这领。原型v2截图 _v2_shot(-black).png
- 🔒10-27 用户拍板手册v2『直接干』:保留黑金集齐奖;主界面点组→直接进手册对应章(替换原组详情)。UI交接单=KB 鉴赏家之路_原型\给UI_鉴赏家手册_交接单_20261027.md
- ☠10-27 X3卡包包装=「宝箱+卡牌」(开口宝箱里插卡牌+金币+光,档位靠卡牌颜色/宝箱材质区分,现役pack_230003~5),不是箔袋卡包;做节日卡包图先看v0.1美术目录 KB/产出-本地化与美术/X3/黑五集卡册_20261019/_参考原件/pack_23000x
- 2026-10-27 ☠用户再纠正：节日卡包=「宝箱」+里面开出「藏品」(蓝/紫/橙品质色，照现役碧波/紫辉/鎏金宝箱 Item 230000-230002 命名)；节日版**不放卡牌、不喊星级**，同一节日宝箱靠光色+宝石品质递进；带卡版已移 美术_包装v1/_废弃_卡牌宝箱。命名先查 Item 表同系统现役叫法再出图。
- 10-27 晚:数值v1草案由子代理出(KB 数值v1_草案_20261027\,网页说明=数值v1_说明.html,8个待拍板);鉴赏家手册Unity实装进行中:主仓新增未跟踪 UICardBookHandbook.cs/Auto_UICardBookHandbook.cs(Identifier 1793020003),prefab未建;入口改UICardBookFestival.cs点组回调(linkang-50同意由我改并告知行号);☠UI文件 using 要带 GameCommon.Endow+Logic,且 EventTriggerType 要写 TFW. 前缀(与UnityEngine.EventSystems冲突)
- 10-27 晚:手册Unity v1已落主仓未跟踪:UICardBookHandbook.cs+Auto(1793020003)+UICardBookHandbook.prefab(execute_code从UICardPackFestival.prefab复制改造,脚本思路=复制当底+克隆现成文字/按钮节点);UICardBookFestival.cs 247行后加6行点组→手册;编译0错;待Play截图(和linkang-50排队)。☠execute_code里Object要写UnityEngine.Object,DeleteAsset被安全检查拦
- 10-27 手册Unity v1实机截图已出(KB 鉴赏家之路_原型\手册_Unity实机_v1*.png);☠Play中截UI要用ScreenCapture.CaptureScreenshot(manage_camera只截到3D);打开界面用execute_code反射WndMgr.Show<T>
- 10-27 用户改星级3★~6★(蓝紫橙红,新增6★红):数值重跑=草案第十一节(第5章2/4/2/1,第6章0/3/4/2;黑金包4★50/5★35/6★15;加权73.7%);服务端DropCardByQuality不限1~5,6★能掉;客户端兼容由linkang-50列改动面
- 10-27 手册Unity第二轮完成(截图 _v2_{普通,黑金,证书,专享});☠Unity里 GetComponent<T>() ?? Add 不能用(假null),要显式 if==null;调试覆盖 UICardBookHandbook.DebugOwned/DebugBpOwned(#if UNITY_EDITOR)
- 10-27 手册v3:书页签+图鉴格(素材 KB 鉴赏家之路_原型\art\,gpt绿幕+chroma_cut,导入CardBookFestival/hb_*);实底UI件绿幕抠图用chroma_cut.py须用户Python(不能 -I,numpy在用户site)
- 2026-10-28 集卡册星级扩到3~6星(蓝紫橙红,6星=节日新增)：服务端按Star分桶不用改；客户端ECardStar加Red+MiniGameCardItem.ShowStarNode(超出节点显示最高档)+PlayHighStarFx(5/6星光效)，改动在主仓预览未进分支未提交；54卡面+宝箱v6出完(KB 美术_卡面v1/美术_包装v1)；待用户定：红留声机撞紫留声机、光效是否只限节日册。宝箱=箱体材质+内容同时按品质递进(用户两轮纠正)。
- 10-27 用户要「藏品↔奖励一一对应、集到即解锁」:出4个结构方向图 A封蜡信封/B金线连锁/C翻牌/D展柜钥匙(KB 鉴赏家之路_原型\结构方向\,各带_alt1),待用户选
- 10-27 用户:背景要像一本书、我们是其中一页(贴页)→出 E皮革精装/F贴页相册 各2版(KB 结构方向\),待选
- 10-27 用户选背景=E皮革精装书(F贴页否);嫌章节页签选中效果(方框)脱离→要改;出无UI书本底板 hb_book_warm/black
- 10-27 手册v5:皮革精装书背景(hb_book_warm/black 1080x1440)+章节选中改放大提亮不套框;已告知linkang-50:手册文件别进它的df11提交、入口6行先注释;节日卡册配置未写(等用户拍数值v1)
- 10-27 用户:书页页眉「第N章」小字去掉(prefab Head/ChapterNo 已隐藏,章名下移到主题图右侧居中),截图下轮
- 2026-10-28 ✅节日集卡册客户端已直推 dev_festival_11 @16af70f1f54（界面+6星兼容+光效+68 DK）；⏳配置待数值会话写（DK名 DK_img_card_v2_festival_c{章}_{序}/pack_festival_t1~3/theme_festival_*）；手册入口在分支里注释着，8d 定稿后恢复。
- 10-27 晚 linkang-50 已推 df11 @16af70f1f54(节日主界面/开卡包/6★兼容/卡面/DK),手册文件未带;df11 里 UICardBookFestival.cs 248~253 行(点组→手册)已注释带TODO,手册定稿提交时去注释;主仓本地那份入口仍开。DK 命名:DK_img_card_v2_festival_c{1-6}_{1-9}/pack_festival_t1~t3/theme_festival_{feast,market,hearth,bfmarket,bftreasure,bfnight}/festival_emblem,header,cover,frame_warm,frame_blackgold;☠第6章第8张(6★)=黄金竖琴(非留声机),写卡名注意
- 10-27 手册v7:去一键领取(点任一可领=整章全领 ClaimChapter);页眉去5/9;章名加横幅 hb_title_banner;底部商店按钮去掉换卡册活动入口(每日礼包/钻石卡包/冲刺限购/收藏贸易,占位);BP购买按钮移进书页下方解锁条(Auto路径改 Content/Page/Gate/BtnBp)
- 10-27 手册v8:去『已鉴赏N件』;解锁黑金手册合并成书页下方一个按钮『♛解锁黑金手册 $19.99』;点击后=照船长通行证(UIActvGuildRegattaPassShop)格式的权益页:横幅标题+副标题+4条权益+黑金奖励预览4格(占位 加速32/技能书13/美酒11/自选箱4)+补领提示+付费按钮
- 10-27 用户:书页下方按钮只写『♛ 解锁黑金手册』不放价格(价格只在权益页付费按钮上)
- 10-27 手册v9:权益页文字缩字不超框;黑金奖励预览改用通用道具格 Public/UIItemTemplate.prefab(ItemUnitView.Refresh(id,num),缩0.7手动排位)
- 10-27 手册v11:黑金版横幅 hb_title_banner_black(黑金页章名+鉴赏证标题);书加长填满底部空档。用户:配置先开干,数值先用草案、明天细调;配置由 linkang-50 写(Book/Group/54卡/卡包/Reward/商店),我不碰tsv,手册界面继续我做
- 🔒10-27 用户:**没有黑金集齐奖**(BP=每件藏品黑金奖+权益;章集齐奖只有普通的)。手册黑金页不显示页脚;已告知 linkang-50 配置别配。用户也说"直接开干"=别停下来问,UI 细节自己判断改
- 2026-10-28 配置v1已合df11 MR!4484(脚本 build_festival_cardbook_v1.py)；jolt 触发报任务不存在:excel(待查)；明天细调星星回收/分天上架/装饰物/i18n；剩余界面=每日礼包页/冲刺弹窗/BP购买弹窗(待与8d分工)。
- 10-28 用户:外层缩小别贴边(Page 0.9,章节页签0.78,活动栏0.9)、标题横幅缩小(Head 0.82)、奖励ICON放大(84框/74图标/数量32号);☠AI书本贴图四角是黑底,缩小后露黑框→只清边缘30~40px内近黑像素,别flood fill(会吃掉深色书脊/黑金页)
- 10-28 用户:奖励呼吸缩放只给『可领未领』,已领/未集到/未购锁定一律静止原大小(RefreshSlot 每次先 DOKill+复位)
- 10-28 linkang-50 做节日专属星星:册表加 RecycleCoin 列,节日册 1081002 回收给「金秋鉴赏星」230015(不再 230007);新增 CardRecycleCoin.GetItemId(cardCfgID);首得星星、星星换自选都改 230015;手册 StarCoinItemId 已改 230015
- 10-28 手册买后状态v14:黑金页底部变『♛黑金鉴赏家·权益生效中』(点开回看权益,按钮宽640);已集黑金奖去锁可领(呼吸+光),点任一=整章领(原型本地 BlackClaimed 记已领,TODO服务端);权益页盖『已授予』章(居中替换购买按钮);购买=盖章动画1.2s后关证书切黑金页
- 10-28 手册v15:翻页箭头换金色黑漆皇冠款 hb_arrow(左边用 Y轴旋转180 镜像——负scale会被 ButtonScale 复位);已领奖励缩 0.82+打勾
- 10-28 用户:买后不要『权益生效中』按钮,黑金页底部仅未购时显示解锁按钮
- 10-28 节日集卡册主界面没有游戏内入口(玩家信息→集卡册开的是常驻 UICardBookEntrance);加了编辑器调试菜单 X3/集卡册调试/打开节日集卡册主界面|打开鉴赏家手册(Assets/Editor/CardBookHandbookDebug/,未跟踪,正式入口做好后删)
- 2026-10-28 用户改：宝箱=4品质「感恩鉴赏宝箱」(蓝3★/紫3-4/橙3-5/红3-6，概率参考P2)；每日礼包0.99/2.99/4.99+一键4.99(通行证2.99)只卖蓝紫橙；⏳卡包钻石价偏高待查玩家钻石存量+奖励后再定；详见数值v1草案第十二节。配置的宝箱结构还没改。
- 10-28 实跑验证:节日主界面点『酒馆物语』组→正确进手册第2章(入口通);本地配置还没有 230015(金秋鉴赏星)道具⇒普通奖图标空,等 linkang-50 配置导入;本地册仍是常驻 1081001(16组144件)
- 10-28 用户要现场看实机:进 Play+代码打开 UICardBookFestival,PowerShell SetForegroundWindow 把 Unity 窗口调到前台;Unity 已告知 linkang-62/50 在用
- 10-28 用户:奖励一律实心不半透(没集到也看清奖励),已领=打勾+压暗(不缩小);奖励缩到70框/60图标收进格内;翻页箭头 ±470 scale0.6 防窄屏裁切;230015 未导入时普通奖借 230007 图标
- 🔒10-28 用户定:**冲刺限购先不做**(配置/权益/底部入口都去掉);先做好**每日礼包 + 黑金鉴赏证权益**;数值按草案OK;每日礼包要做完。手册权益页已删冲刺那条(剩3条)、底部活动去掉冲刺。现役 DailyPack=按充值档单组+绑英雄,节日每日礼包倾向独立 Pack(三档每日限购1+一键全买Pack,鉴赏家价需「持有权益换礼包」小开发),已问 linkang-50 配置/Pack ID
- 🔒10-28 (经 linkang-50 转达用户当日口径,覆盖草案):每日礼包三档 $0.99/$2.99/$4.99,一键全买 $4.99、鉴赏家 $2.99;只卖蓝/紫/橙「感恩鉴赏宝箱」230012/230013/230016(红 230017,MR!4540已合),建议内容 0.99=蓝6+紫1 / 2.99=蓝10+紫4+橙1 / 4.99=蓝15+紫7+橙2;鉴赏证权益=一键全买$2.99+钻石买宝箱5折+可买红5000钻×3,不送头像框。分工:配置全归 linkang-50(ChainPack 组合+UICombinationPack 逻辑,鉴赏家价需持有权益换礼包小开发),我只做手册界面接 ID
- 10-28 书背景加高(1100x1420,y-70)填掉书和底部活动栏之间的空档
- 10-28 用户嫌奖励区太小(『好难受』):改结构=图鉴格(176x236)下方独立奖励栏 RewardBar(黑金卷轴 hb_title_banner_black 236x80),图标 60/框 66/数量 32号金字;格 290x298;页脚/解锁按钮挪到 -505
- 10-28 付费口径给 linkang-50:活动106113(ActvType63)+ChainPack920每日礼包;三档2081001~003,一键全买2081004/鉴赏家价2081005;黑金鉴赏证2081006 $19.99→权益120(type2按ID分组)→专享商店1602;已买判定=PrivilegeMeta.CheckPrivilege(120);黑金格奖励读卡表新列 BpFirstGotRewards(待服务端)
- 10-28 用户:每章页面改『2列×3行可见、上下滑动看全9件』(GridViewport+ScrollRect+RectMask2D,Grid 2列 cell 420x294);删左右翻页箭头,点章节页签有翻页动效即可
- 10-28 用户:一屏『两排半、漏半个』提示可滑→Grid 2列 cell 420x354(图鉴格210x282、奖励栏300x96、奖励框80/图标72/数量36号),viewport 884 高露出第3排上半
- 10-28 奖励栏加高:cell 420x384,RewardBar 310x124,奖励框92/图标84/数量38号
- 10-28 用户:图鉴格收窄(170x260,藏品0.44)、奖励图标缩小不贴边(框60/图标52/数量32,y-146 居中在卷轴黑底内)
- 10-28 用户:收集↔奖励看不出对应→每格加暗金底托 CellBg(festival_tab_dark 310x372)把图鉴格+奖励栏包成一组;奖励栏贴紧图鉴格底边;栏内加『鉴赏获得 ▶』文字+箭头再接奖励(GainHint/GainArrow)
- 10-28 linkang-50 配置已建(MR!4559 待审):每日礼包活动106113/ChainPack920=[5,2081004]/三档2081001~003/一键全买2081004/鉴赏家价2081005;BP 2081006→Privilege120(type2,1602,21d);专享商店1602(并入组161):蓝40/紫200(日2)/橙1000(日1)/红5000(期3)钻;卡表新列 BpFirstGotRewards(客户端字段待它补)。⚠️它转述用户新口径:普通手册只留特殊格(仅11232809有FirstGotRewards)、黑金手册只有3格有BpFirstGotRewards,其余0;鉴赏星只来自重复回收——与「每件藏品=免费奖+付费奖」冲突,待用户本人确认
- 10-28 用户选方案2『吊牌』:藏品框底边垂金绳(Rope 5x48)+小金扣(Hook)+奖励吊牌(92框/80图标),数量写进图标右下角;隐藏 RewardBar/GainArrow/CellBg;行距 36
- 10-28 用户:标题下加副标题『收集鉴赏物品，获取丰厚奖励』(复用 Header/TxtCollected,代码常量 TxtSubtitle,待编译);吊牌底框 hb_tag_warm/black 生成中(chroma_cut 200x240)
- 10-28 页面『炸了』根因:Grid 包进 GridViewport 后 Auto 绑定路径没改(m_GoGrid=null,RefreshPage NRE),已改路径;☠改节点层级必须同步 Auto 绑定路径(运行中实例改结构时引用还在,重开才炸)。用户:顶部改成活动标准格式=左上角 标题/时间胶囊/描述(从 UIRechargeDailyPack Root/Top 复制 Title/Time/Desc 到 Content/ActvTop),旧标题牌+副标题隐藏;倒计时读 GetCardBookLeftTime(常驻册无结束时间→胶囊隐藏)
- 10-28 『???』不居中=全角问号字形偏左→改半角 "? ? ?"(代码常量待编译,运行实例已改);道具吊牌放大 112框/100图标/数量28号,行距50
- 10-28 用户:有可领奖励时自动跳到该格→RefreshPage 后 ScrollToSlot(第一个可领格,否则回顶部),实测模拟第8件已集→自动滚到『破旧探险靴』;文本居中(名字/时间/按钮/章名 MiddleCenter)
- 10-28 用户:没集到也显示藏品名(不用 ? ? ?),只靠藏品图半透明+名字浅色区分
- 10-28 顶部加活动标准上边栏 TopSp(从 UIRechargeDailyPack 复制,写『节日集卡册』);标题+时间胶囊同一行(时间 x380),描述在下;时间胶囊常显,册无结束时间显示『进行中』;藏品名 y-39 在标签条上下居中
- 10-28 吊牌底框 hb_tag_warm(暖色羊皮纸金边+顶部挂环,chroma_cut 后还要去掉挂环孔里的封闭绿幕)套在奖励外(Reward/Tag 150x180),图标进吊牌窗口、数量进吊牌底条;黑金页暂用同图压暗(黑金版 GRFal 生成卡死35min+未出,PIL 改色效果差已弃,待重出);行距110
- 10-28 v36: 用户要求去掉吊牌底部×N条、数量写进图标右下角; 吊牌图改无底条版(hb_tag_warm 200x208, 原版留KB art/hb_tag_warm.png, 新版 hb_tag_warm_nostrip.png); 网格改一排3个(cell 280x420 spacing 20/12, 9件=3行)
- 10-28 v37: 黑金页吊牌改专图 hb_tag_black(暖吊牌金框保留、羊皮纸内区按几何掩码换深炭色; PIL 自做,不走GRFal), prefab Reward 下加 TagBlack 子节点, 代码按页切 Tag/TagBlack(去掉旧的压暗tint); 吊牌140x146, 图标82, 锁(Seal)挪进图标右上角
- 10-28 v42: 用户定「主界面与手册=两个独立界面，底栏页签互切」；两边底栏统一用主界面 Buttons 样式(festival_tab_light/dark, 每格164x200): 集卡册|鉴赏家手册|每日礼包|卡包商店(手册=钻石卡包)|福利卡包(手册=收藏贸易)；切换=Show对方+Hide自己(不叠层)。主界面的页签由我改(linkang-50 授权)。接口约定: 每日礼包=linkang-50 做 UICardBookDailyPack(Data.BookId)；商店统一开 UIShop group161(1601/1602)，调用方式待 linkang-50 给。手册头部改成万圣拼图同款(标题→时间→描述三行)。
- 10-28 坑: 新增 UI 窗口类(含 Actv 入口面板)必须带 [GameCommon.Identifier(唯一号)]+UIDescribe，漏了=游戏启动 Boot 阶段直接抛 'type UI.Xxx has no IdentifierAttribute'，整个 Play 进不去(登录页弹「重启游戏/修复游戏」)；排查=Editor.log 搜 'Boot Exception'
- 10-28 v53: 商店接口定稿=收藏贸易开 UIShop 组161(1601,含原价钻石卡包)；钻石卡包=持Privilege120开组163(1602鉴赏家专享 红5000x3/橙1000x1/紫200x2/蓝40x2)否则161。☠161是UIItemShop无页签,SelectedShopTypeID切不到1602,所以专享单独成组163。手册 BpOwned 改为 PrivilegeMeta.CheckPrivilege(120)(保留原型 m_BpOwned 盖章兜底)。每日礼包=linkang-50 的 UICardBookDailyPack(Data.BookId)，三档独立+持权益一键全购2081005。顶条: 两界面 label 改 Stack|FullScreen 才收走UIMain顶条(见 AIDocs/common-rules/top-resource.md §十一)。
- 10-28 提 df11 MR 待用户确认: 我出一个MR=主界面3文件(主仓版)+手册全套+新图(.meta)，从 !4589 合后的 df11 拉；☠不得带 Display/Path_CardCollectionV2.asset 和 linkang-50 从 df11 git restore 到工作区的 69 张集卡册图(仅本地显示用)；提交前删 DebugMenu + DebugOwned/DebugBpOwned(需用户确认清单)。Page 缩放 0.9 来源不明(非 linkang-50)，代码已改为复位到 prefab 原始缩放。
- 10-28 MR 进度: 手册已本地 commit cd60436a210 于 worktree C:/x3p-wt-handbook 分支 feature/festival-cardbook-handbook-df11(基于 !4589 源分支，未推)。待: ①!4589 合 ②linkang-50 重做回收币 MR(原 !4502)合 → rebase 到 df11 + 带主界面3文件(主仓版) → push 开 MR。主界面 cs 依赖 RecycleCoin/RecycleCoinItemId(只在回收币MR里)。BP 购买按钮目前只弹「即将开放」，黑金奖励领取仍是客户端假领(BlackClaimed，服务端协议未做)。
- 10-28 ☠发现: 服务端 ShopCardGalleryMeta.OnGetCardFirstRewardReq 是X2遗留空壳(永远回 ErrCodeCardFirstRewardGot)，普通首得奖励也领不到；客户端 Card.canReward 原样下发恒 false。方案(我做): proto Card 加 firstRewardGot/bpRewardGot 持久化 + 新协议按章批量领 GetCardGroupItemRewardReq{CategoryID,Black}，黑金校验 Privilege120，奖励读 FirstGotRewards/BpFirstGotRewards；手册只在有奖励配置的格子挂吊牌(对齐配置「只有特殊格有奖」)。codegen= server: make g (dotnet run Tools/ProtogenCli)。BP购买(2081006)请 linkang-50 做。
- 10-28 ☠用户定: 藏品领奖不准改proto(整包不接受)，必须热更。落地=复用 GetCardFirstRewardReq(CardCfgID>0普通/<0黑金)，服务端 OnGetCardFirstRewardReq 由空壳改为真发奖+黑金校验Privilege120；已领记录=ShopCardGalleryData.itemRewardGot/bpItemRewardGot(HashSet,bson整包下行，GameMainLogic是HybridCLR热更程序集故可热更)；增量=Ack.placeholder回填卡号；新错误码1054022(缺i18n)。教训: 用户说「太SB了走整包」=嫌整包SB，不是让走整包——歧义句先确认再动手(白跑一次codegen已回滚)。
- 10-28 发布口径: 客户端 CSShared/CSSharedHotfix 都在 GameMainLogic(HybridCLR 热更程序集) → DataModel 加字段客户端走 DLC 热更不需整包；服务端 CSShared/Game 经 junction 编进 GameServer 主程序(非 Hotfix)，CSShared/Common(CfgProtos/ErrCode/SysOpReason)也在主程序 → 服务端必须停服整编重启(本来节日配置字段 BpFirstGotRewards 就要求)。整包只由 proto/MESSAGE_VERSION 触发。
- 10-28 ✅MR !4600 (feature/festival-cardbook-handbook-df11 → dev_festival_11, can_be_merged): 手册+主界面页签互切+藏品领奖(复用首得协议)。commits 00a6352f950 + 189c8dcd69d，worktree C:/x3p-wt-handbook(sparse)。发布=服务端停服更新+客户端DLC。待: ErrCode 1054022 i18n；本地 i18n 包旧导致章节名空/旧卡名(非bug)。
- 10-29 MR !4621 手册本地化(23个 Text_FestivalAlbum_Hb* key 16语种 + prefab languageKey + 代码 LocalizationMgr)；worktree C:/x3p-wt-hb-i18n。☠ i18n 行格式: LocalLanguage=key\t中文+8个\t；Text__Text=key\tAI\t\t+16语种(cn en sp fr id de kr zh ru ua jp it pl po tr th)无尾tab。prefab languageKey 会覆盖 text，带符号(♛)的文案改由代码拼。
- 10-29 ☠商店问题: 1601/1602 ShopCfg.RefreshType=3(每月刷新)→节日道具限购按月算(设计是每日:紫3/橙1/自选1/钻石紫2橙1；红整期)，且11-01月切会中途重置；节日道具混进常驻1601(大收藏家回收币卡包)。鉴赏星价格本地显示成钻石图标=230015 DK(DK_img_card_v2_festival_star_coin)本地未注册(df11已注册)+UIItemShopUnit 复用格子 SetImageWithDisplayKey失败留旧图。用户问专享商店能否并入藏品商店。
- 10-29 MR !4642 节日藏品兑换商店: 组163=ShopType9双页签(1603节日藏品兑换 ShowType2活动106113开期解锁/每日刷新 + 1602鉴赏家专享 ShowType3 Privilege120)，1601节日行挪1603，红宝箱FixedCapacity整期；ActvOnline106113.ShopID=163；服务端ShopMeta Unlock/LockShopGroup 跳过 ShowType=Privilege 货架(否则活动整组解锁会把特权货架对所有人放开)。☠商品级RefreshType覆写货架级；FixedCapacity=永不刷新。手册跳转在!4621(163+SelectedShopTypeID 1603/1602)。
- 10-29 实测 v70 通过: 手册改名/多语言/防超框、商店163双页签每日刷新、开卡包品质名+背光+去光晕新图。☠商店改名要同步 TXT_<表>_<字段>_<ID> 行(TXT_ShopGroupCfg_GroupName_163 / TXT_ShopCfg_ShopName_1603)，否则界面显示旧名/空；同中文的多个字段合并成「key1|key2」一行。MR: !4621(i18n,已从df11重建单提交) !4642(商店,已rebase) !4643(宝箱图) 均 can_be_merged 待合。

## 代码事实：X3 没有「集齐→重置→再领一轮」（11-19 核，同事超哥提起）
- 页奖 `OnGetCardCategoryReq`（`server\GameServer.Hotfix\PlayerMeta\ShopCardGallery\ShopCardGalleryMeta.Msg.cs:57`，校验 :187 Counter>0 即已领）、整本奖 `OnGetCardBookRewardReq`（:101/:218）都只领一次、不扣卡不清进度；:54/:333 注释「x2 RewardsFollow（多次领奖）已屏蔽」。
- `CardGallaryGroup.RewardsFollow` 列在但全 0、代码不读；客户端 `UICardBook.cs:132-134` 同样注释掉。现有卡册仅 1081001 常驻 / 1081002 节日册（=ActvOnline 106113 黑五鉴藏册）。
- 要做＝新开发：配置（开关/轮次上限/每轮奖，可复用 RewardsFollow）+ 服务端清 allCards 或 categoryRewards/cardBooks 并记轮次 + 客户端轮次显示。
- 竞品「集齐后」调研（11-19 Codex B）：`KB\产出-数值设计\X3_节日集卡册搬运\竞品集齐后机制调研_20261119.md`——唯一「集齐→清空→递增轮奖」先例=Monopoly GO Prestige（非SLG）；7 家 SLG 未证实（Last War 是赛季重置、SS 普/金/钻三层、WOS/Kingshot 永久保留、P&S 藏品升级）。建议 X3 限轮续册（最多2轮=建议待拍），需新开发。
- 🔒11-20 用户定：集卡册**续册做 3 轮**（含首轮）；开发由 Codex B 在 feature/cardbook-prestige-20261120（基于 df c9f29fb577bb），方案=`KB\产出-数值设计\X3_节日集卡册搬运\续册开发方案_20261120.md`。待拍：每轮递增幅度/只开节日册/上线节日/多余卡处理。
- 🔒11-20 用户定：续册**直接上黑五**现役册 1081002（AO106113），必须兼容线上存档与老客户端；df+master 双 MR，先 DLC 后开服务端开关。
- 🔒11-20 12:0x 用户拍续册2/3轮：两轮奖励一样不递增（leader按2R落：酒4/信物2/蓝64/紫26/橙18/加速4h+自选券4）；续轮整本奖=新增一个家具，不发铭牌（13:5x 用户改：新家具这轮也不做，续轮整本奖只发资源）；多余卡/券保留。手册入口：用户定「海域藏品→原界面(1081001主书架→UICardBook)」才对，窗01a1f6bb改UIPlayerInfo:421+Entrance:450。
- 🔒11-20 17:4x 用户定：海域藏品入口会把本地选册改成当前看的册（卡包入口/红点跟随）——保持现状，不修。
