# -*- coding: utf-8 -*-
"""
X3 周年福箱 结算后全量（兑换商店 + 真实排行榜 + 活动线付费）
换期复用：改 CFG 里的 AO/ContentID/窗口/SKU 即可（池2=101032/1347）

两个关键口径（2026-09-16 用户纠正后补齐）：
1) 排行榜名次段：不靠"按花费排序当代理"，用 09-14 结算发奖的加速道具数量
   (Item_11015 的 change_count) 反推——8 个名次段配了 8 种互不相同的数量，是唯一指纹。
2) **付费必须给"福箱线自己的付费"，不能只给玩家的全游戏付费**：
   榜上 54 人窗口内买了 668 个不同 SKU，福箱线只占其中 44%，
   拿全游戏付费当"活动付费"会把数字放大一倍以上。
   SKU 清单靠"扫 Reward 表里含钥匙 1226 的组 → 反查 Pack.Content(col13)"现扫得到，禁硬抄。
"""
import json, os, subprocess, sys

SCRIPTS = r"C:\ADHD_agent\.agents\skills\ai-to-sql\scripts"
TSV     = r"C:\x3\gdconfig-df\tsv"

CFG = dict(
    name       = "周年福箱 池1(凌霜) W1-W2",
    ao         = "101346",          # 兑换商店所在 AO(周年珍宝集市期1)
    exchange_cid = "1346",          # ActvExchange.ContentID
    medal      = "Item_1227",       # 兑换货币(周年纪念勋章)
    key        = "Item_1226",       # 开箱消耗(周年庆典钥匙)
    key_item   = "1226",
    d1         = "2026-09-04",
    d2         = "2026-09-14",      # 福箱池1 实际最后一天(09-14 结算发奖)
    settle_day = "2026-09-14",
    rank_probe = "Item_11015",      # 名次段指纹道具(3小时建造加速)
    rank_mail  = "1000018",         # RankCfg 2010 的 MailTemplate
    rank_tiers = {30:"No.1", 25:"No.2", 20:"No.3", 15:"No.4-5", 11:"No.6-10",
                  7:"No.11-20", 5:"No.21-50", 3:"No.51-100"},
    rank_cap   = {30:1, 25:1, 20:1, 15:2, 11:5, 7:10, 5:30, 3:50},
    # 福箱线 SKU 三层（窗口内在售的；W3/W4 的每日礼包 800020-034 落在窗口外故不计）
    sku_core   = ["130063","130064","130065","130066","130067",          # 钥匙锚点(无限购)
                  "211110","211112","211114","211116","211118","211120", # 连锁付费档
                  "211130","211133"],                                    # 限时抢购钥匙档
    sku_bp     = ["130061","130062"],                                    # 福箱通行证 高级/至尊
    sku_bundle = ["800015","800016","800017","800018","800019",          # 周年每日礼包 W1
                  "211145","211146","211147"],                           # 装饰特惠(顺带给钥匙)
    # 报表分族（比三层更细；"核心钥匙包"内部锚点/连锁/抢购的行为差别很大，必须分开看）
    families   = [["锚点·无限购", ["130063","130064","130065","130066","130067"]],
                  ["连锁·有限购", ["211110","211112","211114","211116","211118","211120"]],
                  ["限时抢购",   ["211130","211133"]],
                  ["福箱通行证", ["130061","130062"]],
                  ["每日礼包W1", ["800015","800016","800017","800018","800019"]],
                  ["装饰特惠",   ["211145","211146","211147"]]],
)


def sql(q, limit=500):
    p = subprocess.run([sys.executable, "query_trino.py", "--datasource", "TRINO_HF",
                        "--sql", q, "--limit", str(limit)],
                       cwd=SCRIPTS, capture_output=True)
    d = json.loads(p.stdout.decode("utf-8", "replace"))
    if "error" in d:
        raise RuntimeError(d["error"])
    return d["data"]


def qlist(xs):
    return ",".join("'%s'" % x for x in xs)


def read_exchange_slots():
    """从 tsv 现读兑换位定义(禁硬编码)"""
    path = os.path.join(TSV, "ActvExchange__ActvExchange.tsv")
    slots = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            c = line.rstrip("\n").split("\t")
            if len(c) > 9 and c[1] == CFG["exchange_cid"] and c[0].isdigit():
                slots[c[0]] = dict(item=c[3], name=c[4], qty=int(c[5] or 1),
                                   price=int(c[7] or 0), limit=int(c[8] or 0))
    return slots


def scan_key_packs():
    """现扫：Reward 组含钥匙 → 反查 Pack.Content(col13)，出 {packID: 钥匙数}"""
    rw = {}
    for line in open(os.path.join(TSV, "Reward__Reward.tsv"), encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) > 5 and c[0].isdigit() and c[1].isdigit():
            rw.setdefault(c[1], []).append((c[3], c[5]))
    grp = {g: sum(int(n or 0) for i, n in v if i == CFG["key_item"]) for g, v in rw.items()
           if any(i == CFG["key_item"] for i, n in v)}
    packs = {}
    for line in open(os.path.join(TSV, "Pack__Pack.tsv"), encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) > 20 and c[0].isdigit() and len(c[0]) >= 4 and c[13] in grp:
            packs[c[0]] = dict(note=c[2], usd=c[6].strip(), keys=grp[c[13]],
                               ison=c[12], buycount=c[20])
    return packs


def main():
    W = "partition_date>='%s' AND partition_date<='%s'" % (CFG["d1"], CFG["d2"])
    core, bp, bundle = CFG["sku_core"], CFG["sku_bp"], CFG["sku_bundle"]
    allsku = core + bp + bundle
    r = {}

    # ① 兑换商店：reason_sub_id = '<AO>_<兑换位ID>'，可精确拆到每个位
    r["exchange"] = sql("""
        SELECT reason_sub_id, count(*) tx, count(distinct user_id) users,
               count(distinct server_id) servers, sum(change_count) medals
        FROM iceberg.v1090.ods_user_asset
        WHERE asset_id='%s' AND change_type='2' AND reason_id='activity_exchange' AND %s
        GROUP BY reason_sub_id ORDER BY medals DESC""" % (CFG["medal"], W))

    # ② 勋章收支全景(判沉淀率)
    r["medal_flow"] = sql("""
        SELECT change_type, reason_id, count(distinct user_id) users, sum(change_count) amt
        FROM iceberg.v1090.ods_user_asset
        WHERE asset_id='%s' AND %s GROUP BY 1,2 ORDER BY amt DESC""" % (CFG["medal"], W))

    # ③ 开箱总盘(1 把钥匙/次 ⇒ 消耗量 = 开箱次数)
    r["opens"] = sql("""
        SELECT count(distinct user_id) openers, count(distinct server_id) servers,
               sum(change_count) opens
        FROM iceberg.v1090.ods_user_asset
        WHERE asset_id='%s' AND change_type='2' AND reason_id='activity_crafting' AND %s"""
        % (CFG["key"], W))

    # ④ 真实榜段 × 付费(福箱线三层 + 全游戏) × 开箱
    r["rank"] = sql("""
        WITH rankers AS (
          SELECT user_id, max(change_count) tier FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(probe)s' AND reason_id='Mail' AND reason_sub_id='%(mail)s'
            AND partition_date='%(sd)s' GROUP BY user_id
        ), pay AS (
          SELECT user_id, sum(pay_price) usd,
                 sum(CASE WHEN iap_id IN (%(core)s) THEN pay_price ELSE 0 END) core,
                 sum(CASE WHEN iap_id IN (%(bp)s) THEN pay_price ELSE 0 END) bp,
                 sum(CASE WHEN iap_id IN (%(bundle)s) THEN pay_price ELSE 0 END) bundle
          FROM iceberg.v1090.ods_user_order WHERE %(w)s GROUP BY user_id
        ), box AS (
          SELECT user_id, sum(change_count) opens FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(key)s' AND change_type='2' AND reason_id='activity_crafting' AND %(w)s
          GROUP BY user_id
        ), keys AS (
          SELECT user_id,
                 sum(CASE WHEN reason_id='buy_gift' THEN change_count ELSE 0 END) bought,
                 sum(change_count) got
          FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(key)s' AND change_type='1' AND %(w)s GROUP BY user_id
        )
        SELECT r.tier, count(*) users,
               round(sum(coalesce(p.usd,0)),2)    all_usd,
               round(sum(coalesce(p.core,0)),2)   core_usd,
               round(sum(coalesce(p.bp,0)),2)     bp_usd,
               round(sum(coalesce(p.bundle,0)),2) bundle_usd,
               round(max(coalesce(p.core,0)+coalesce(p.bp,0)+coalesce(p.bundle,0)),2) max_box_usd,
               round(min(coalesce(p.core,0)+coalesce(p.bp,0)+coalesce(p.bundle,0)),2) min_box_usd,
               sum(coalesce(b.opens,0)) opens, round(avg(coalesce(b.opens,0)),1) avg_opens,
               sum(coalesce(k.bought,0)) keys_bought, sum(coalesce(k.got,0)) keys_got
        FROM rankers r LEFT JOIN pay p ON r.user_id=p.user_id
                       LEFT JOIN box b ON r.user_id=b.user_id
                       LEFT JOIN keys k ON r.user_id=k.user_id
        GROUP BY r.tier ORDER BY r.tier DESC"""
        % dict(probe=CFG["rank_probe"], mail=CFG["rank_mail"], sd=CFG["settle_day"],
               key=CFG["key"], w=W, core=qlist(core), bp=qlist(bp), bundle=qlist(bundle)))

    # ⑤ 三人群付费对照(全游戏口径)
    r["cohort"] = sql("""
        WITH rankers AS (
          SELECT distinct user_id FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(probe)s' AND reason_id='Mail' AND reason_sub_id='%(mail)s'
            AND partition_date='%(sd)s'
        ), openers AS (
          SELECT distinct user_id FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(key)s' AND change_type='2' AND reason_id='activity_crafting' AND %(w)s
        ), pay AS (
          SELECT user_id, sum(pay_price) usd FROM iceberg.v1090.ods_user_order
          WHERE %(w)s GROUP BY user_id
        )
        SELECT CASE WHEN r.user_id IS NOT NULL THEN 'A_rank'
                    WHEN o.user_id IS NOT NULL THEN 'B_open_norank'
                    ELSE 'C_no_open' END grp,
               count(*) payers, round(sum(p.usd),2) usd
        FROM pay p LEFT JOIN rankers r ON p.user_id=r.user_id
                   LEFT JOIN openers o ON p.user_id=o.user_id
        GROUP BY 1 ORDER BY 1"""
        % dict(probe=CFG["rank_probe"], mail=CFG["rank_mail"], sd=CFG["settle_day"],
               key=CFG["key"], w=W))

    # ⑥ 福箱线全服收入 + 榜上/榜下切分（活动线口径，判头部集中度用这个而不是全游戏口径）
    r["line_split"] = sql("""
        WITH rankers AS (
          SELECT distinct user_id FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(probe)s' AND reason_id='Mail' AND reason_sub_id='%(mail)s'
            AND partition_date='%(sd)s'
        ), o AS (
          SELECT user_id, iap_id, pay_price FROM iceberg.v1090.ods_user_order
          WHERE %(w)s AND iap_id IN (%(all)s)
        )
        SELECT CASE WHEN r.user_id IS NOT NULL THEN 'A_rank' ELSE 'B_other' END grp,
               count(distinct o.user_id) buyers, count(*) orders, round(sum(o.pay_price),2) usd
        FROM o LEFT JOIN rankers r ON o.user_id=r.user_id GROUP BY 1 ORDER BY 1"""
        % dict(probe=CFG["rank_probe"], mail=CFG["rank_mail"], sd=CFG["settle_day"],
               w=W, all=qlist(allsku)))

    # ⑦ 福箱线逐 SKU 成交（顺便判哪些档没投放出去：全服 0 笔）
    r["line_sku"] = sql("""
        SELECT iap_id, count(*) orders, count(distinct user_id) buyers,
               count(distinct server_id) servers, round(sum(pay_price),2) usd
        FROM iceberg.v1090.ods_user_order WHERE %s AND iap_id IN (%s)
        GROUP BY 1 ORDER BY 5 DESC""" % (W, qlist(allsku)))

    # ⑧ 钥匙来源全景(大盘 vs 榜上，判"买的还是白给的")
    r["key_src"] = sql("""
        SELECT reason_id, count(distinct user_id) users, sum(change_count) amt
        FROM iceberg.v1090.ods_user_asset
        WHERE asset_id='%s' AND change_type='1' AND %s GROUP BY 1 ORDER BY 3 DESC"""
        % (CFG["key"], W))

    # ⑨ 名次段 × 逐 SKU 交叉（"福箱线付费"再拆细：看每档被谁买走）
    r["tier_sku"] = sql("""
        WITH rankers AS (
          SELECT user_id, max(change_count) tier FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(probe)s' AND reason_id='Mail' AND reason_sub_id='%(mail)s'
            AND partition_date='%(sd)s' GROUP BY user_id)
        SELECT r.tier, o.iap_id, count(*) orders, count(distinct o.user_id) buyers,
               round(sum(o.pay_price),2) usd
        FROM iceberg.v1090.ods_user_order o JOIN rankers r ON o.user_id=r.user_id
        WHERE %(w)s AND o.iap_id IN (%(all)s)
        GROUP BY 1,2 ORDER BY 1 DESC, 5 DESC"""
        % dict(probe=CFG["rank_probe"], mail=CFG["rank_mail"], sd=CFG["settle_day"],
               w=W, all=qlist(allsku)), limit=2000)

    # ⑩ 逐名明细（按开箱次数降序 = 真实名次；已用段指纹验过 Top25 零错位）
    r["top_players"] = sql("""
        WITH rankers AS (
          SELECT user_id, max(change_count) tier FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(probe)s' AND reason_id='Mail' AND reason_sub_id='%(mail)s'
            AND partition_date='%(sd)s' GROUP BY user_id
        ), box AS (
          SELECT user_id, max(server_id) sid, sum(change_count) opens
          FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(key)s' AND change_type='2' AND reason_id='activity_crafting' AND %(w)s
          GROUP BY user_id
        ), keys AS (
          SELECT user_id, sum(CASE WHEN reason_id='buy_gift' THEN change_count ELSE 0 END) bought,
                 sum(change_count) got
          FROM iceberg.v1090.ods_user_asset
          WHERE asset_id='%(key)s' AND change_type='1' AND %(w)s GROUP BY user_id
        ), pay AS (
          SELECT user_id, round(sum(pay_price),2) usd,
            round(sum(CASE WHEN iap_id IN (%(anchor)s) THEN pay_price ELSE 0 END),2) anchor,
            round(sum(CASE WHEN iap_id IN (%(chain)s)  THEN pay_price ELSE 0 END),2) chain,
            round(sum(CASE WHEN iap_id IN (%(flash)s)  THEN pay_price ELSE 0 END),2) flash,
            round(sum(CASE WHEN iap_id IN (%(bp)s)     THEN pay_price ELSE 0 END),2) bp,
            round(sum(CASE WHEN iap_id IN (%(bundle)s) THEN pay_price ELSE 0 END),2) bundle
          FROM iceberg.v1090.ods_user_order WHERE %(w)s GROUP BY user_id
        )
        SELECT r.tier, b.sid, r.user_id, b.opens, k.bought, k.got,
               p.anchor, p.chain, p.flash, p.bp, p.bundle, p.usd
        FROM rankers r JOIN box b ON r.user_id=b.user_id
             LEFT JOIN keys k ON r.user_id=k.user_id LEFT JOIN pay p ON r.user_id=p.user_id
        ORDER BY b.opens DESC"""
        % dict(probe=CFG["rank_probe"], mail=CFG["rank_mail"], sd=CFG["settle_day"],
               key=CFG["key"], w=W,
               anchor=qlist(CFG["families"][0][1]), chain=qlist(CFG["families"][1][1]),
               flash=qlist(CFG["families"][2][1]), bp=qlist(CFG["families"][3][1]),
               bundle=qlist(CFG["families"][4][1] + CFG["families"][5][1])), limit=200)

    r["slots"] = read_exchange_slots()
    r["key_packs"] = scan_key_packs()
    r["cfg"] = CFG
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "box_settle_raw.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    print("saved:", out)


if __name__ == "__main__":
    main()
