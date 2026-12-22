# -*- coding: utf-8 -*-
# 段3 / 贯穿 / 入口抢购 / 排序拍板。只留反馈时刻；装饰项不写。被 content.py 末尾 import。
def add(SECTIONS):
    SECTIONS.append(dict(id="seg3", title="段3 · 弹珠 阿迪娜（10-31 ~ 11-06）", sub="机台都在动；围着机台的「领取 / 榜 / 进度」没反馈",
        rows=[
            dict(act="弹弹乐 · 机台", ids="101042 · UIActvMarble", tags=["已在动"],
                 now="撞环粒子 + 飘字、落槽特效、任务图标获得、任务进度条渐涨、切福利关横幅。", plan="不加。", pri="不做"),
            dict(act="弹弹乐 · 任务梯领取 / 幸运环进度", ids="组 85114", tags=["可做"],
                 now="可领档只有红点；领完无过渡（:1735-1760）。幸运环进度常规刷新直接写 fillAmount（:1197）。",
                 plan="领取走通用件 ①②；幸运环每次发射后从旧值走到新值，到节点跳一下。", pri="P1"),
            dict(act="弹弹乐 · 至尊跨服榜 2032 / 本服榜 2033", ids="通用 ActvRank", tags=["可做"],
                 now="通用榜单零动效；这段的头部付费目标（1-20 至尊组件 / 1-3 月蚀猎装）。",
                 plan="只做一拍：打开榜单时「我的名次」行滑入；名次比上次高时飘「↑N」。改在通用 ActvRank 上，福箱榜 / 酒馆榜一起生效。", pri="P1"),
            dict(act="弹珠累充 / 每日豪礼 / 直购连锁 861 / 高级店 1722", ids="100650 · 103909 · UIChainPack · UIActvExchange", tags=["已有方案"],
                 now="同段1 同类界面。", plan="吃通用件 ① + 购买按钮 + 收到物品窗；兑换成功该格闪一下。", pri="共用"),
            dict(act="扭蛋机 · 机身", ids="101043 · UIActvCircusGacha", tags=["已在动"],
                 now="投币 → 扭蛋球物理晃动 → 机身晃动，可跳过。", plan="不加。", pri="不做"),
            dict(act="扭蛋机 · 结果揭晓", ids="UIActvRewardList", tags=["可做", "需拍板"],
                 now="机身晃完直接弹奖励列表（:629），没有「蛋打开」那一拍；用的是 UIActvRewardList 不是 UIItemReceive，礼包方案 P0 不会自动覆盖。",
                 plan="晃完掉出一颗蛋、蛋壳裂开 0.4s 再弹列表（用现有扭蛋球贴图缩放淡出，不要新美术）。加时长，要拍板。", pri="P1"),
            dict(act="庆功积分轨", ids="101044 · ScoreTrack", tags=["可做"],
                 now="可领节点有发光（已在动）；轨道填充瞬间设置（:167）。", plan="抽完回到页面轨道从旧值走到新值，经过的节点依次亮。", pri="P2"),
            dict(act="星光集结（跨服）", ids="108204 · UIActvBattlePassFund", tags=["可做"],
                 now="积分进度条收到事件直接写 Slider.value（:88-95）；全服人数条直接写 fillAmount（Pop.cs:96）；档位到达只开关 Reached。",
                 plan="积分条 tween + 数字滚动；全服人数到达里程碑时该行闪一下；档位到达时格子跳一下。周年复用内容 820002，下次复用也带上。", pri="P1"),
            dict(act="签到期2 / 每日礼包段3 / 许愿池第2次 / 抢购 B", ids="101411 / 103014 / 105016 / 101046", tags=["已有方案"],
                 now="和段1 同界面。", plan="签到已写；抢购 B 见入口一节；其余只吃共用件。", pri="共用"),
        ]))

    SECTIONS.append(dict(id="thru", title="贯穿 · 大富翁四期 + 预购", sub="四期共用同一套界面，改一次吃四期（10-19 ~ 11-06）",
        rows=[
            dict(act="大富翁 · 棋盘", ids="102811~102814 · UIActvVoyage", tags=["已在动"],
                 now="指针转、走格、落地粒子 + 奖励飞背包、珍珠贝进度条、跑马灯、纪念卡预览视频。", plan="不加。", pri="不做"),
            dict(act="大富翁 · 本期大奖 / 累计次数宝箱条", ids="UIBoxItem · mSliderSlider", tags=["可做"],
                 now="宝箱条只有红点 + 已领标记（UIBoxItem.cs:41-56）；累计次数进度条直接赋值（:837/851）。四期的头部目标。",
                 plan="每次掷骰后进度条走到新值，到宝箱节点时宝箱抖一下；领取走通用件 ②。", pri="P0"),
            dict(act="大富翁 · 罗盘累充 ×4 / 集市 ×4 / 拼图 ×4 / 通行证 ×4", ids="UIActvTaskTemplate · UIActvExchange · ActvPuzzle · UIActvBattlePassScore", tags=["已有方案"],
                 now="累充三按钮只 SetActive；集市零动效；拼图连弹窗；通行证已写。", plan="累充吃通用件 ①；集市兑换成功该格闪；拼图按第一周方案拍板；通行证已写。", pri="共用"),
            dict(act="航海 HUD（主城左侧入口组 172）", ids="UIGiftPack", tags=["可做"],
                 now="入口只有图标 + 倒计时 + 红点（UIGiftPack.cs:241-256）。",
                 plan="有可领 / 新一期开启时图标弹一下（一次，不常驻）。改在 UIGiftPack，所有节日 HUD 组入口一起生效。", pri="P1"),
            dict(act="纪念卡 · 翻面 / 私密揭示 / 获得新卡", ids="UIMemorialCard · ContentUnlockFeedback · UIMemorialCardNew", tags=["可做", "需拍板"],
                 now="正面 / 私密面切换直接换 sprite（ContentActions.cs:423-438）；私密揭示面板等 650ms 后硬切（UnlockFeedback.cs:189）；获得新卡无入场；升级特效和动态卡面已在动。",
                 plan="① 翻面 rotateY 0.4s；② 私密揭示：暗场 + 卡面从模糊到清晰再出面板（要拍板做多重）；③ 新卡入场缩放 + 一道扫光。四期纪念卡 + 周年共用。", pri="P0"),
            dict(act="预购连锁礼包", ids="106910 · UIActvPreorderPack · 10-19 开", tags=["可做"],
                 now="整界面零动效（代码 + prefab 计数全 0）。三个免费档按小时解锁（10-22 / 10-26 / 10-31），到点只是刷新。",
                 plan="到点解锁那一刻：锁碎开 + 卡片从暗到亮 + 领取按钮扫光。玩家按时间回来看，这一拍是预购唯一的回访反馈。", pri="P1"),
            dict(act="挚礼总累充 1 / 2 期 · 俱乐部互动 · 皮肤获得 CG", ids="100661 / 100660 · UIHeroClub · HeroSkinCGPlayer", tags=["已在动"],
                 now="飞币 + 进度条 + 淡入；互动视频 + 飞心 + 好感条；全屏 CG。",
                 plan="不加。俱乐部「耳语 / 亲昵」解锁那一拍（锁环裂开再进视频）可做，排 P2。", pri="P2"),
        ]))

    SECTIONS.append(dict(id="entry", title="节日入口 · 限时抢购", sub="每个玩家每天经过、整界面零反馈",
        rows=[
            dict(act="活动中心 / 节日页签", ids="UIActvMainPanel · UIActvMainSlotItem", tags=["可做"],
                 now="页签 = 亮 / 暗图 + 红点，没有「新活动」标记；切页签硬切。万圣 22 天页签增减十几次。",
                 plan="① 当天新开的页签进入时滑入一次；② 可领页签红点跳一下；③ 切页签内容横滑 0.25s。改一处 22 天 + 以后所有节日都吃。", pri="P0"),
            dict(act="限时抢购 A（10-24）/ B（10-31）", ids="101045 / 101046 · UIActvFlashSale", tags=["可做", "需拍板"],
                 now="整界面零动效：倒计时归零只 RefreshView；售罄 = 换字 + SetGray；库存纯文本；购买后 BoxAnim 空壳（:322-328 TODO 阶段3）。",
                 plan="① 开卖一刻货架格子从左到右依次翻出价格按钮；② 库存减少数字跳、售罄盖章砸下；③ 购买后开箱：补 0.6s 还是不要，要拍板，A 场 10-24 前定。", pri="P1"),
        ]))

    SECTIONS.append(dict(id="plan", title="排序与拍板",
        lede="先把签到 + 通行证那笔已写未推的代码推上去，再按下面顺序。全部客户端改动不动配置。",
        rows=[
            dict(act="0 · 已写未推", ids="feature/hw-motion-signin-bp-20261015", tags=["已有方案"], now="在本地分支。", plan="实机验 → push → MR 到 dev_festival。", pri="先做"),
            dict(act="1 · 两个通用件 + 页签", ids="UIActvTaskTemplate 打勾收起 · UIBtnClaim · UIActvMainPanel", tags=["可做"], now="覆盖累充 ×8、所有领取按钮、22 天全部页签。", plan="各 ≈0.5~1d，低风险。", pri="P0"),
            dict(act="2 · 大富翁线", ids="宝箱条 · 纪念卡 · HUD", tags=["可做"], now="四期 19 天，10-19 开。", plan="宝箱条 0.5d、纪念卡 1.5d、HUD 0.3d。", pri="P0/P1"),
            dict(act="3 · 段3 开场", ids="抢购 · 预购解锁 · 弹弹乐榜 + 幸运环 · 扭蛋揭晓 · 星光集结进度", tags=["可做"], now="10-24 抢购 A；10-31 弹珠段。", plan="抢购 1d、预购 0.5d、弹弹乐 0.8d、扭蛋 0.8d、星光 0.5d。", pri="P1"),
            dict(act="4 · 俱乐部解锁一拍 / 庆功积分轨", ids="", tags=["可做"], now="频次低。", plan="≈0.8d。", pri="P2"),
        ],
        note="<b>要你定的（5 项）</b><br>① 连续领取（拼图）要不要改成飘字不弹窗？（第一周遗留）<br>② 限时抢购购买后的开箱动画：10-24 前补，还是确认不要？<br>③ 扭蛋机结果加「蛋壳裂开」一拍（+0.4s），还是保持直接弹列表？<br>④ 纪念卡私密揭示：做「暗场 + 模糊到清晰」，还是只做翻面？<br>⑤ 顺序：先做第 1、2 项，行不行？<br><br><b>没核到的</b>：prefab 上挂的自动播放动画没查（扭蛋 / 弹弹乐 prefab 里的 DOTweenAnimation）；关卡 BP 没录屏；万圣之约 IsOn=0 不在范围。"))
