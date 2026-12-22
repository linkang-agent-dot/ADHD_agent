# -*- coding: utf-8 -*-
# 公会远航赛动效方案 · 文案。只写「反馈时刻」：玩家刚做了什么 / 刚等到什么，界面有没有回应；装饰常驻动效一律不写。
S = {"order": ["race", "rank", "board", "fleet", "pass", "reward", "join"], "acts": {}, "stillcap": {
    "main": "现版 · 实机截图（10-16 旧排版）",
    "tierup": "现版 · 实机截图（10-16）",
    "fleet": "现版 · 实机截图（英文包 10-16）",
    "reward": "现版 · 实机截图（英文包 10-16）",
}}

S["head"] = """
<header class="wrap top">
<h1>公会远航赛 · 动效优化方案</h1>
<p class="lede">只管一件事：玩家做了动作、或者比赛状态变了的那一刻，界面有没有回应。现在这个活动 13 个界面里，除了军衔晋升弹窗，所有变化都是「瞬间换数字、换图」——船不会开、名次不会翻、领了积分不知道加到哪。下面按界面列出要补的反馈，左边是实机现版，右边是在同一帧实机画面上给原有元素加动效。</p>
</header>
<nav class="toc"><div class="wrap">
<a href="#sum">总表</a><a href="#have">已有的</a><a href="#race">航道·船前进</a><a href="#rank">名次·升降段</a><a href="#board">任务板</a><a href="#fleet">船队·改装</a><a href="#pass">通行证</a><a href="#reward">奖励页</a><a href="#join">检票入场</a><a href="#gap">没覆盖到的</a>
<span class="sp"></span><button id="replayAll">全部重播</button><button id="slow">慢放 0.25×</button>
</div></nav>
<div class="wrap">
<div class="rules">
<div class="rule"><b>只做反馈时刻</b><span>领取、到账、前进、超越、升降段、解锁；浮动、呼吸、常驻发光一律不加</span></div>
<div class="rule"><b>已经在动的不再加</b><span>军衔晋升弹窗、传说段位光圈、第 4 阶幽灵烟、购买后奖励弹窗，见「已有的」</span></div>
<div class="rule"><b>只用现成贴图</b><span>船、宝箱、锁、页签都是界面里已有的图，只加位移 / 缩放 / 闪光</span></div>
<div class="rule"><b>不挡操作</b><span>单个动效 ≤ 0.8 秒，播放中可点、可跳过；不加新弹窗</span></div>
</div>
<div class="src"><b>素材来源</b>：任务板 = 2026-10-21 本地服实机录屏；主界面航道 / 升降段 = 10-16 实机截图；船队、奖励页只有 10-16 英文包截图（中文包同布局）；通行证购买 = 10-15 实机录屏。新版 = 同一张实机帧把船、格子、按钮原位抠出来加动效（船、锁要移动的地方先把底图抹干净），停住的那一帧就是实机画面。点任意一组手机可从头同步重播。代码现状 = 本机 x3-project 只读核对（<code>local/regatta-df-20261022</code>，含 10-22 未提交的积分胶囊挪位改动）。</div>

<section class="blk" id="sum" style="border-top:0;margin-top:6px">
<div class="bh"><h2>总表</h2><span class="pp">P0 5 项</span></div>
<p style="font-size:14px;color:var(--mute);margin:6px 0">成本：S = 半天内，只改一个界面脚本；M = 1~2 天，要在本地记「上次看到的状态」再做对比。P0 的 2/3/4/5 共用同一份「上次看到的」记录，一起做比分开做省一半。</p>
<div class="tw"><table>
<tr><th>编号</th><th>界面</th><th>什么时候播</th><th>动什么（时长 / 曲线）</th><th>玩家为什么需要</th><th>优先级</th><th>成本</th></tr>
<tr><td>P0-1</td><td>任务板</td><td>领任务奖成功</td><td>按钮压下 0.1s → 格子闪 0.2s → 「+积分」飘起 0.3s → 飞向底部「远航赛」页签 0.5s（先快后慢）→ 页签跳一下 0.25s</td><td>这是活动里最常做的动作。现在领完格子直接变「刷新中」，加了多少分、加到哪去，完全看不到</td><td><span class="pp">P0</span></td><td>S</td></tr>
<tr><td>P0-2</td><td>主界面航道</td><td>打开主界面 / 切回「远航赛」页签，且有公会分数比上次看时高</td><td>每条船从上次看到的位置开到现在的位置 0.8s（先快后慢）；本盟积分从旧值滚到新值 0.6s</td><td>竞速最核心的画面。现在每次打开船都是瞬移，看不出这段时间谁追上来、自己前进了多少</td><td><span class="pp">P0</span></td><td>M</td></tr>
<tr><td>P0-3</td><td>主界面航道</td><td>本盟名次和上次看时不一样</td><td>名次数字翻牌 0.3s（旧 → 新，新数字放大回弹）+ 旁边绿「↑2」/ 红「↓1」上飘 1s</td><td>名次变了是玩家最关心的消息；本盟航道固定在第一条，名次只是一个小数字，不动就注意不到</td><td><span class="pp">P0</span></td><td>S</td></tr>
<tr><td>P0-4</td><td>主界面航道</td><td>「即将升段 / 即将降段」状态变化的那一刻（出现、消失、升 ↔ 降）</td><td>提示字从 1.8 倍砸下 0.3s；升段带一闪绿光，降段红字左右抖 2 下 0.2s；状态不变时静止</td><td>升降段决定下期分组和奖励，现在提示是静态小字，进出升段区没有任何「事件感」</td><td><span class="pp">P0</span></td><td>S</td></tr>
<tr><td>P0-5</td><td>主界面航道</td><td>P0-2 船开过一个宝箱档位（宝箱变成可领）</td><td>船经过的那一刻，宝箱换成可领图后弹一下 0.3s，只播一次（不做常驻跳动）</td><td>宝箱是玩家冲分的目标；现在过档后只是悄悄换了一张图，玩家不知道该去领</td><td><span class="pp">P0</span></td><td>S（跟 P0-2 一起做）</td></tr>
<tr><td>P1-1</td><td>任务板</td><td>点「刷新」成功</td><td>格子翻牌 0.35s 换成新任务；下面详情面板淡出淡入 0.2s</td><td>现在刷新是原地换图，换没换、换成什么要自己对比；刷新次数是限量的，玩家想确认「这次刷到了什么」</td><td><span class="pp">P1</span></td><td>S</td></tr>
<tr><td>P1-2</td><td>任务板</td><td>点「接取任务」成功</td><td>格子上自己的头像从 0.6 倍弹到 1 倍 0.25s，「进行中」淡入</td><td>公会任务是抢的，接到了要有「抢到了」的确认</td><td><span class="pp">P1</span></td><td>S</td></tr>
<tr><td>P1-3</td><td>船队</td><td>公会船长人数达到下一阶（打开船队页时和上次看到的阶段对比）</td><td>进度条从旧值走到新值 0.6s → 到达的阶段点弹一下 → 船白闪一下换成新阶段的船 0.3s → 「Lv.」标签跳一下</td><td>船改装是全公会一起推的成果，现在阶段变了只是换图，没人注意到</td><td><span class="pp">P1</span></td><td>M</td></tr>
<tr><td>P1-4</td><td>船队</td><td>买完远航 / 船长通行证，回到船队页</td><td>对应列的锁依次掉落淡出（每把 0.2s，错开 0.06s），整列扫一道光 0.5s</td><td>购买后已有奖励弹窗确认「付了钱」；这一步是让玩家看到「哪些档现在能领了」</td><td><span class="pp">P1</span></td><td>S</td></tr>
<tr><td>P1-5</td><td>检票入场</td><td>点「确认报名」成功</td><td>票面从中间撕开 0.4s，按钮文字换成「等待开赛 / 去做任务」</td><td>每期第一个动作，按钮名就叫「检票入场」，撕票是现成的比喻；现在只是窗口关掉</td><td><span class="pp">P1</span></td><td>M</td></tr>
<tr><td>P2-1</td><td>奖励页 / 船队通行证格</td><td>点「领取」/「一键领取」成功</td><td>领掉的行 / 格子盖「已领」勾 0.25s；一键领取时从上到下依次盖，错开 0.08s</td><td>到账弹窗已经有了，这一步只是让列表状态变化看得清</td><td><span class="pp">P2</span></td><td>S</td></tr>
<tr><td>P2-2</td><td>任务板</td><td>花钻石买参赛次数成功</td><td>「参赛次数」数字跳一下 0.3s</td><td>确认买到了；频率低</td><td><span class="pp">P2</span></td><td>S</td></tr>
</table></div>
<p style="font-size:13px;color:var(--mute);margin:6px 0">刻意不加：排名页、段位说明、功勋页（只是看，没有玩家动作）；宝箱常驻跳动、页签常驻发光、可领按钮呼吸（装饰，不是反馈）。</p>
</section>

<section class="blk" id="have">
<div class="bh"><h2>已有的（不再提）</h2></div>
<div class="tw"><table>
<tr><th>已有动效</th><th>在哪</th><th>说明</th></tr>
<tr><td>军衔晋升弹窗：徽章放大弹出 0.35s</td><td><code>UIActvGuildRegattaMeritUp.cs:33</code>（<code>DOScale … Ease.OutBack</code>）</td><td>本活动唯一的反馈型动效，保留</td></tr>
<tr><td>排名页传说段位徽章光圈：12 秒一圈慢转 + 透明度往返</td><td><code>UIActvGuildRegattaRank.cs:497/501</code></td><td>常驻装饰，不动它也不加</td></tr>
<tr><td>船队第 4 阶幽灵烟（粒子）</td><td><code>Fx_UI_GuildRegatta_GhostMist</code>，<code>UIActvGuildRegattaFleet.cs:236</code></td><td>预览或达到第 4 阶时显示</td></tr>
<tr><td>买远航 / 船长通行证后的奖励弹窗</td><td>购买流程（10-22 起已有）</td><td>购买确认已经够了，本方案只补回到船队页后的「解锁」（P1-4）</td></tr>
<tr><td>节点宝箱 / 通行证领奖的到账提示</td><td>服务端 <code>EndowReward(…, needShowTip 默认 true)</code> 走通用到账提示</td><td>共用零件，归礼包动效方案统一改</td></tr>
<tr><td>购买按钮、道具格子</td><td><code>UIBtnPurchase</code>、<code>UIItemTemplate</code>（嵌套进本活动 prefab）</td><td>共用零件，归礼包动效方案</td></tr>
</table></div>
<p style="font-size:13px;color:var(--mute);margin:6px 0">除上面几项，13 个界面脚本里没有任何 DOTween 调用，13 个 prefab 里没有 Animator / Animation / 粒子组件——主界面航道、任务板、奖励页的所有变化都是瞬间切换。任务领奖回包（<code>GuildRegattaTaskRewardAck</code>）里服务端已经带了这次加的分数 <code>addScore</code>，但客户端收到后只发一个「刷新界面」事件，分数没用上（<code>ActivityMeta.GuildRegatta.cs:256</code>）。</p>
</section>
</div>
"""

A = S["acts"]
A["race"] = dict(title="主界面航道 · 船前进 + 宝箱过档", ids="UIActvGuildRegatta · RefreshLanes", still="main",
    tags=[("P0-2", ""), ("P0-5", "")],
    demos=[("race", "新版 · 同一帧：船从上次的位置开过来")],
    facts=[("现状", "航道是打开界面时按当前分数直接摆好位置（<code>SetX(go, \"BtnShip\", shipX)</code>），没有「上次在哪」的概念；切回页签、数据推送刷新也是瞬移。宝箱过档只是换了一张图。"),
           ("方案", "本地记下每个公会上次看到的分数（按活动 + 公会存）。打开时船先摆在旧分数的位置，0.8 秒开到新位置；本盟积分数字同步从旧值滚到新值。船开过某个宝箱档位时，宝箱换成可领图并弹一下，只弹这一次。"),
           ("注意", "10-22 本机未提交改动里，积分胶囊已经从「船下面」挪到「名次徽章右侧」固定不动——所以落地时是船单独开，数字在名次旁边滚。截图是 10-16 旧排版，演示里胶囊仍跟着船。第一次进活动（没有旧记录）不播，直接摆好。")])
A["rank"] = dict(title="主界面航道 · 名次变化 + 升降段", ids="UIActvGuildRegatta · RefreshTier", still="tierup",
    tags=[("P0-3", ""), ("P0-4", "")],
    demos=[("rank", "新版 · 同一帧：3 → 1 翻牌、「即将升段」砸下")],
    facts=[("现状", "本盟航道固定在第一条（10-16 定），名次只是航道左边一个小数字；「即将升段 / 即将降段」是静态彩字（10-16 加了颜色和描边）。从第 3 升到第 1、从安全区掉进降段区，画面都没有任何变化。"),
           ("方案", "名次和上次看到的不同时：数字翻牌换成新名次、放大回弹，旁边飘一个绿「↑2」或红「↓1」。升降段状态变化时：提示字从大到小砸下来，升段一闪绿光，降段红字抖两下。状态没变时一律静止。"),
           ("判定口径", "名次、升降段都直接用现有 <code>ranks[i]</code> 和 <code>GuildRegattaAlgorithm.JudgeLeagueChange</code> 的结果，跟 P0-2 共用「上次看到的」记录，只比较不另算。")])
A["board"] = dict(title="任务板 · 领奖 / 刷新 / 接取", ids="UIActvGuildRegattaBoard", clip="board", clipcap="现版 · 实录（10-21，点格子看详情）",
    tags=[("P0-1", ""), ("P1-1", ""), ("P1-2", "")],
    demos=[("claim", "新版 P0-1 · 领奖：+250 飞向「远航赛」页签"), ("refresh", "新版 P1-1 · 刷新：格子翻牌换新")],
    facts=[("现状", "点格子 → 底部详情面板出现，这一步正常。接取、刷新、领奖三个按钮都是发请求 → 回包后整板 <code>Refresh()</code>，格子原地换状态，没有任何过渡。录屏里只录到点格子看详情，没有录到领奖那一刻（演示用同一帧的「接取任务」按钮代替「领取」）。"),
           ("P0-1 领奖", "回包里已有 <code>addScore</code>：把它带给界面，在被领的格子上飘「+分数」，飞到底部「远航赛」页签，页签跳一下。玩家再切回远航赛页，就接上 P0-2 船往前开——「领分 → 船前进」一条线连起来。"),
           ("P1 刷新 / 接取", "刷新：格子翻牌 0.35s 换新任务，详情面板跟着淡入。接取：自己的头像弹进格子、「进行中」淡入。放弃不加动效（本身有二次确认）。")])
A["fleet"] = dict(title="船队 · 改装升阶 + 通行证解锁", ids="UIActvGuildRegattaFleet", still="fleet",
    tags=[("P1-3", ""), ("P1-4", ""), ("P2-1", "")],
    demos=[("stage", "新版 P1-3 · 升阶：进度条走到第 3 点、船白闪"), ("unlock", "新版 P1-4 · 解锁：两列的锁依次掉落")],
    facts=[("现状", "阶段点、进度条、船图都是打开时按当前船长人数直接摆好（<code>RefreshShip</code>）；解锁通行证后锁是刷新时直接消失。第 4 阶的幽灵烟是已有粒子，保留。"),
           ("P1-3 改装升阶", "本地记上次看到的阶段。阶段变高时：进度条从旧值走到新值 → 到达的阶段点弹一下 → 船白闪一下换成新阶段的船 → 「Lv.」标签跳一下。只在阶段真的变了才播。"),
           ("P1-4 解锁", "购买成功时（<code>OnBuyGiftSuccess</code>）记一个标记；回到船队页时，远航列（买远航）或远航 + 船长两列（买船长）的锁依次掉落，整列扫一道光，播完清标记。"),
           ("P2-1 领档", "单档领取 / 一键领取后，领掉的格子盖「已领」勾；到账弹窗已经有了，不再加飞道具。")])
A["pass"] = dict(title="通行证购买窗", ids="UIActvGuildRegattaPassShop", clip="pass", clipcap="现版 · 实录（10-15，买远航 → 补差价升船长）",
    tags=[("已有，不再加", "cut")],
    nodemo="购买后奖励弹窗 10-22 起已有；购买按钮是共用零件（归礼包方案）。<br><br>本窗不加动效，解锁反馈放到回船队页那一刻（P1-4）。",
    facts=[("现状", "买完 <code>OnBuyGiftSuccess</code> 直接关窗，现在会弹奖励窗。"),
           ("结论", "这一窗不再加。买完之后「哪些档能领了」放在船队页做（P1-4）。")])
A["reward"] = dict(title="公会奖励页", ids="UIActvGuildRegattaReward", still="reward",
    tags=[("P2-1", "")],
    nodemo="领取 / 一键领取后，领掉的行盖「已领」勾 0.25s，一键时从上到下依次盖。<br><br>到账弹窗已有，不再加。",
    facts=[("现状", "领取后服务端走通用到账提示，列表整页刷新，行内按钮直接变状态。"),
           ("方案", "只补行内盖勾（P2-1），跟船队通行证格子同一套。不做收起补位——这里是里程碑列表，领过的行要留着看。")])
A["join"] = dict(title="检票入场（报名）", ids="UIActvGuildRegattaJoin", nofootage="没有实录<br><br>两段录屏都在已报名 / 预告期状态，没录到报名弹窗",
    tags=[("P1-5", ""), ("只写规则", "ask")],
    nodemo="点「确认报名」成功 → 票面从中间撕开 0.4s → 关窗；主界面按钮文字从「检票入场」换成「等待开赛 / 去做任务」时跳一下。",
    facts=[("现状", "<code>OnBtnJoinTrigger</code> 发报名请求，回包后整页刷新；没有任何报名成功的反馈。"),
           ("方案", "按钮叫「检票入场」，撕票是现成的比喻。需要先看报名弹窗 prefab 里票面是不是一整张图：是一张就要美术拆左右两半（或用遮罩做撕口），所以记 M。"),
           ("待确认", "没有实录，票面结构没看到；需要补一段报名录屏再出演示。")])

S["tail"] = """
<section class="blk" id="gap">
<div class="bh"><h2>没覆盖到的 / 需要你定的</h2></div>
<div class="facts">
<div class="fact"><h4>需要你定</h4>① P0 五项按「领分 → 船前进 → 名次 / 升降段 / 宝箱」一起做，行不行？（共用「上次看到的」记录，拆开做要写两遍）<br>② 第一次打开（没有旧记录）不播动画，直接摆好——同意吗？<br>③ 检票入场撕票要不要做（可能要美术拆图）？</div>
<div class="fact"><h4>素材没覆盖到</h4>检票入场弹窗没有录屏；任务领奖、刷新、接取的那一刻没录到（演示用选中格子的同一帧代替）；船队、奖励页只有英文包截图；航道截图是 10-16 旧排版（积分胶囊还在船下）。</div>
<div class="fact"><h4>没核到的</h4>通用到账提示具体弹的是哪个窗（服务端 <code>needShowTip</code> 默认开，客户端落点没逐行追）；购买后的奖励弹窗按你的说法记为已有，本次没逐行核代码。</div>
</div>
<p style="font-size:12px;color:var(--mute);margin-top:18px">素材：本地服实机录屏 10-21（任务板）、10-15（通行证）、实机截图 10-16；代码：本机 x3-project 只读核对（2026-10-22）；页面生成脚本 _生成源/build.py。</p>
</section>
"""
