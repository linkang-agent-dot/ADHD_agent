# -*- coding: utf-8 -*-
REF = "https://demo.tap4fun.com/x3-pack-motion_16aa/"
S = {"order": ["signin", "daily", "box", "boxpack", "leichong", "wish", "tavern", "p1puzzle", "p1pass"], "acts": {}}

S["head"] = """
<header class="wrap top">
<h1>万圣第一周 · 活动动效方案</h1>
<p class="lede">把 10-16 上线的万圣第一周 13 个活动，按《礼包动效方案》同一套做法过一遍：只改动效和光，不改玩法、价格和排期，只用游戏里已有的贴图和文本。左边是实机录屏，右边是在同一帧实机画面上给原有元素加动效。</p>
</header>
<nav class="toc"><div class="wrap">
<a href="#share">先吃礼包方案</a><a href="#signin">签到</a><a href="#daily">每日礼包</a><a href="#box">福箱</a><a href="#boxpack">福箱礼包</a><a href="#leichong">万圣累充</a><a href="#wish">许愿池</a><a href="#tavern">酒馆</a><a href="#p1puzzle">拼图</a><a href="#p1pass">巡游通行证</a><a href="#textonly">只写规则的</a><a href="#bugs">录屏顺带发现</a><a href="#plan">排期与拍板</a>
<span class="sp"></span><button id="replayAll">全部重播</button><button id="slow">慢放 0.25×</button>
</div></nav>
<div class="wrap">
<div class="rules">
<div class="rule"><b>跟礼包方案同一套规则</b><span>共用零件一起改；只用现成贴图和文本；不拖慢、可跳过；已经在动的不再加</span></div>
<div class="rule"><b>先吃共用零件</b><span>购买按钮、收到物品窗、道具格子，礼包方案改完这 13 个活动自动跟着变</span></div>
<div class="rule"><b>再补活动专属</b><span>每个界面只动一两样「玩家最该看的东西」：今天的格子、主奖、刚领的那一行</span></div>
<div class="rule"><b>第一周来不及就第二周</b><span>都是客户端改动，不动配置；赶不上 10-16 的进下一次热更</span></div>
</div>
<div class="src"><b>素材来源</b>：现版 = 2026-10-13~14 本地服 3080 Unity Play 实机录屏（KB「万圣全活动录屏_20261013」，配置 = dev_festival）。新版 = 在同一张实机帧上，把格子、按钮、行原位抠出来再加动效，停住的那一帧就是实机画面。点任意一组手机可以让这一组从头同步重播。代码现状 = origin/dev_festival 只读核对。参考：<a href=\"""" + REF + """\">礼包动效方案</a>。</div>

<section class="blk" id="share" style="border-top:0;margin-top:6px">
<div class="bh"><h2>先吃礼包方案：这 13 个活动哪些自动跟着变</h2></div>
<p style="font-size:14px;color:var(--mute);margin:6px 0">礼包方案里的四项都改在共用零件上。下表是第一周各活动用到哪个零件，改完就自动生效，不用单独排期。</p>
<div class="tw"><table>
<tr><th>礼包方案的项</th><th>共用零件（代码）</th><th>第一周哪些活动吃到</th></tr>
<tr><td>P1 购买按钮呼吸 + 扫光</td><td><code>UIBtnPurchase</code></td><td>福箱礼包窗、福箱/巡游通行证购买窗、每日礼包、限时抢购 A、门头拜访礼包（5 个）</td></tr>
<tr><td>P0 收到物品：标题砸下、格子回弹、金紫光</td><td><code>UIItemReceive</code></td><td>全部 13 个都会弹它（福箱「开启所有」、大富翁、通行证一键领取、累充、每日礼包……）</td></tr>
<tr><td>道具格子 B：礼包页扫光 / 收到物品外发光</td><td><code>ItemUnitView.showQualityEffect</code>（现在这批界面全是关的）</td><td>开关只在礼包界面和收到物品窗打开；活动页本身不变</td></tr>
<tr><td>P2 买完打勾 → 收起 → 补位</td><td>各列表自己的刷新</td><td>本页把它推广到「领取列表」：万圣累充、罗盘累充、酒馆阶段奖（见下）</td></tr>
</table></div>
</section>
</div>
"""

A = S["acts"]
A["signin"] = dict(title="签到 · 期1", ids="AO 101410 · UIActvResignLogin", clip="signin", demo="signin",
    tags=[("先做", "")],
    facts=[("现状（实录）", "点领取后，今天这格只是多出一个绿勾，第 7 天的大奖条（不给糖就捣蛋表情）全程静止。"),
           ("方案", "领取瞬间今天这格亮一下，绿勾从大到小砸下来；第 7 天大奖条每 3 秒一道扫光，提醒「连签 7 天有表情」。"),
           ("边界", "勾用格子「已领取」状态自带的贴图。挂在 <code>UIActvResignLoginItem</code> 的领取回调（<code>OnBtnBtnClaimTrigger</code>）后播；期2（弹珠段）同一个界面，一起生效。")])
A["daily"] = dict(title="每日礼包 · 段1", ids="AO 103012 · UIActvSchedulePack", clip="daily", demo="daily",
    facts=[("现状（实录）", "神龛里的主奖（钥匙 ×100）静止；买完直接弹收到物品。进度条已经有填充动画。"),
           ("方案", "主奖轻轻上下浮动 + 背后一圈金光呼吸，每 3 秒扫一道光。购买按钮跟礼包方案 P1 一起变。"),
           ("边界", "只动神龛里的那一格；进度条现有的 <code>DOFillAmount</code> 不动。第 2~5 天锁着的页签不加东西。")])
A["box"] = dict(title="福箱 · 夜玫瑰", ids="AO 101041 · UIActvCrafting", clip="box", demo="box",
    more=[("boxfx", "开箱光效换色示意（需拍板）")],
    tags=[("光效颜色需拍板", "ask")],
    facts=[("现状（实录 + 代码）", "开箱有完整动画：箱子 + 立绘 + 道具飞进背包，这部分不加。底部「额外奖励」进度条开完箱后数字直接变，看不出离下一个奖还差多少。"),
           ("方案 ①：进度条走一格", "开箱结束、道具飞完之后，进度条从旧值长到新值，到达的节点跳一下，计数 0→1 滚动。挂在 <code>OnCraftingFinish</code> 之后。"),
           ("方案 ②：开箱光效颜色（需拍板）", "录屏里那团绿火不是素材出错：光效颜色按这次抽到的最高奖励品质写死（<code>ActivityConst.GetActivityCraftingEffect</code>：1 绿 / 2 蓝 / 3 紫 / 4 橙）。福箱的常见奖励（祝福银币、5 分钟加速）是 1 级，所以普通抽大多是绿火，压在红黑主题上很跳。<br>选项：a) 不动，保留品质语义；b) 只把 1~2 级换成主题色（要新增「按活动配光效」的一列，紫/橙保留）。右边第三台是同一帧调色示意，不是成品。")])
A["boxpack"] = dict(title="福箱礼包（活动豪礼）", ids="礼包链 716 · UIChainPack", clip="boxpack", demo="boxpack",
    facts=[("现状（实录 + 代码）", "领完免费档、关掉收到物品窗回来，列表已经变了：代码在刷新时<b>瞬间跳到</b>第一个还能买的档（<code>UIChainPack.cs:179</code> <code>ScrollToCell(index, 0)</code>），领过的那行打上「售罄」留在原位但被滚出视野。玩家看不到发生了什么。"),
           ("方案", "关掉收到物品窗回来时：领过的那行先在原位打勾、压暗，再收起，下面的档补上来（约 1 秒）。实现上就是把瞬间跳改成带时长的滚动，再加打勾，不改顺序。"),
           ("边界", "跟礼包方案 P2 同一时机问题：要等收到物品窗真正关闭后再播。付费档的按钮是 <code>UIBtnPurchase</code>，跟 P1 一起变。")])
A["leichong"] = dict(title="万圣累充（钥匙）", ids="AO 100614 · UIActvTaskTemplate（带 103907 每日豪礼）", clip="leichong", demo="leichong",
    tags=[("连续领取需拍板", "ask")],
    facts=[("现状（实录 + 代码）", "逐档点领取，每点一次弹一次收到物品窗，录屏里连点 5 档弹了 5 次。领过的档被排到列表最底部（<code>UIHelper.CompareSubActivityData</code>：可领 → 进行中 → 已领），一下就不见了——这才是礼包方案 P2 说的「买满沉底」。"),
           ("方案", "领过的那一行原位打勾 → 压暗 → 收起 → 下面补位，最终顺序跟现在一样。"),
           ("要拍板", "连续领取时收到物品窗要不要合并（比如同一界面 2 秒内连领只弹一次，或改成道具飞进背包 + 飘字）。这一条改的是交互，不只是动效，所以单独拍。罗盘累充（大富翁带出的 100646）是同一个界面，一起生效。")])
A["wish"] = dict(title="许愿池 · 第1次", ids="AO 105016 · UIActvWishingPool", clip="wish", demo="wish",
    facts=[("现状（实录）", "跑马灯本来就在动；奖池六个泡泡和许愿按钮静止。"),
           ("方案", "六个泡泡错开节拍上下轻浮（3 秒一周期），许愿按钮呼吸 + 扫光。"),
           ("边界", "泡泡用错峰延迟，避免整池同步抖动；跑马灯已经在动的不再加。许愿结果的现有表现不动。")])
A["tavern"] = dict(title="最佳酒馆", ids="AO 10071707 · UIActvKingRoad", clip="tavern", demo="tavern",
    facts=[("现状（实录）", "阶段奖列表三个「领取」按钮一样静止，当前阶段的页签没有强调。"),
           ("方案", "可领的领取按钮错开呼吸；当前阶段页签轻轻发光。领完的那行按万圣累充同一套打勾收起。"),
           ("边界", "英雄 Spine 本来就在动，不加。只动「可领」状态的按钮，未达成的不动。")])
A["p1puzzle"] = dict(title="巡游拼图（大富翁 P1 带出）", ids="AO 101837（随 102811 自动开）", clip="p1puzzle", demo="p1puzzle",
    tags=[("需拍板", "ask")],
    facts=[("现状（实录）", "每点亮一格拼图就弹一次收到物品窗（录屏里连续弹了 20 多次），每次都要点确认。"),
           ("方案（需拍板）", "点亮的格子闪一下，奖励用飘字「罗盘 +2」从格子上飘走，不弹窗；拼图全部点亮的大奖仍然弹收到物品窗。"),
           ("边界", "这条改的是领取反馈方式，不只是动效。拼图界面的弹窗路径这次没逐行核代码，落地前要先查。")])
A["p1pass"] = dict(title="巡游通行证 P1", ids="AO 102263 · UIActvBattlePassScore", clip="p1pass", demo="p1pass",
    facts=[("现状（实录）", "进页面时经验条直接显示当前值；可领的格子已经有黄色高亮，一键领取按钮静止。"),
           ("方案", "进页时经验条从 0 长到当前值；「一键领取」在有可领奖励时呼吸 + 扫光。"),
           ("边界", "可领格子已有高亮，不再加。福箱通行证 102262 是同一个界面，一起生效；购买窗的按钮跟礼包方案 P1 一起变。")])

S["tail"] = """
<section class="blk" id="textonly">
<div class="bh"><h2>只写规则、不做演示的</h2></div>
<div class="tw"><table>
<tr><th>活动</th><th>为什么不演示</th><th>规则</th></tr>
<tr><td>限时抢购 A（101045，10-24~25）</td><td>录屏时还没开卖，只录到「即将开卖」</td><td>开卖那一刻，货架格子从左到右依次翻成价格按钮。另外：代码里购买后的开箱动画 <code>BoxAnim</code> 还是空壳（<code>UIActvFlashSale.cs:322</code> 标着 TODO 阶段3），10-24 开卖前要定：补上，或者确认不要。</td></tr>
<tr><td>门头拜访礼包（105608，10-20 起）</td><td>没有实录</td><td>购买按钮跟礼包方案 P1；可领时现有的 <code>mGoCanReceiveEffect</code> 保留，不再加。</td></tr>
<tr><td>珍宝集市（101352）</td><td>动效价值低</td><td>兑换成功时该格闪一下、「剩余次数」数字跳一下；不加常驻动效。</td></tr>
<tr><td>挚礼 · 节日总累充（100661）</td><td>已经在动</td><td>这个界面是这批里动效最全的（飞币、进度条、换图淡入），不再加。</td></tr>
<tr><td>大富翁 P1 棋盘（102811）</td><td>已经在动</td><td>掷骰、走格、道具飞入、进度条都有，不再加；只吃 P0 收到物品。</td></tr>
<tr><td>福箱通行证（102262）</td><td>同巡游通行证</td><td>跟上面巡游通行证同一个界面，一起生效。</td></tr>
</table></div>
</section>

<section class="blk" id="bugs">
<div class="bh"><h2>录屏顺带发现（不是动效，但玩家看得见）</h2><span class="pp ask">建议单独提单</span></div>
<div class="pair">{{IMG:boxpack_after}}
<div class="facts" style="flex:1;min-width:260px">
<div class="fact"><h4>收到物品窗：提示字压在标题上</h4>买礼包后「购买成功」「获得 2500 点 VIP 点数」两行飘字，正好叠在「收到物品！」大标题上，字压字。礼包方案 P0 改标题砸下时要一起处理：飘字等标题落定后再出，或者挪到标题上方。</div>
<div class="fact"><h4>福箱通行证购买窗从主城弹出</h4>录屏里点福箱通行证，是先回到主城再弹「至尊通行证」购买窗，离开了万圣活动页。需要确认是不是预期的入口。</div>
<div class="fact"><h4>连续领取弹窗过多</h4>拼图连弹 20 多次、累充逐档各弹一次——见上面拼图、万圣累充两节的「需拍板」。</div>
</div></div>
</section>

<section class="blk" id="plan">
<div class="bh"><h2>排期与拍板</h2></div>
<p style="font-size:14px;color:var(--mute);margin:6px 0">按「改一处覆盖多少 × 玩家多久碰到一次 × 风险」排。都是客户端改动，第一周已经上线的界面走热更。每一步：网页原型 → 你挑 → 落 Unity → Play 录屏对比 → MR → QA。</p>
<div class="tw"><table>
<tr><th>顺序</th><th>项</th><th>改哪里</th><th>覆盖</th><th>风险</th></tr>
<tr><td>0</td><td>礼包方案 P1 / P0 / 道具格子 B</td><td>共用零件（按礼包方案排期）</td><td>13 个活动全部</td><td>见礼包方案</td></tr>
<tr><td>1</td><td>领取列表打勾收起</td><td>万圣累充 / 罗盘累充（同一界面）、酒馆阶段奖、福箱礼包窗（瞬间跳改平滑滚动）</td><td>4 个界面</td><td>低</td></tr>
<tr><td>2</td><td>签到勾砸下 + 第 7 天扫光</td><td><code>UIActvResignLoginItem</code></td><td>签到期1、期2</td><td>低</td></tr>
<tr><td>3</td><td>主奖浮动 / 呼吸</td><td>每日礼包神龛、许愿池泡泡、通行证一键领取、酒馆领取按钮</td><td>5 个界面</td><td>低</td></tr>
<tr><td>4</td><td>福箱进度条走一格</td><td><code>UIActvCrafting.OnCraftingFinish</code> 之后</td><td>福箱（第二周弹珠段的福箱同一界面）</td><td>中（要等飞道具播完）</td></tr>
<tr><td>5</td><td>拼图 / 累充连续领取不弹窗</td><td>领取反馈方式</td><td>拼图 4 期、累充</td><td>中（改交互，需拍板）</td></tr>
</table></div>
<div class="facts">
<div class="fact"><h4>还需要你定的</h4>① 福箱开箱光效：保留品质绿火，还是 1~2 级换主题色？<br>② 连续领取（拼图、累充）要不要合并弹窗、改成飘字？<br>③ 限时抢购购买后的开箱动画（现在是空壳）：10-24 开卖前补，还是不要？<br>④ 顺序：先做第 1、2 项（低风险、都在第一周界面里），行不行？</div>
<div class="fact"><h4>没核到的</h4>拼图界面的弹窗路径没逐行核代码；门头拜访礼包没有实录；限时抢购只录到「即将开卖」。</div>
</div>
<p style="font-size:12px;color:var(--mute);margin-top:18px">素材：本地服 3080 实机录屏（2026-10-13~14）；代码：origin/dev_festival 只读核对（2026-10-15）；页面生成脚本 build.py。</p>
</section>
"""
