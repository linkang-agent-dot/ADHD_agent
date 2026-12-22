# -*- coding: utf-8 -*-
"""
活动重复上线 → 重复付费补偿「查漏」四步（X3 数仓）

场景：同一个活动被部署成两份同时在线，玩家把同一档礼包买了两次。
补完之后要回答「名单还有没有漏的」，就跑这个。实例＝2026-09-04 周年福箱通行证 W1 BP。

用法（默认就是福箱 BP 那一案，换案子改 --iaps/--date）:
    python x3_dup_purchase_audit.py                          # 四步全跑
    python x3_dup_purchase_audit.py --iaps 130061,130062 --date 2026-09-04 --comp comp_uids.txt
    python x3_dup_purchase_audit.py --step 1                 # 只跑某步

四步:
  1 圈档位   orders>users 的 iap 才是被重复买的；orders==users 的档没事
  2 同档重复 GROUP BY server,user,iap HAVING count>1 → 该补的人全集，跟 --comp 求差
  3 验到账   ods_user_asset 里 reason_id='igame' 的行＝补偿真落地（金额跟 payload 对得上）
  4 混档候选 「一个高级+一个至尊」不是重复购买（正常行为，没出事故的期次里同样一半人这么买），
             但若两笔落在两份不同实例上也会损失一笔——订单表分不出来，只能出「事故窗口内的
             混档买家」候选名单，交客服/QA 按游戏侧每份实例的购买标记逐人核

三个坑（都实际踩过）:
  - query_trino.py 的 --limit 默认 100，静默截断；本脚本一律显式传 --limit
  - step2 的 GROUP BY 不能带 currency_type：同一人两笔可能一笔 usd 一笔 TOKEN，带上就各算 1 次漏人
  - 同族里可重复购买的包（钥匙包/直升等级包）天然 orders>>users，先用 dim_iap 的
    iap_type2='通行证BP' / iap_id_name_en 排除，别当成事故
"""
import io
import os
import re
import sys
import json
import argparse
import subprocess

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

QT = None
for _cand in (r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts\query_trino.py",
              r"C:\ADHD_agent\skills\ai-to-sql\scripts\query_trino.py"):
    if os.path.exists(_cand):
        QT = _cand
        break

_DBL = set("锟鍦銮閿鎴鐢氬瑙嗗鏄惧潃")


def _fix(x):
    """query_trino 吐的中文常是「UTF-8 被当 GBK 读」，只在检测到特征字时还原"""
    if not isinstance(x, str) or not any(c in _DBL for c in x):
        return x
    try:
        r = x.encode("gbk", "replace").decode("utf-8", "replace")
        return r if "\ufffd" not in r else x
    except Exception:
        return x


def q(sql, limit=2000):
    if QT is None:
        sys.exit("找不到 query_trino.py（ai-to-sql skill）")
    p = subprocess.run([sys.executable, QT, "--sql", sql, "--limit", str(limit),
                        "--datasource", "TRINO_HF"], capture_output=True)
    best = None
    for enc in ("utf-8", "gbk"):
        try:
            s = p.stdout.decode(enc)
        except Exception:
            continue
        if best is None or s.count("\ufffd") < best.count("\ufffd"):
            best = s
    m = re.search(r"\{.*\}\s*$", best or "", re.S)
    if not m:
        sys.exit("查询失败：" + (best or "")[:500])
    d = json.loads(m.group(0))
    if "error" in d:
        sys.exit("SQL 错误：" + _fix(str(d["error"]))[:800])
    return [{k: _fix(v) for k, v in row.items()} for row in d["data"]]


def inlist(xs):
    return ",".join("'{}'".format(x) for x in xs)


def step1(iaps, d0, d1):
    print("\n=== 1 圈档位（orders>users 的才是被重复买的） ===")
    rows = q("""SELECT iap_id, currency_type, count(*) orders, count(distinct user_id) users
                FROM v1090.ods_user_order
                WHERE partition_date BETWEEN '{d0}' AND '{d1}' AND pay_status=1
                  AND iap_id IN ({ids}) GROUP BY 1,2 ORDER BY 1,2""".format(d0=d0, d1=d1, ids=inlist(iaps)))
    for r in rows:
        extra = int(r["orders"]) - int(r["users"])
        tail = "  <== 多 {} 笔".format(extra) if extra else ""
        print("  iap {:>8} {:>6}  orders={:>4} users={:>4}{}".format(
            r["iap_id"], r["currency_type"], r["orders"], r["users"], tail))
    return rows


def step2(iaps, d0, d1, comp):
    print("\n=== 2 同档重复买家全集（不按币种分组！） ===")
    rows = q("""SELECT server_id, user_id, iap_id, count(*) cnt,
                       array_join(array_agg(distinct currency_type),',') cur,
                       min(created_at) t1, max(created_at) t2
                FROM v1090.ods_user_order
                WHERE partition_date BETWEEN '{d0}' AND '{d1}' AND pay_status=1
                  AND iap_id IN ({ids})
                GROUP BY 1,2,3 HAVING count(*)>1 ORDER BY 1,2,3""".format(d0=d0, d1=d1, ids=inlist(iaps)))
    users = sorted({(r["server_id"], r["user_id"]) for r in rows})
    print("  重复行 {}，涉及 {} 人".format(len(rows), len(users)))
    for r in rows:
        print("    {}/{} iap={} x{} {} {}~{}".format(
            r["server_id"], r["user_id"], r["iap_id"], r["cnt"], r["cur"], r["t1"][5:19], r["t2"][5:19]))
    if comp:
        miss = [u for u in users if u[1] not in comp]
        extra = sorted(comp - {u[1] for u in users})
        print("\n  [!] 重复买了但没补 = {} 人: {}".format(len(miss), miss if miss else "无"))
        print("  [?] 补了但查不到重复 = {} 人: {}".format(len(extra), extra if extra else "无"))
    return users


def step3(users, assets, d0, d1):
    print("\n=== 3 验补偿到账（reason_id='igame'） ===")
    if not users:
        return
    rows = q("""SELECT server_id, user_id, asset_id, sum(TRY_CAST(change_count AS bigint)) amt,
                       min(created_at) t1
                FROM v1090.ods_user_asset
                WHERE partition_date BETWEEN '{d0}' AND '{d1}' AND change_type='1'
                  AND lower(reason_id)='igame' AND user_id IN ({uids})
                  AND asset_id IN ({assets})
                GROUP BY 1,2,3 ORDER BY 1,2""".format(
        d0=d0, d1=d1, uids=inlist([u[1] for u in users]), assets=inlist(assets)))
    got = {(r["server_id"], r["user_id"]) for r in rows}
    for r in rows:
        print("    {}/{} {} +{} {}".format(r["server_id"], r["user_id"], r["asset_id"], r["amt"], r["t1"][5:19]))
    nog = [u for u in users if u not in got]
    print("  查不到补偿到账 = {} 人: {}".format(len(nog), nog if nog else "无"))


def step4(iaps, date, cutoff):
    """混档候选：两档各买一次、且两笔都在事故窗口内的人"""
    if len(iaps) < 2:
        return []
    a, b = iaps[0], iaps[1]
    print("\n=== 4 混档候选（各买一次 {}+{}，且两笔都在 {} 前） ===".format(a, b, cutoff))
    rows = q("""WITH x AS (
                  SELECT server_id, user_id, max(currency_type) cur,
                    min(CASE WHEN iap_id='{a}' THEN created_at END) ta,
                    min(CASE WHEN iap_id='{b}' THEN created_at END) tb
                  FROM v1090.ods_user_order
                  WHERE partition_date='{d}' AND pay_status=1 AND iap_id IN ('{a}','{b}')
                  GROUP BY 1,2
                  HAVING sum(CASE WHEN iap_id='{a}' THEN 1 ELSE 0 END)=1
                     AND sum(CASE WHEN iap_id='{b}' THEN 1 ELSE 0 END)=1)
                SELECT server_id, user_id, cur,
                  format_datetime(least(ta,tb),'HH:mm:ss') t1,
                  format_datetime(greatest(ta,tb),'HH:mm:ss') t2,
                  date_diff('second', least(ta,tb), greatest(ta,tb)) gap
                FROM x WHERE greatest(ta,tb) <= TIMESTAMP '{d} {c}' ORDER BY 4""".format(
        a=a, b=b, d=date, c=cutoff))
    print("  候选 {} 人（混档本身是正常行为，必须交客服按游戏侧每份实例的购买标记逐人核，别一刀切全补）".format(len(rows)))
    for r in rows:
        print("    {}/{:>9} {:>6} {}~{} 间隔{}s".format(
            r["server_id"], r["user_id"], r["cur"], r["t1"], r["t2"], r["gap"]))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--iaps", default="130061,130062", help="该模块全部付费档位 iap（逗号分隔）")
    ap.add_argument("--date", default="2026-09-04", help="事故当天")
    ap.add_argument("--until", default=None, help="重复窗口结束日（默认=事故当天）")
    ap.add_argument("--cutoff", default="11:00:00", help="step4 用：重复实例被下线的时刻")
    ap.add_argument("--assets", default="Item_52003,Item_1700", help="step3 验的补偿道具 asset_id")
    ap.add_argument("--comp", default=None, help="已补名单文件（每行一个 uid，或 server/uid）")
    ap.add_argument("--step", default="1,2,3,4")
    a = ap.parse_args()

    iaps = [x.strip() for x in a.iaps.split(",") if x.strip()]
    d0, d1 = a.date, (a.until or a.date)
    steps = {s.strip() for s in a.step.split(",")}
    comp = set()
    if a.comp:
        for line in io.open(a.comp, encoding="utf-8"):
            t = line.strip().split("/")[-1].split(",")[0].strip()
            if t.isdigit():
                comp.add(t)
        print("已补名单载入 {} 人".format(len(comp)))

    users = []
    if "1" in steps:
        step1(iaps, d0, d1)
    if "2" in steps:
        users = step2(iaps, d0, d1, comp)
    if "3" in steps and users:
        step3(users, [x.strip() for x in a.assets.split(",")], d0, d1)
    if "4" in steps:
        step4(iaps, a.date, a.cutoff)


if __name__ == "__main__":
    main()
