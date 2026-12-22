"""12-22 典藏定价取数：①老虎机一期冲到 3000/5000（送星璃传说/至尊）实际花费 ②有效币/$ ③耗币分布 ④四位至尊持有人数（按进阶碎片被消耗）"""
import json, collections
from fetch import q, FESTS, BF, inl
F = FESTS["黑五"]; SV = F['sv']; L = []
PD = "partition_date BETWEEN '2026-11-29' AND '2026-12-08'"
cons = q(f"""SELECT user_id uid, sum(CASE WHEN change_type='2' THEN CAST(change_count AS BIGINT) ELSE 0 END) used,
 sum(CASE WHEN change_type='1' THEN CAST(change_count AS BIGINT) ELSE 0 END) got
 FROM v1090.ods_user_asset WHERE asset_id='Item_3791001' AND {PD} AND TRY_CAST(server_id AS INTEGER) IN ({SV}) GROUP BY 1""", 60000)
U = {r['uid']: (int(r['used'] or 0), int(r['got'] or 0)) for r in cons}
mods = {"星璃老虎机·连锁": "连锁", "星璃老虎机·锚点": "锚点", "星璃老虎机通行证": "通行证"}
iaps = {p: mods[md] for p, md in BF["pack_module"].items() if md in mods}
od = q(f"""SELECT user_id uid, iap_id, round(sum(pay_price),2) a FROM v1090.ods_user_order WHERE pay_status=1 AND actual_charge>0
 AND iap_id IN ({inl(iaps)}) AND TRY_CAST(server_id AS INTEGER) IN ({SV}) AND {PD} GROUP BY 1,2""", 60000)
pay = collections.defaultdict(float); bym = collections.Counter()
for r in od: pay[r['uid']] += float(r['a']); bym[iaps[r['iap_id']]] += float(r['a'])
L.append(f"老虎机一期：转动 {len(U)} 人，老虎机礼包付费 {len(pay)} 人 ${sum(pay.values()):,.0f}（" + " / ".join(f"{k} ${v:,.0f}" for k, v in bym.most_common()) + "）")
got_pay = sum(U[u][1] for u in pay if u in U)
L.append(f"付费者共获币 {got_pay:,}，老虎机礼包花 ${sum(pay.values()):,.0f} → 有效 {got_pay/max(1,sum(pay.values())):.1f} 币/$（含送币、累充、签到，锚点标价 5 币/$）")
def pct(xs, p): xs = sorted(xs); return xs[min(len(xs)-1, int(len(xs)*p))] if xs else 0
for th in (3000, 5000, 7500, 10000, 15000, 20000):
    us = [u for u in U if U[u][0] >= th]; ps = [pay.get(u, 0) for u in us]
    L.append(f"耗币 ≥{th:>5}：{len(us):>4} 人 · 老虎机礼包花费 P25 ${pct(ps,.25):,.0f} / 中位 ${pct(ps,.5):,.0f} / P75 ${pct(ps,.75):,.0f} · 零付费 {sum(p==0 for p in ps)} 人")
top = sorted((U[u][0] for u in U), reverse=True)
L.append("耗币头部：第1 {} · 第5 {} · 第10 {} · 第20 {} · 第50 {} · 第100 {}".format(*[top[i-1] if len(top)>=i else 0 for i in (1,5,10,20,50,100)]))
# 至尊持有：进阶碎片第一件被消耗的人数（全服，07-01 起）
SUP = {"柳柳 101402": "5301411", "凌霜 104303": "5304311", "艾琳娜 104703": "5304711", "星璃 104404": "5304411"}
for k, it in SUP.items():
    r = q(f"""SELECT count(DISTINCT user_id) n FROM v1090.ods_user_asset WHERE asset_id='Item_{it}' AND change_type='2'
     AND partition_date BETWEEN '2026-07-01' AND '2026-12-21'""", 10)
    L.append(f"至尊进阶（消耗碎片 {it}）· {k}：{r[0]['n']} 人")
open("collect_cost_1222_output.txt", "w", encoding="utf-8").write("\n".join(L)); print("\n".join(L))
