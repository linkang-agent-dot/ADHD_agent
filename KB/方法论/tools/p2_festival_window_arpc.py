# -*- coding: utf-8 -*-
r"""P2 节日形式按「活动窗口」算 ARPC / 渗透 / 档位结构，分 活动类 / 礼包类 两张榜（不按自然月）。

用法:
  python p2_festival_window_arpc.py --kind activity --start 2025-10-01 --end 2026-10-12
  python p2_festival_window_arpc.py --kind pack     --start 2025-10-01 --end 2026-10-12
  可选 --gap 3（相邻售卖日间隔>N天切新窗口）--min-rev 5000（窗口收入下限）--out 目录
做法:
  ① 按日拉每个形式的收入 → 间隔 > gap 天切成新窗口（≈一次活动期）
  ② 窗口边界回传 SQL：去重买家、买家人均(=形式窗口收入÷形式窗口去重买家；☠不是ARPC，ARPC=收入÷当期全游戏付费人数 game_payers，用户11-18定)、人均单数、
     $99+ / $20-99 / <$20 收入占比、窗口内节日付费人数与全游戏付费人数 ⇒ 渗透率、形式收入占窗口节日盘
口径: v1041.ods_user_order × dim_iap，pay_status=1，iap_type='混合-节日活动'，收入=sum(pay_price)。
  形式靠 iap_id_name 关键词（大小写不敏感），活动类=玩法本体+挂在玩法上的礼包（成就/随机/每日/券包），
  礼包类=独立货架礼包。BP/通行证两类都不算。新形式往 ACTIVITY / PACK 表加一行。
☠ 同形式跨节日同时在售会被并成一个窗口；输出里「款数」>1 时核对样例名。
"""
import argparse, collections, json, os, subprocess, sys
from datetime import date

QT = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py"

# (形式, [包含关键词], [排除关键词])，按顺序先中先得；关键词一律小写比较
ACTIVITY = [
    ("挖孔", ["挖孔"], []),
    ("弹珠GACHA", ["弹珠"], []),
    ("猜酒杯", ["猜酒杯"], []),
    ("异族大富翁", ["异族大富翁"], []),
    ("普通大富翁", ["节日大富翁", "复活节大富翁"], []),
    ("老虎机", ["老虎机"], []),
    ("掉落合成", ["掉落合成"], []),
    ("贬值转盘", ["贬值转盘"], []),
    ("探宝(深海/云上)", ["深海探宝", "云上探宝"], []),  # 用户11-18:云上探宝和深海探宝是同一个玩法,只是换皮
    ("钓鱼", ["钓鱼活动礼包"], []),
    ("机甲GACHA", ["机甲gacha"], []),
    ("推币机", ["推币机"], []),
    ("海战棋", ["海战棋"], []),
    ("节日宴会", ["节日宴会"], []),
    ("S300赛车", ["s300赛车", "赛车连锁"], []),
    ("斗士抽奖", ["斗士抽奖"], []),
    ("春节抽奖", ["春节抽奖"], []),
    ("MJ8", ["mj8"], []),
    ("一番赏", ["一番赏"], []),
    ("幸运多重礼", ["幸运多重礼"], []),
    ("世界杯竞猜", ["世界杯竞猜"], []),
    ("漫游竞速", ["漫游竞速"], []),
    ("RPG随机宝箱", ["rpg随机宝箱"], []),
    ("节日挖矿", ["节日挖矿", "挖矿小游戏"], []),
    ("砍价", ["砍价"], []),
    ("对对碰", ["对对碰"], []),
    ("聚宝盆", ["聚宝盆"], []),
    ("开箱(组队/强消耗)", ["组队开箱", "开箱强消耗"], []),
    ("装饰许愿", ["装饰许愿"], []),
    ("战车GACHA(万圣2026)", ["战车gacha", "战车本体贬值", "已拥有战车"], ["bp"]),
    # 12-09 补：P2 黑五2026「丰收节」新形式（须在通用 gacha 前，否则盖楼gacha 会落进节日皮肤GACHA）
    ("盖楼GACHA(黑五2026)", ["盖楼gacha"], []),
    ("丰收农庄(黑五2026)", ["丰收农庄"], []),
    ("超级全垒打(黑五2026)", ["全垒打"], []),
    ("全服福袋(黑五2026)", ["福袋"], []),
    ("赛跑通行(黑五2026)", ["节赛跑"], []),
    ("节日皮肤GACHA", ["gacha"], ["bp", "通行证"]),
    ("强消耗券包/扭蛋", ["强消耗"], []),
]
PACK = [
    ("返场限时抢购", ["返场-1限时抢购"], []),
    ("限时抢购", ["限时抢购"], []),
    ("预购连锁", ["预购连锁"], []),
    ("团购", ["团购"], []),
    ("省省卡", ["省省卡"], []),
    ("黑五英雄专属", ["黑五英雄专属"], []),
    ("黑五英雄连锁", ["黑五英雄连锁"], []),
    ("黑五满减/小额", ["黑五满减", "黑五小额"], []),
    ("感恩节终极连锁", ["终极连锁"], []),
    ("自选周卡", ["自选周卡"], []),
    ("节日特惠卡", ["节日特惠卡"], []),
    ("每日礼包", ["每日补给", "红色英雄每日"], []),  # 12-09 放宽：黑五2026 新名「每日补给活动礼包」
    ("外显三件套", ["外显三件套"], []),
    ("返场买三赠一", ["买三赠一"], []),
    ("小额随机", ["小额随机", "小连锁随机", "付费率宝箱"], []),
    ("掉落转付费", ["掉落转付费"], []),
    ("累充服务器礼包", ["累充服务器礼包"], []),
    ("行军特效直售", ["行军特效"], []),
    ("头像框直售", ["头像框"], []),
    ("行军表情直售", ["行军表情"], []),
    ("集结奖励解锁", ["集结奖励解锁"], []),
    ("送花礼包", ["送花礼包"], []),
    ("卡册族", ["卡册", "未收录5星卡"], ["bp"]),
    ("装饰兑换券", ["装饰兑换券"], []),
]


def run(sql):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, QT, "--limit", "20000", "--sql", sql],
                       capture_output=True, text=True, encoding="utf-8", env=env)
    i = p.stdout.find("{")
    if i < 0:
        raise SystemExit("查询失败: " + p.stdout[-2000:] + p.stderr[-2000:])
    j = json.loads(p.stdout[i:])
    if "data" not in j:
        raise SystemExit("查询报错: " + json.dumps(j, ensure_ascii=False)[:3000])
    return j["data"]


def case_expr(table):
    n = "lower(d.iap_id_name)"
    parts = []
    for f, inc, exc in table:
        c = "(" + " OR ".join(f"{n} LIKE '%{k}%'" for k in inc) + ")"
        if exc:
            c += " AND NOT (" + " OR ".join(f"{n} LIKE '%{k}%'" for k in exc) + ")"
        parts.append(f"WHEN {c} THEN '{f}'")
    # 礼包类要先排除活动类命中的名字，避免「XX抽奖礼包」被礼包关键词误收
    return "CASE " + " ".join(parts) + " ELSE NULL END"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["activity", "pack"], required=True)
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--gap", type=int, default=3)
    ap.add_argument("--min-rev", type=float, default=5000)
    ap.add_argument("--out", default=".")
    a = ap.parse_args()
    if a.kind == "activity":
        CASE = case_expr(ACTIVITY)
    else:  # 先过活动表，命中活动的置 NULL，再走礼包表
        CASE = f"CASE WHEN ({case_expr(ACTIVITY)}) IS NOT NULL THEN NULL ELSE ({case_expr(PACK)}) END"
    # BP/通行证一律不算（名字带 bp/通行证 或 iap_type2=节日BP），否则「砍价bp」「做菜bp」会混进玩法
    W = (f"o.pay_status=1 AND o.partition_date BETWEEN '{a.start}' AND '{a.end}' "
         f"AND d.iap_type='混合-节日活动'")
    NOBP = ("d.iap_type2<>'混合-节日活动-节日BP' AND lower(d.iap_id_name) NOT LIKE '%bp%' "
            "AND d.iap_id_name NOT LIKE '%通行证%'")

    daily = run(f"SELECT f, o.partition_date dt, sum(o.pay_price) rev FROM v1041.ods_user_order o "
                f"JOIN v1041.dim_iap d ON d.iap_id=o.iap_id CROSS JOIN UNNEST(ARRAY[{CASE}]) t(f) "
                f"WHERE {W} AND {NOBP} AND f IS NOT NULL GROUP BY 1,2 ORDER BY 1,2")
    byf = collections.defaultdict(list)
    for r in daily:
        byf[r["f"]].append((date.fromisoformat(r["dt"]), r["rev"]))
    wins = []
    for f, rows in byf.items():
        cur = None
        for dt, rev in rows:
            if cur and (dt - cur[2]).days <= a.gap:
                cur[2] = dt; cur[3] += rev
            else:
                if cur:
                    wins.append(cur)
                cur = [f, dt, dt, rev]
        wins.append(cur)
    wins = [w for w in wins if w[3] >= a.min_rev]
    if not wins:
        raise SystemExit("没有窗口")

    vals = ", ".join(f"('{w[0]}', DATE '{w[1]}', DATE '{w[2]}')" for w in wins)
    sql = f"""
WITH w(f, d1, d2) AS (VALUES {vals}),
po AS (SELECT o.user_id, o.pay_price, d.iap_price, d.iap_id_name, date(o.partition_date) dt, CASE WHEN {NOBP} THEN {CASE} ELSE NULL END f
       FROM v1041.ods_user_order o JOIN v1041.dim_iap d ON d.iap_id=o.iap_id WHERE {W}),
m AS (SELECT w.f, w.d1, w.d2, sum(po.pay_price) rev, count(distinct po.user_id) buyers, count(*) orders,
        sum(CASE WHEN po.iap_price>=99 THEN po.pay_price ELSE 0 END) r_hi,
        sum(CASE WHEN po.iap_price>=20 AND po.iap_price<99 THEN po.pay_price ELSE 0 END) r_mid,
        sum(CASE WHEN po.iap_price<20 THEN po.pay_price ELSE 0 END) r_lo,
        max(po.iap_id_name) sample_name, count(distinct po.iap_id_name) n_names
      FROM w JOIN po ON po.f=w.f AND po.dt BETWEEN w.d1 AND w.d2 GROUP BY 1,2,3),
fp AS (SELECT w.f, w.d1, w.d2, count(distinct po.user_id) fest_payers, sum(po.pay_price) fest_rev
       FROM w JOIN po ON po.dt BETWEEN w.d1 AND w.d2 GROUP BY 1,2,3),
gp AS (SELECT w.f, w.d1, w.d2, count(distinct o.user_id) game_payers
       FROM w JOIN v1041.ods_user_order o ON o.pay_status=1
         AND o.partition_date BETWEEN cast(w.d1 AS varchar) AND cast(w.d2 AS varchar) GROUP BY 1,2,3)
SELECT m.f, m.d1, m.d2, m.rev, m.buyers, m.orders, m.r_hi, m.r_mid, m.r_lo, m.sample_name, m.n_names,
       fp.fest_payers, fp.fest_rev, gp.game_payers
FROM m JOIN fp ON fp.f=m.f AND fp.d1=m.d1 AND fp.d2=m.d2
       JOIN gp ON gp.f=m.f AND gp.d1=m.d1 AND gp.d2=m.d2
ORDER BY m.f, m.d1"""
    res = run(sql)
    json.dump(res, open(os.path.join(a.out, f"p2_window_arpc_{a.kind}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=str)

    agg = collections.defaultdict(list)
    print("形式 | 窗口 | 天 | 收入 | 占窗口节日盘 | 买家 | 买家人均 | 人均单 | $99+/$20-99/<$20 | 节日付费渗透 | 全游戏付费渗透 | 样例名(款数)")
    for r in res:
        d1, d2 = str(r["d1"]), str(r["d2"])
        days = (date.fromisoformat(d2) - date.fromisoformat(d1)).days + 1
        rev = r["rev"]; arpc = rev / r["buyers"]
        pf = r["buyers"] / r["fest_payers"]; pg = r["buyers"] / r["game_payers"]; sh = rev / r["fest_rev"]
        agg[r["f"]].append(dict(rev=rev, b=r["buyers"], arpc=arpc, pf=pf, pg=pg, sh=sh,
                                hi=r["r_hi"] / rev, lo=r["r_lo"] / rev, opb=r["orders"] / r["buyers"]))
        print(f"{r['f']} | {d1[2:]}~{d2[5:]} | {days} | ${rev / 1e3:.1f}k | {sh * 100:.1f}% | {r['buyers']} | ${arpc:.0f} | "
              f"{r['orders'] / r['buyers']:.1f} | {r['r_hi'] / rev * 100:.0f}/{r['r_mid'] / rev * 100:.0f}/"
              f"{r['r_lo'] / rev * 100:.0f}% | {pf * 100:.1f}% | {pg * 100:.1f}% | {r['sample_name']}({r['n_names']})")
    med = lambda xs: sorted(xs)[len(xs) // 2]
    print("\n== 形式汇总（各项为窗口中位数）")
    print("形式 | 窗口数 | 合计 | 单窗收入 | 占窗口节日盘 | 买家 | 买家人均 | 人均单 | 节日渗透 | 全游戏渗透 | $99+占 | <$20占")
    rows = sorted(agg.items(), key=lambda kv: -sum(x["rev"] for x in kv[1]))
    for f, xs in rows:
        g = lambda k: med([x[k] for x in xs])
        print(f"{f} | {len(xs)} | ${sum(x['rev'] for x in xs) / 1e3:.0f}k | ${g('rev') / 1e3:.1f}k | {g('sh') * 100:.1f}% | "
              f"{g('b'):.0f} | ${g('arpc'):.0f} | {g('opb'):.1f} | {g('pf') * 100:.1f}% | {g('pg') * 100:.1f}% | "
              f"{g('hi') * 100:.0f}% | {g('lo') * 100:.0f}%")


if __name__ == "__main__":
    main()
