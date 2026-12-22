# -*- coding: utf-8 -*-
"""2026-12-21 圣诞日报增量补丁（叠在 _reskin_patch_圣诞_20261214.py 之上）。
跑法：python -X utf8 _reskin_patch_圣诞_20261221.py
  → 先原样跑 1214 补丁（从 x3_blackfriday_daily.py 重新生成 x3_xmas_daily.py），再叠本补丁的改动。以后再生成就跑这个文件。
每条替换断言 count==1，模板漂了当场报错。

本补丁改了什么：
1. XM_OVERRIDE 补 51+22 包（累充白名单 10072154 在 df c9c843af6e6 是 288 包；!7920 新增酒窖/钓鱼 50 包 + 原先 23 包没归模块），
   逐包按 ActvOnline → ChainPack / AchievePack / BpFund / VisitPack / ItemObtain 反查归属，模块名＝玩家可见名·形式：
   - 圣夜截击（10072513 打飞艇 ActvType 513）：251301~304 炮手特权（ChainPack 22513）/ 251305~308 炮弹补给（ItemObtain 965331「圣夜截击弹药补给」）/
     251312~322 活动福箱连锁（10072518 ChainPack 22515）；截击通行证 108205（BpFund 820005）：820051/052 票、820053 喝彩礼包。
   - 211174 圣诞之约（105610 拜访 VisitPack 5611，门头·极光圣夜馆）。
   - 2026501~505 典藏返场（106903 ActvType 69 转盘，纪念币礼包）。
   - 船长的酒窖（猜酒杯 109301）：920101~110 成就（AchievePack 122）/ 920116~117 通行证 / 920151~154 侍酒师特权（ChainPack 923）/
     920162~168 酒券每日补给 / 920171~173 断档补给车。
   - 钓鱼大师节日版（10072106）：4903132~135 鱼竿链（ChainPack 961）/ 4903136~145 成就；
     鱼饵 4903077~081、存钱罐 4903120~122、战令 4903130/131 同时挂在常驻版 10072113 → 模块名带「节日/常驻共用」，收入可能混进常驻版。
2. VERDICT_PAIRS 补 圣诞之约 ↔ 黑五之约。
3. 新增一节「UI plate：点击空置率与动线」（UITape，通用模块 _uitape_plate.py），板块清单 UITAPE_PLATES 见下。
4. 写完 latest.html 后顺手落 X3圣诞日报_summary.json（每日/分时/累计同比/基线，不加查询），给 18:00 监控日报和每小时异常提醒读。
投放线（网页「未归线模块」）映射不在本脚本，在 _placement_line.LINE（同日一并补，见 README）。
"""
import io, os, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
DST = os.path.join(HERE, "x3_xmas_daily.py")

runpy.run_path(os.path.join(HERE, "_reskin_patch_圣诞_20261214.py"), run_name="__main__")

t = io.open(DST, encoding="utf-8").read()


def rep(old, new, cnt=1):
    global t
    n = t.count(old)
    assert n == cnt, f"期望 {cnt} 处，实际 {n} 处：{old[:80]!r}"
    t = t.replace(old, new)


# ---------- 1. XM_OVERRIDE 补包 ----------
rep('''    **dict.fromkeys(_R(5826681, 5826682), "圣夜纪念令"),
}
''', '''    **dict.fromkeys(_R(5826681, 5826682), "圣夜纪念令"),
    # ---- 12-21 补（df c9c843af6e6 白名单 288 包；!7920 并入酒窖/钓鱼）：逐包按 AO → ChainPack/AchievePack/BpFund/VisitPack/ItemObtain 反查 ----
    # 圣夜截击（打飞艇 10072513，ActvType 513）：炮手特权 ChainPack 22513 / 冰晶炮弹补给（ItemObtain 965331）/ 活动福箱 10072518 ChainPack 22515
    **dict.fromkeys(_R(251301, 251304), "圣夜截击·炮手特权"),
    **dict.fromkeys(_R(251305, 251308), "圣夜截击·炮弹补给"),
    **dict.fromkeys(["251312", "251314", "251316", "251318", "251320", "251322"], "圣夜截击·活动福箱连锁"),
    # 截击通行证 108205（ActvType 82，BpFund 820005）：贵宾/至尊票 + 全服喝彩礼包（BpFundServerReward 8209）
    **dict.fromkeys(["820051", "820052"], "截击通行证"),
    "820053": "截击通行证·圣夜喝彩",
    # 圣诞之约（拜访 105610，VisitPack 5611，门头·极光圣夜馆 $99.99）
    "211174": "圣诞之约",
    # 典藏返场（106903 ActvType 69 返场转盘）：纪念币礼包 5 档
    **dict.fromkeys(_R(2026501, 2026505), "典藏返场·纪念币礼包"),
    # 船长的酒窖（猜酒杯 109301）
    **dict.fromkeys(_R(920101, 920110), "船长的酒窖·成就礼包"),          # AchievePack 122
    **dict.fromkeys(["920116", "920117"], "船长的酒窖·通行证"),
    **dict.fromkeys(_R(920151, 920154), "船长的酒窖·侍酒师特权"),        # ChainPack 923
    **dict.fromkeys(_R(920162, 920168), "船长的酒窖·酒券每日补给"),      # ItemObtain 100990
    **dict.fromkeys(_R(920171, 920173), "船长的酒窖·断档补给车"),
    # 钓鱼大师节日版（10072106）：鱼竿链 ChainPack 961 / 成就；鱼饵·存钱罐·战令与常驻版 10072113 共用 → 收入可能混进常驻版
    **dict.fromkeys(_R(4903132, 4903135), "钓鱼大师(圣诞)·鱼竿链"),
    **dict.fromkeys(_R(4903136, 4903145), "钓鱼大师(圣诞)·成就礼包"),
    **dict.fromkeys(_R(4903077, 4903081), "钓鱼大师·鱼饵(节日/常驻共用)"),
    **dict.fromkeys(_R(4903120, 4903122), "钓鱼大师·存钱罐(节日/常驻共用)"),
    **dict.fromkeys(["4903130", "4903131"], "钓鱼大师·战令(节日/常驻共用)"),
}
''')

# ---------- 2. 对位 ----------
rep('''    "圣夜猎雪·连锁": "航海之路·罗盘连锁", "圣夜猎雪·成就礼包": "航海之路·成就礼包", "圣夜通行证": "巡航通行证",
}''', '''    "圣夜猎雪·连锁": "航海之路·罗盘连锁", "圣夜猎雪·成就礼包": "航海之路·成就礼包", "圣夜通行证": "巡航通行证",
    "圣诞之约": "黑五之约",
}''')

# ---------- 3. UITape 板块清单 + 挂载 ----------
rep('''# 圣诞累充/挚礼/珍宝集市/酒馆/倒数日历/每日豪礼/星海拼图 本身无付费包（累充/钻石/免费），不成模块。
''', '''# 圣诞累充/挚礼/珍宝集市/酒馆/倒数日历/每日豪礼/星海拼图 本身无付费包（累充/钻石/免费），不成模块。

# UI plate（UITape 点击空置率与动线，12-21 加）：(窗口类, 玩家可见名, 对应活动 cfg, 专属/复用/对照)
# 窗口类＝12-20/12-21 线上「页签点击 ±2 秒内开出的窗口」实测（ods_pb_user_click UIActvMain.ActivityTab × ui_win），
# 还没开的（纪念册/截击/猎雪/酒窖/钓鱼/返场）按客户端类名预挂，开了自动出数。
UITAPE_PLATES = [
    ("UIActvCrafting", "圣诞福箱", ["10072142"], "专属"),
    ("UIActvVoyage", "航海之路（大富翁）", ["10072152", "10072401", "10072406"], "专属"),
    ("UICardBookFestival", "圣夜永冬鉴藏册", ["10072301"], "专属"),
    ("UIActvWishingPool", "许愿池", ["10072146"], "专属"),
    ("UIActvKingRoad", "圣诞酒馆", ["10072145"], "复用"),
    ("UIActvCumRecharge", "圣诞挚礼", ["10072147"], "复用"),
    ("UIActvPreorderPack", "圣诞预购", ["10072148"], "专属"),
    ("UIActvResignLogin", "圣诞倒数日历", ["10072151"], "复用"),
    ("UIActvSmallRandomPack", "圣诞幸运转盘", ["150901"], "专属"),
    ("UIActvBlackGoldSkinPack", "换装 / 典藏直购（凌霜·小红帽）", ["106154", "106157"], "专属"),
    ("UIActvFlashSale", "限时抢购", ["10072150", "10072160", "10072161"], "专属"),
    ("UIDigKeys", "极地冰海寻宝（挖孔）", ["10072162"], "专属"),
    ("UIEvoLab", "圣诞礼物工坊", ["10072201"], "专属"),
    ("UIEvoLabSprintTab", "圣诞冲刺礼包（工坊）", ["10072204"], "专属"),
    ("UIWorldTrendRank", "工坊排行", ["10072206"], "复用"),
    ("UIActvGiftCouponShop", "双倍券专区", ["103741"], "专属"),
    ("UIActvGiftCouponTasks", "双倍券领取", ["103740"], "专属"),
    ("UIActvCollectCardEntry", "圣夜纪念册", ["10072431"], "专属"),
    ("UIXmasCannon", "圣夜截击（打飞艇）", ["10072513"], "专属"),
    ("UIActvMonsterMonopoly", "圣夜猎雪（异族大富翁）", ["10072421"], "专属"),
    ("UIPayGachaRerun", "典藏返场", ["106903"], "专属"),
    ("UIWineCup", "船长的酒窖（猜酒杯）", ["109301"], "专属"),
    ("UIActivityFishGame", "钓鱼大师（节日/常驻共用）", ["10072106"], "复用"),
    ("UIActvExchange", "集市 / 兑换铺", ["10072144", "10072156", "10072403", "10072408", "10072205", "10072426", "10072517"], "复用"),
    ("UIActvBattlePassScore", "通行证 / 战令", ["10072143", "10072153", "10072163", "10072207", "10072402", "10072407"], "复用"),
    ("UIActvTaskTemplate", "累充 / 每日任务", ["10072154", "10072158", "10072164", "10072202", "10072405", "10072410"], "复用"),
    ("UIActvPuzzle", "拼图", ["10072157", "10072167", "10072208", "10072404", "10072409"], "复用"),
    ("UIActvSchedulePack", "每日礼包 / 每日特惠", ["10072149", "10072203"], "复用"),
    ("UIActvScoreTemplate", "极光星海加冕（积分榜）", ["10072166"], "复用"),
    ("UIActvMainPanel", "活动中心（入口外壳）", [], "对照"),
]
''')

rep('''    from _coupon_pack_payments import inject_coupon_payments
''', '''    # UI plate：UITape 点击空置率与动线（12-21 加；通用模块 _uitape_plate.py，口径照搬超哥 UITape 试点/黑五巡检）
    from _uitape_plate import inject_uitape
    html = inject_uitape(html, query, d0_ts=LAUNCH_TS, end_ts=FESTIVAL_END_TS, plates=UITAPE_PLATES, name=FESTIVAL_NAME)
    from _coupon_pack_payments import inject_coupon_payments
''')

rep("由 x3_blackfriday_daily.py 用 _reskin_patch_圣诞_20261214.py 生成，别手改本文件。",
    "由 x3_blackfriday_daily.py 用 _reskin_patch_圣诞_20261214.py 生成、再叠 _reskin_patch_圣诞_20261221.py，别手改本文件；再生成跑 20261221 那个。")

# ---------- 双倍券排期按 iGame 实际单（12-21 核：15765/15766 已撤；R1 15895/15896 12-21~24 上线中，R2 15897/15898 12-25~30 已审待生效）----------
rep("抢购P2 12-24/双倍券 12-24~30/纪念册S1 12-24", "抢购P2 12-24/双倍券 R1 12-21~24·R2 12-25~30/纪念册S1 12-24")
rep("（12-24~30，iGame 单待重提）", "（R1 12-21~24 单 15895/15896 上线中，R2 12-25~30 单 15897/15898 已审待生效）")
rep("# 103741（W2 12-24~30）", "# 103741（R1 12-21~24，R2 12-25~30）")
rep('''    ("2026-12-24 08:00:00", "双倍券·抢购P2·纪念册S1"),''', '''    ("2026-12-21 08:00:00", "双倍券R1"),
    ("2026-12-24 08:00:00", "抢购P2·纪念册S1"),''')
rep("双倍券 15765/15766 也已撤回，12-24 前要重提。", "双倍券 15765/15766 已撤回，改为 R1 12-21~24（15895/15896）+ R2 12-25~30（15897/15898）。")

# ---------- 4. 顺手落一份摘要 json（12-21 加；给 x3_monitor_daily_digest.py 的 18:00 日报/每小时异常提醒读，只写文件不加查询）----------
rep('''    os.replace(latest_path + ".tmp", latest_path)
''', '''    os.replace(latest_path + ".tmp", latest_path)
    # 摘要落盘（12-21 加，给 KB\\方法论\\tools\\x3_monitor_daily_digest.py 读；失败只打日志）
    try:
        _cum = (compare or {}).get("cumulative") or {}
        _sp = os.path.join(OUTPUT_DIR, f"X3{FESTIVAL_NAME}日报_summary.json")
        json.dump({
            "festival": FESTIVAL_NAME, "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "launch_ts": LAUNCH_TS, "end_ts": FESTIVAL_END_TS, "cutoff_ts": cutoff_ts,
            "bench_name": BENCHMARK_NAME, "n_servers": N_SERVERS,
            "baseline": baseline, "all_days": all_days,
            "hourly_total": hourly_data["cur"]["全部"]["total"], "hourly_festival": hourly_data["cur"]["全部"]["festival"],
            "cum": {"win": _cum.get("win"), "cur": _cum.get("summer"), "bench": _cum.get("valentine")},
            "launch_events": LAUNCH_EVENTS,
        }, open(_sp + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(_sp + ".tmp", _sp)
    except Exception as _e:
        print(f"[summary] 摘要落盘失败: {_e}")
''')

io.open(DST, "w", encoding="utf-8", newline="\n").write(t)
print("12-21 增量补丁已叠加 →", DST)
