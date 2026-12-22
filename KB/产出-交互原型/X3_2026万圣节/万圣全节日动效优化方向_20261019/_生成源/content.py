# -*- coding: utf-8 -*-
# 万圣全节日动效优化方向（2026-10-19，二版：只留反馈时刻，砍装饰；猜酒杯另有 agent 负责，不在本文）。
TITLE = "万圣全节日 · 动效优化方向"

HEAD = """
<header class="wrap top">
<h1>万圣 22 天全部活动 · 动效优化方向</h1>
<p class="lede">只写一类东西：<b>玩家做了一个动作、或者等到了一个时刻，界面有没有给他反馈</b>（领取、到账、解锁、开卖、结果揭晓、进度变化）。纯装饰的动效（常驻呼吸、浮动、发光）一律不写。猜酒杯由另一位负责，不在本文。</p>
</header>
<nav class="toc"><div class="wrap">
<a href="#sum">一页结论</a><a href="#done">第一周已有方案</a><a href="#seg3">段3 弹珠</a><a href="#thru">贯穿 · 大富翁四期</a><a href="#entry">节日入口 · 抢购</a><a href="#plan">排序与拍板</a>
</div></nav>
<div class="wrap">
"""

TAIL = """
<p class="foot">依据：万圣 iGame 提单排期（10-14 现行，22 天 10+5+7）· 第一周活动动效方案（10-15）· 礼包动效方案（demo x3-pack-motion_16aa）· origin/dev_festival 只读核对（10-19，只读了 C#，prefab 自动播放动画没查）· 本地服 3080 全活动录屏（10-13~14）。只定方向，不落地。</p>
</div>
"""

SECTIONS = []

SECTIONS.append(dict(id="sum", title="一页结论",
    lede="万圣全部活动里，<b>玩家动作后没反馈</b>的集中在四处：领取列表（领完瞬间跳走）、活动入口页签（新活动 / 可领没提示）、限时抢购（开卖 / 售罄 / 买完全是硬切）、纪念卡（翻面 / 私密揭示硬切）。机台类（棋盘、弹珠、扭蛋）和挚礼累充本身反馈已经够，不碰。",
    rows=[
        dict(act="改一处覆盖多个的两个通用件", ids="", tags=["可做"],
             now="累充 ×8 领完瞬间排序跳走；所有「领取」按钮可领时和不可领时长一样。",
             plan="① 领取列表「原位打勾 → 压暗 → 收起 → 补位」（第一周方案第 1 项，落在 <code>UIActvTaskTemplate</code>）；② 可领按钮扫光一次 + 领取后按钮缩回，做成和 <code>UIBtnPurchase</code> 对称的 <code>UIBtnClaim</code>。", pri="P0"),
        dict(act="整界面零反馈、独立要做", ids="", tags=["可做"],
             now="活动入口页签、限时抢购、纪念卡、预购连锁到点解锁、大富翁大奖宝箱条。",
             plan="见各节。", pri="P0/P1"),
        dict(act="需拍板", ids="", tags=["需拍板"],
             now="连续领取弹窗合并、抢购开箱动画要不要、扭蛋结果加一拍、纪念卡私密揭示做多重。",
             plan="见文末。", pri="—"),
    ]))

SECTIONS.append(dict(id="done", title="第一周已有方案的（只列状态，按本文口径删了装饰项）", sub="10-15 方案",
    rows=[
        dict(act="签到 期1 / 期2", ids="101410 / 101411 · UIActvResignLogin", tags=["已有方案"], now="领取只多个绿勾。", plan="领取瞬间今天格子亮一下、勾砸下。<b>代码已写</b>（本地分支 feature/hw-motion-signin-bp-20261015，未 push）。第 7 天扫光属装饰，可去掉。", pri="已写"),
        dict(act="通行证 ×6", ids="102262~102266 · UIActvBattlePassScore", tags=["已有方案"], now="一键领取静止；经验条直显。", plan="有可领时一键领取扫光；进页经验条 0→当前。<b>代码已写</b>（同上分支）。", pri="已写"),
        dict(act="累充 / 罗盘累充 / 酒馆阶段奖 / 福箱礼包窗", ids="100614 / 100646 / 10071707 / 链 716", tags=["已有方案"], now="领完瞬间沉底或跳走，玩家看不到发生了什么。", plan="打勾收起补位（通用件 ①）。同一件直接套到弹珠累充 100650、大富翁 P2~P4 罗盘累充、每日豪礼 ×3。", pri="P0"),
        dict(act="福箱 · 额外奖励进度条", ids="101041 · UIActvCrafting", tags=["已有方案"], now="开箱动画已全；进度条开完箱数字直接变。", plan="道具飞完后进度条走到新值，到节点跳一下。光效换色属装饰，不做。", pri="P1"),
        dict(act="巡游拼图 ×4", ids="101837~101840", tags=["已有方案", "需拍板"], now="每点亮一格弹一次收到物品窗，连弹 20 次。", plan="点亮格子闪 + 飘字，大奖才弹窗。改的是领取反馈方式，要拍板。", pri="P1"),
        dict(act="去掉的", ids="每日礼包主奖浮动 · 许愿池泡泡 · 酒馆页签发光 · 第 7 天扫光", tags=["不做"], now="都是装饰，和玩家动作无关。", plan="不做。每日礼包 / 许愿池只吃购买按钮和收到物品窗两个共用件。", pri="—"),
    ]))

import content_rest
content_rest.add(SECTIONS)
