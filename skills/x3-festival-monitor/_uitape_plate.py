# -*- coding: utf-8 -*-
r"""节日日报通用模块：「UI plate：点击空置率与动线」（UITape，2026-12-21 加进圣诞监控）。

数据源＝超哥（Yuanchao Yao）做的客户端 UITape，不另做口径，照搬：
  - 口径：KB\产出-数据分析\X3_圣诞W1_UITape试点_20261207\口径统一.md
  - 整期巡检样板：KB\产出-数据分析\X3_黑五全期_UITape巡检_20261207\（03_screens_os / 06_hotspots 的写法）
  - 代码：x3-project origin/master client/Assets/Scripts/UITape/UITapeRecorder.cs、UITapeConfig.cs
表：Datain TRINO_HF v1090.ods_pb_user_event（event_name='ui_win' 每次关窗一行 / 'ui_tape' 逐次事件时间线），test_flag=0；
    OS 用 v1090.ods_user_login 近 4 天按账号取单一平台（跨端/模拟器/未知另列，不进 A/iOS 对比）；
    动线分 R 级用 v1090.dl_user_rlevel_all_info 快照 + ods_user_order 累充兜底（同日报 RCLASS）。
指标：死点率＝dead/(clk+rej+dead)；拒点 rej 单列（不算死点）；连点率＝rage>0 的上报行/上报行；卡顿率＝hitch>0 的上报行/上报行（单帧≥300ms）。
      「空点访问率」＝dead>0 的上报行/上报行（UITape 价值汇报里全游戏基线 3.96% 用的是这个叫法，本节同时列）。
时间：UTC 日切（北京 D 08:00 ~ D+1 08:00），与日报其余部分一致。UITape 没有业务服字段 → 是全服采样玩家，不是日报那 92 服。
动线：ui_tape 里同一玩家、同一 PB 会话内，窗口 W(出现)→该窗口 C(生效点击)/子窗口 W(来自该窗口)→X(关闭) 为一次进入；
      步骤标签＝点击节点路径末两段（去序号），子窗口记「开:窗口名」。只看板块自身的点击，子窗口里的点击不展开。
缓存：已完整的 UTC 日查一次就落盘（_uitape_plate_cache_<节日>.json），当天未完的日每 3 小时最多重查一次。
失败只打日志、原样返回 html（不拖垮日报）。
用法（日报脚本写文件前两行）：
    from _uitape_plate import inject_uitape
    html = inject_uitape(html, query, d0_ts=LAUNCH_TS, end_ts=FESTIVAL_END_TS, plates=UITAPE_PLATES, name=FESTIVAL_NAME)
换节日：换 plates（窗口类、玩家可见名、对应活动 cfg、是否复用模板）；BENCH_DIR 换成上一节日的整期巡检目录。
"""
import csv, glob, html as _h, json, os, re, time
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
KB = r"C:\ADHD_agent\KB"
BENCH_NAME = "黑五"
BENCH_DIR = os.path.join(KB, "产出-数据分析", "X3_黑五全期_UITape巡检_20261207")
HOTFIX_DIR = os.path.join(KB, "_自动流水", "服务器热更")
DECK_BASELINE = 3.96   # UITape 价值汇报：全游戏空点访问率基线
REFRESH_OPEN_DAY_S = 3 * 3600
OS2 = ("android", "ios")
RB = ["超R", "大R", "中R", "小R", "非R"]


def _sq(xs):
    for x in xs:
        assert re.fullmatch(r"[A-Za-z0-9_]+", x), x
    return ",".join(f"'{x}'" for x in xs)


def _days(d0_ts, end_ts, now):
    """节日 UTC 日列表 [(D, 是否已完整)]。北京 D 08:00 = UTC D 00:00。"""
    d0 = datetime.strptime(d0_ts[:10], "%Y-%m-%d")
    endb = datetime.strptime(end_ts, "%Y-%m-%d %H:%M:%S")
    out, d = [], d0
    while d + timedelta(hours=8) < min(now, endb):
        close = d + timedelta(days=1, hours=8)
        out.append((d.strftime("%Y-%m-%d"), now >= close + timedelta(hours=1)))
        d += timedelta(days=1)
    return out


def _win(d):
    d1 = (datetime.strptime(d, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    l0 = (datetime.strptime(d, "%Y-%m-%d") - timedelta(days=3)).strftime("%Y-%m-%d")
    return d1, l0


# ---------------- SQL ----------------
def sql_screens(d, wins, t0=None, t1=None):
    """界面指标：窗口 × OS × res_version（窗口外的全部归 __ALL_OTHER__ 当全游戏基线）。
    rv='*' 行是 (窗口, OS) 合计（人数去重准确）。t0/t1 给了就用北京时间窗（热更前后对比）。"""
    d1, l0 = _win(d)
    if t0:
        p0 = (datetime.strptime(t0[:10], "%Y-%m-%d") - timedelta(days=0)).strftime("%Y-%m-%d")
        p1 = (datetime.strptime(t1[:10], "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
        rng = f"partition_date BETWEEN '{p0}' AND '{p1}' AND created_at >= TIMESTAMP '{t0}' AND created_at < TIMESTAMP '{t1}'"
        l0 = (datetime.strptime(t0[:10], "%Y-%m-%d") - timedelta(days=3)).strftime("%Y-%m-%d")
        lend, lcut = p1, t1
    else:
        rng = f"partition_date BETWEEN '{d}' AND '{d1}' AND created_at >= TIMESTAMP '{d} 08:00:00' AND created_at < TIMESTAMP '{d1} 08:00:00'"
        lend, lcut = d1, f"{d1} 08:00:00"
    return f"""
WITH w AS (
 SELECT user_id, json_extract_scalar(json_attrs,'$.win') AS win0,
   coalesce(json_extract_scalar(json_attrs,'$.res_version'),'') AS rv0, created_at,
   try_cast(json_extract_scalar(json_attrs,'$.clk') AS bigint) AS clk,
   try_cast(json_extract_scalar(json_attrs,'$.rej') AS bigint) AS rej,
   try_cast(json_extract_scalar(json_attrs,'$.dead') AS bigint) AS dead,
   try_cast(json_extract_scalar(json_attrs,'$.rage') AS bigint) AS rage,
   try_cast(json_extract_scalar(json_attrs,'$.hitch') AS bigint) AS hitch
 FROM v1090.ods_pb_user_event
 WHERE {rng} AND event_name='ui_win' AND test_flag=0
), l AS (
 SELECT user_id, array_agg(DISTINCT lower(platform)) FILTER (WHERE platform IS NOT NULL AND platform<>'') AS platforms,
   count_if(coalesce(is_simulator,0)=1) AS sim
 FROM v1090.ods_user_login WHERE partition_date BETWEEN '{l0}' AND '{lend}' AND created_at < TIMESTAMP '{lcut}' GROUP BY 1
), a AS (
 SELECT CASE WHEN win0 IN ({_sq(wins)}) THEN win0 ELSE '__ALL_OTHER__' END AS win,
  CASE WHEN win0 IN ({_sq(wins)}) THEN rv0 ELSE '' END AS rv, w.user_id, created_at, clk, rej, dead, rage, hitch,
  CASE WHEN sim>0 THEN 'simulator_seen' WHEN cardinality(platforms)>1 THEN 'mixed'
   WHEN cardinality(platforms)=1 AND element_at(platforms,1) IN ('android','ios') THEN element_at(platforms,1) ELSE 'unknown' END AS os
 FROM w LEFT JOIN l ON w.user_id=l.user_id
 WHERE clk IS NOT NULL AND rej IS NOT NULL AND dead IS NOT NULL AND rage IS NOT NULL AND hitch IS NOT NULL
)
SELECT win, os, coalesce(rv,'*') AS rv, count(*) AS win_rows, count(DISTINCT user_id) AS users,
 count_if(dead>0) AS dead_rows, count_if(rage>0) AS rage_rows, count_if(hitch>0) AS hitch_rows,
 sum(clk+rej+dead) AS taps, sum(rej) AS rejects, sum(dead) AS dead_taps, cast(min(created_at) AS varchar) AS first_at
FROM a GROUP BY GROUPING SETS ((win, os, rv), (win, os))
"""


def _tape_base(d, wins):
    d1, _ = _win(d)
    return f"""
 SELECT user_id, session_id, json_extract_scalar(json_attrs,'$.text') AS txt
 FROM v1090.ods_pb_user_event
 WHERE partition_date BETWEEN '{d}' AND '{d1}' AND created_at >= TIMESTAMP '{d} 08:00:00' AND created_at < TIMESTAMP '{d1} 08:00:00'
   AND event_name='ui_tape' AND test_flag=0 AND regexp_like(json_attrs, '{"|".join(wins)}')"""


def sql_hotspots(d, wins):
    """死点 D / 拒点 R / 连点 Q 的节点路径聚合（10×10 坐标格，原点左下，0~1000 归一化）。每窗口每类前 10。"""
    return f"""
WITH t AS ({_tape_base(d, wins)}
), l AS (SELECT user_id, split(line, chr(9)) AS f FROM t CROSS JOIN UNNEST(split(txt, chr(10))) AS u(line)
), n AS (
 SELECT user_id, element_at(f,2) AS typ, element_at(f,3) AS win,
  coalesce(nullif(regexp_replace(element_at(f,4),'\\[\\d+\\]|#\\d+|\\d+$','#'),''),'[empty]') AS path,
  CASE element_at(f,2) WHEN 'D' THEN element_at(f,5) WHEN 'R' THEN element_at(f,7) ELSE '' END AS pos,
  CASE element_at(f,2) WHEN 'R' THEN element_at(f,6) WHEN 'D' THEN coalesce(element_at(f,7),'') ELSE '' END AS detail
 FROM l WHERE element_at(f,2) IN ('D','R','Q') AND element_at(f,3) IN ({_sq(wins)})
), g AS (
 SELECT *, least(9, try_cast(element_at(split(pos,','),1) AS integer)/100) AS gx,
           least(9, try_cast(element_at(split(pos,','),2) AS integer)/100) AS gy FROM n
), c AS (
 SELECT win, typ, path, detail, count(*) AS events, count(DISTINCT user_id) AS users,
   approx_percentile(try_cast(element_at(split(pos,','),1) AS integer), 0.5) AS x50,
   approx_percentile(try_cast(element_at(split(pos,','),2) AS integer), 0.5) AS y50,
   json_format(cast(histogram(cast(gx AS varchar)||','||cast(gy AS varchar)) AS json)) AS grid
 FROM g GROUP BY 1,2,3,4 HAVING count(DISTINCT user_id) >= 5
), r AS (SELECT *, row_number() OVER (PARTITION BY win, typ ORDER BY users DESC, events DESC) AS rk FROM c)
SELECT win, typ, path, detail, events, users, x50, y50, grid FROM r WHERE rk <= 10
"""


def sql_flows(d, wins):
    """点击动线：每次进入板块后的点击序列。S 行＝步骤漏斗与步间耗时（毫秒和），P 行＝前 3 步路径（每板块 Top 15 路径 × R 级）。"""
    d1, _ = _win(d)
    W = _sq(wins)
    return f"""
WITH t AS ({_tape_base(d, wins)}
), l AS (SELECT user_id, session_id, split(line, chr(9)) AS f FROM t CROSS JOIN UNNEST(split(txt, chr(10))) AS u(line)
), e AS (
 SELECT user_id, session_id, try_cast(element_at(f,1) AS bigint) AS ms, element_at(f,2) AS typ, element_at(f,3) AS w,
   element_at(f,4) AS p4, element_at(f,6) AS frm
 FROM l WHERE element_at(f,2) IN ('W','C','X')
), k AS (
 SELECT user_id, session_id, ms,
  CASE WHEN typ='W' AND w IN ({W}) THEN 'open' WHEN typ='C' AND w IN ({W}) THEN 'click'
       WHEN typ='X' AND w IN ({W}) THEN 'close' WHEN typ='W' AND frm IN ({W}) THEN 'child' END AS kind,
  CASE WHEN typ='W' AND frm IN ({W}) AND w NOT IN ({W}) THEN frm ELSE w END AS plate,
  CASE WHEN typ='C' THEN array_join(slice(split(regexp_replace(p4,'\\[\\d+\\]|#\\d+|\\d+$','#'),'/'), -2, 2),'/')
       WHEN typ='W' THEN '开:'||w ELSE '' END AS lab
 FROM e WHERE ms IS NOT NULL
), v AS (
 SELECT *, sum(CASE WHEN kind='open' THEN 1 ELSE 0 END) OVER (PARTITION BY user_id, session_id, plate ORDER BY ms, kind DESC ROWS UNBOUNDED PRECEDING) AS vid
 FROM k WHERE kind IS NOT NULL
), s AS (
 SELECT user_id, plate, session_id, vid,
  min(ms) FILTER (WHERE kind='open') AS t0, min(ms) FILTER (WHERE kind='close') AS t9,
  array_agg(lab ORDER BY ms) FILTER (WHERE kind IN ('click','child')) AS labs,
  array_agg(ms ORDER BY ms) FILTER (WHERE kind IN ('click','child')) AS mss
 FROM v WHERE vid > 0 GROUP BY 1,2,3,4
), s2 AS (
 SELECT s.*, coalesce(cardinality(labs),0) AS nc,
  CASE WHEN coalesce(cardinality(labs),0)=0 THEN '(没点就走)'
       ELSE array_join(slice(labs,1,3),' → ') || CASE WHEN cardinality(labs)>3 THEN ' → …' ELSE ' → 离开' END END AS path3
 FROM s WHERE t0 IS NOT NULL AND (t9 IS NULL OR t9 >= t0)
), r AS (
 SELECT s2.*, COALESCE(rl.rb, CASE WHEN lt.ltv >= 1500 THEN '超R' WHEN lt.ltv >= 500 THEN '大R' WHEN lt.ltv >= 50 THEN '中R' WHEN lt.ltv > 0 THEN '小R' ELSE '非R' END) AS rb
 FROM s2
 LEFT JOIN (SELECT user_id, CASE rlevel WHEN 'chaoR' THEN '超R' WHEN 'daR' THEN '大R' WHEN 'zhongR' THEN '中R' WHEN 'xiaoR' THEN '小R' ELSE '非R' END AS rb
            FROM v1090.dl_user_rlevel_all_info WHERE game_cd=1090
            AND partition_date=(SELECT max(partition_date) FROM v1090.dl_user_rlevel_all_info WHERE partition_date<='{d}')) rl ON rl.user_id=s2.user_id
 LEFT JOIN (SELECT user_id, sum(CASE WHEN currency_type='usd' THEN actual_charge ELSE pay_price END) AS ltv FROM v1090.ods_user_order
            WHERE pay_status=1 AND partition_date <= '{d1}' AND user_id IN (SELECT DISTINCT user_id FROM s2) GROUP BY 1) lt ON lt.user_id=s2.user_id
), pr AS (
 SELECT plate, path3, dense_rank() OVER (PARTITION BY plate ORDER BY cnt DESC, path3) AS rk
 FROM (SELECT plate, path3, count(*) AS cnt FROM r GROUP BY 1,2)
)
SELECT 'S' AS kind, plate, rb, '' AS path3, count(*) AS visits, count(DISTINCT user_id) AS users,
  count_if(nc>=1) AS n1, count_if(nc>=2) AS n2, count_if(nc>=3) AS n3, count_if(nc>=4) AS n4, count_if(nc>=5) AS n5,
  sum(CASE WHEN nc>=1 THEN element_at(mss,1)-t0 END) AS g1, sum(CASE WHEN nc>=2 THEN element_at(mss,2)-element_at(mss,1) END) AS g2,
  sum(CASE WHEN nc>=3 THEN element_at(mss,3)-element_at(mss,2) END) AS g3, sum(CASE WHEN nc>=4 THEN element_at(mss,4)-element_at(mss,3) END) AS g4,
  sum(CASE WHEN nc>=5 THEN element_at(mss,5)-element_at(mss,4) END) AS g5,
  count_if(t9 IS NOT NULL) AS closed, sum(t9-t0) AS dwell_sum
FROM r GROUP BY 2,3
UNION ALL
SELECT 'P', r.plate, rb, r.path3, count(*), count(DISTINCT user_id), 0,0,0,0,0, 0,0,0,0,0, 0,0
FROM r JOIN pr ON pr.plate=r.plate AND pr.path3=r.path3 WHERE pr.rk <= 15
GROUP BY 2,3,4
"""


# ---------------- 取数 + 缓存 ----------------
def _cache_path(name):
    return os.path.join(HERE, f"_uitape_plate_cache_{name}.json")


def _load(name):
    try:
        return json.load(open(_cache_path(name), encoding="utf-8"))
    except Exception:
        return {"days": {}, "events": {}}


def _save(name, c):
    p = _cache_path(name)
    json.dump(c, open(p + ".tmp", "w", encoding="utf-8"), ensure_ascii=False)
    os.replace(p + ".tmp", p)


def refresh(query, d0_ts, end_ts, wins, name, now=None, max_new_days=30):
    now = now or datetime.now()
    c = _load(name)
    sig = ",".join(sorted(wins))
    if c.get("wins_sig") != sig:          # 板块清单变了 → 全部重查
        c = {"days": {}, "events": {}, "wins_sig": sig}
    done = 0
    for d, complete in _days(d0_ts, end_ts, now):
        e = c["days"].get(d)
        if e and (e.get("complete") or (not complete and time.time() - e.get("at", 0) < REFRESH_OPEN_DAY_S)):
            continue
        if done >= max_new_days:
            break
        t = time.time()
        e = {"qa": query(sql_screens(d, wins), 100000), "qb": query(sql_hotspots(d, wins), 100000),
             "qc": query(sql_flows(d, wins), 100000), "complete": complete, "at": time.time()}
        c["days"][d] = e
        _save(name, c)
        done += 1
        print(f"[uitape] {d} complete={complete} qa={len(e['qa'])} qb={len(e['qb'])} qc={len(e['qc'])} {time.time() - t:.0f}s")
    # 服务器热更：KB\_自动流水\服务器热更\*\release-trace.json（env=gold），前后各 24h
    d0 = datetime.strptime(d0_ts, "%Y-%m-%d %H:%M:%S")
    endb = datetime.strptime(end_ts, "%Y-%m-%d %H:%M:%S")
    for f in sorted(glob.glob(os.path.join(HOTFIX_DIR, "*", "release-trace.json"))):
        try:
            j = json.load(open(f, encoding="utf-8"))
            if j.get("env") != "gold":
                continue
            t = datetime.fromisoformat(j["time"]).replace(tzinfo=None)   # 文件里是 +08:00
        except Exception:
            continue
        if not (d0 + timedelta(hours=24) <= t <= endb):
            continue
        key = j.get("batch_id") or os.path.basename(os.path.dirname(f))
        ev = c["events"].get(key)
        after_done = now >= t + timedelta(hours=25)
        if ev and (ev.get("complete") or time.time() - ev.get("at", 0) < REFRESH_OPEN_DAY_S):
            continue
        if now < t + timedelta(hours=2):
            continue
        fm = lambda x: x.strftime("%Y-%m-%d %H:%M:%S")
        a = min(now, t + timedelta(hours=24))
        ev = {"time": fm(t), "content": (j.get("content") or "")[:160], "scope": (j.get("scope") or "")[:80],
              "before": query(sql_screens(fm(t)[:10], wins, fm(t - timedelta(hours=24)), fm(t)), 100000),
              "after": query(sql_screens(fm(t)[:10], wins, fm(t), fm(a)), 100000),
              "after_h": round((a - t).total_seconds() / 3600, 1), "complete": after_done, "at": time.time()}
        c["events"][key] = ev
        _save(name, c)
        print(f"[uitape] 热更 {key} {ev['time']} after_h={ev['after_h']}")
    return c


# ---------------- 汇总 ----------------
def _z():
    return dict(win_rows=0, users=0, dead_rows=0, rage_rows=0, hitch_rows=0, taps=0, rejects=0, dead_taps=0)


def _add(a, r, users=True):
    for k in ("win_rows", "dead_rows", "rage_rows", "hitch_rows", "taps", "rejects", "dead_taps"):
        a[k] += int(r.get(k) or 0)
    if users:
        a["users"] += int(r.get("users") or 0)
    return a


def _pct(n, d):
    return None if not d else 100.0 * n / d


def _m(a):
    return dict(dead=_pct(a["dead_taps"], a["taps"]), deadrow=_pct(a["dead_rows"], a["win_rows"]),
                rage=_pct(a["rage_rows"], a["win_rows"]), hitch=_pct(a["hitch_rows"], a["win_rows"]))


def _bench():
    """上一节日（黑五）整期同界面：W1~W3 三段相加（上报行/点按可加，人数不可加）。"""
    out = {}
    try:
        for r in csv.DictReader(open(os.path.join(BENCH_DIR, "screen_metrics.csv"), encoding="utf-8-sig")):
            k = (r["win"], r["os"])
            a = out.setdefault(k, _z())
            _add(a, {x: r[x] for x in ("win_rows", "dead_rows", "rage_rows", "hitch_rows", "taps", "rejects", "dead_taps")}, users=False)
    except Exception as e:
        print(f"[uitape] 读黑五对照失败: {e}")
    return out


def _f(v, nd=2, suf="%"):
    return "—" if v is None else f"{v:.{nd}f}{suf}"


def _spark(vals, w=120, h=26, ref=None):
    pts = [(i, v) for i, v in enumerate(vals) if v is not None]
    if len(pts) < 2:
        return "<span style='color:#6b7280'>—</span>"
    hi = max([v for _, v in pts] + ([ref] if ref else [])) or 1
    n = max(len(vals) - 1, 1)
    xy = " ".join(f"{2 + i * (w - 4) / n:.1f},{h - 2 - v / hi * (h - 4):.1f}" for i, v in pts)
    refl = (f"<line x1='0' x2='{w}' y1='{h - 2 - ref / hi * (h - 4):.1f}' y2='{h - 2 - ref / hi * (h - 4):.1f}' "
            f"stroke='#6b7280' stroke-dasharray='3,3' stroke-width='1'/>") if ref else ""
    lx, ly = xy.split(" ")[-1].split(",")
    return (f"<svg width='{w}' height='{h}' style='vertical-align:middle'>{refl}<polyline points='{xy}' fill='none' stroke='#60a5fa' stroke-width='1.5'/>"
            f"<circle cx='{lx}' cy='{ly}' r='2' fill='#60a5fa'/></svg>")


def _grid_svg(grid_json, s=6):
    try:
        g = json.loads(grid_json) if grid_json else {}
    except Exception:
        g = {}
    if not g:
        return ""
    hi = max(g.values())
    cells = ""
    for k, v in g.items():
        x, y = (int(t) for t in k.split(","))
        cells += f"<rect x='{x * s}' y='{(9 - y) * s}' width='{s}' height='{s}' fill='#ef4444' fill-opacity='{0.15 + 0.85 * v / hi:.2f}'/>"
    return (f"<svg width='{10 * s}' height='{10 * s}' style='background:#1f2937;vertical-align:middle;border:1px solid #374151'>{cells}</svg>")


CSS = ("<style>.ut table{border-collapse:collapse;font-size:12.5px}.ut td,.ut th{padding:4px 6px;border-bottom:1px solid #1f2937}"
       ".ut th{color:#9ca3af;font-weight:500;text-align:left}.ut .r{text-align:right}.ut .hot{color:#ef4444;font-weight:700}"
       ".ut .ok{color:#22c55e}.ut .dim{color:#6b7280}.ut details{margin:6px 0}.ut summary{cursor:pointer;color:#e5e7eb}"
       ".ut .note{font-size:12px;color:#9ca3af;line-height:1.7;margin:4px 0 8px}.ut code{color:#fbbf24;font-size:11.5px}</style>")


def render(c, plates, name, now):
    days = sorted(c["days"])
    if not days:
        return ""
    comp = [d for d in days if c["days"][d].get("complete")]
    last = comp[-1] if comp else days[-1]
    bench = _bench()
    pn = {p[0]: p for p in plates}
    wins = [p[0] for p in plates]
    # 每日、每窗口、每 OS 的合计（rv='*' 行）
    daily = {}   # (d, win, os) -> agg
    rvagg = {}   # (win, os, rv) -> agg + first
    for d in days:
        for r in c["days"][d]["qa"]:
            if r["rv"] == "*":
                daily[(d, r["win"], r["os"])] = _add(_z(), r)
            else:
                k = (r["win"], r["os"], r["rv"])
                a = rvagg.setdefault(k, dict(_z(), first=r["first_at"]))
                _add(a, r, users=False)
                a["first"] = min(a["first"], r["first_at"] or a["first"])
    def tot(win, oss, ds):
        a = _z()
        for d in ds:
            for o in oss:
                if (d, win, o) in daily:
                    _add(a, daily[(d, win, o)], users=False)
        return a
    allos = ("android", "ios", "mixed", "simulator_seen", "unknown")
    # 全游戏基线：所有窗口（板块 + 其他）合计
    def game(ds, oss=allos):
        a = _z()
        for w in wins + ["__ALL_OTHER__"]:
            _add(a, tot(w, oss, ds), users=False)
        return a
    g_all = _m(game(days)); g_a = _m(game(days, ("android",))); g_i = _m(game(days, ("ios",)))
    g_daily = [_m(game([d]))["dead"] for d in days]

    # ---------- ① 界面体验表 ----------
    rows, unseen = "", []
    order = sorted(wins, key=lambda w: (pn[w][3] == "对照", pn[w][3] == "复用", -tot(w, allos, days)["taps"]))
    for w in order:
        _, vis, cfgs, kind = pn[w]
        A, I = _m(tot(w, ("android",), days)), _m(tot(w, ("ios",), days))
        T = tot(w, allos, days)
        if not T["win_rows"]:
            unseen.append(f"{_h.escape(vis)}<code>{w}</code>")
            continue
        ua = daily.get((days[-1], w, "android"), {}).get("users", 0); ui = daily.get((days[-1], w, "ios"), {}).get("users", 0)
        bA, bI = bench.get((w, "android")), bench.get((w, "ios"))
        bt = (f"{_f(_m(bA)['dead'])} / {_f(_m(bI)['dead'])}" if bA and bI else "<span class='dim'>无同界面</span>")
        sp = _spark([_m(tot(w, allos, [d]))["dead"] for d in days], ref=g_all["dead"])
        def hc(v, base):
            return "hot" if v is not None and base and v >= 2 * base and v >= 3 else ""
        tag = {"专属": "", "复用": "<span class='dim'>（复用模板，含非圣诞活动）</span>", "对照": "<span class='dim'>（通用对照）</span>"}[kind]
        rows += (f"<tr><td>{_h.escape(vis)}{tag}<div class='dim'><code>{w}</code> · {', '.join(cfgs) or '—'}</div></td>"
                 f"<td class='r'>{ua:,} / {ui:,}</td><td class='r'>{T['taps']:,}</td>"
                 f"<td class='r'><span class='{hc(A['dead'], g_a['dead'])}'>{_f(A['dead'])}</span> / <span class='{hc(I['dead'], g_i['dead'])}'>{_f(I['dead'])}</span></td>"
                 f"<td class='r'>{T['rejects']:,}</td><td class='r'>{_f(A['rage'])} / {_f(I['rage'])}</td>"
                 f"<td class='r'>{_f(A['hitch'])} / {_f(I['hitch'])}</td><td class='r'>{_f(_m(T)['deadrow'])}</td>"
                 f"<td class='r'>{bt}</td><td>{sp}</td></tr>")
    t1 = (f"<table><tr><th>板块（玩家可见名）<div class='dim'>窗口类 · 活动 cfg</div></th><th class='r'>{days[-1][5:]}{'' if c['days'][days[-1]].get('complete') else '（当天）'} 采样玩家<br>A / iOS</th>"
          f"<th class='r'>全期点按</th><th class='r'>死点率<br>A / iOS</th><th class='r'>拒点次数</th><th class='r'>连点率<br>A / iOS</th>"
          f"<th class='r'>卡顿率<br>A / iOS</th><th class='r'>空点访问率</th><th class='r'>{BENCH_NAME}同界面死点<br>A / iOS</th>"
          f"<th>死点率日走势<br><span class='dim'>虚线＝全游戏</span></th></tr>"
          f"<tr style='background:#111827'><td><b>全游戏基线</b><div class='dim'>所有窗口</div></td><td></td><td class='r'>{game(days)['taps']:,}</td>"
          f"<td class='r'><b>{_f(g_a['dead'])} / {_f(g_i['dead'])}</b></td><td></td><td class='r'>{_f(g_a['rage'])} / {_f(g_i['rage'])}</td>"
          f"<td class='r'>{_f(g_a['hitch'])} / {_f(g_i['hitch'])}</td><td class='r'>{_f(g_all['deadrow'])}<div class='dim'>汇报基线 {DECK_BASELINE}%</div></td>"
          f"<td></td><td>{_spark(g_daily)}</td></tr>{rows}"
          + (f"<tr><td colspan=10 class='dim'>还没有数据的板块（活动未开，开了自动出数）：{'、'.join(unseen)}</td></tr>" if unseen else "")
          + "</table>")

    # ---------- ② 死点热点 ----------
    qb = c["days"][last]["qb"]
    hs = ""
    by = {}
    for r in qb:
        by.setdefault(r["win"], []).append(r)
    rank = sorted(by, key=lambda w: -sum(int(r["events"]) for r in by[w] if r["typ"] == "D"))
    for w in rank[:12]:
        if w not in pn:
            continue
        D = [r for r in by[w] if r["typ"] == "D"][:5]
        R = [r for r in by[w] if r["typ"] == "R" and r["detail"] != "scrolled"][:3]
        Q = [r for r in by[w] if r["typ"] == "Q"][:3]
        if not (D or R or Q):
            continue
        tr = ""
        for r in D:
            tr += (f"<tr><td>死点</td><td><code>{_h.escape(r['path'][-90:])}</code>{' <span class=dim>(仅拖动回调)</span>' if r['detail'] == 'l' else ''}</td>"
                   f"<td class='r'>{int(r['events']):,}</td><td class='r'>{int(r['users']):,}</td><td class='r'>{r['x50']},{r['y50']}</td><td>{_grid_svg(r['grid'])}</td></tr>")
        for r in R:
            tr += (f"<tr><td>拒点<div class='dim'>{_h.escape(r['detail'] or '')}</div></td><td><code>{_h.escape(r['path'][-90:])}</code></td>"
                   f"<td class='r'>{int(r['events']):,}</td><td class='r'>{int(r['users']):,}</td><td class='r'>{r['x50']},{r['y50']}</td><td>{_grid_svg(r['grid'])}</td></tr>")
        for r in Q:
            tr += (f"<tr><td>连点</td><td><code>{_h.escape(r['path'][-90:])}</code></td><td class='r'>{int(r['events']):,}</td>"
                   f"<td class='r'>{int(r['users']):,}</td><td></td><td></td></tr>")
        hs += (f"<details{' open' if w == rank[0] else ''}><summary>{_h.escape(pn[w][1])} <code>{w}</code> · 死点事件 "
               f"{sum(int(r['events']) for r in by[w] if r['typ'] == 'D'):,}</summary><table><tr><th>类型</th><th>吞点击的节点路径</th>"
               f"<th class='r'>事件</th><th class='r'>玩家</th><th class='r'>中位坐标</th><th>落点（10×10，左下原点）</th></tr>{tr}</table></details>")

    # ---------- ③ 点击动线 ----------
    S, P = {}, {}
    for d in comp or days:
        for r in c["days"][d]["qc"]:
            if r["plate"] not in pn:
                continue
            if r["kind"] == "S":
                a = S.setdefault((r["plate"], r["rb"]), {k: 0 for k in ("visits", "n1", "n2", "n3", "n4", "n5", "g1", "g2", "g3", "g4", "g5", "closed", "dwell_sum")})
                for k in a:
                    a[k] += int(r.get(k) or 0)
            else:
                P[(r["plate"], r["rb"], r["path3"])] = P.get((r["plate"], r["rb"], r["path3"]), 0) + int(r["visits"])
    fl = ""
    pl = sorted({k[0] for k in S}, key=lambda w: (pn[w][3] != "专属", -sum(v["visits"] for k, v in S.items() if k[0] == w)))
    for w in pl[:14]:
        if pn[w][3] == "对照":
            continue
        tr = ""
        for rb in ["全部"] + RB:
            ks = [k for k in S if k[0] == w and (rb == "全部" or k[1] == rb)]
            if not ks:
                continue
            a = {k: sum(S[x][k] for x in ks) for k in S[ks[0]]}
            if not a["visits"]:
                continue
            cells = ""
            prev = a["visits"]
            for i in range(1, 6):
                n = a[f"n{i}"]
                lost = (1 - n / prev) * 100 if prev else 0
                gap = a[f"g{i}"] / n / 1000 if n else None
                cells += (f"<td class='r'>{100 * n / a['visits']:.0f}%<div class='dim'>流失 {lost:.0f}% · {_f(gap, 1, 's')}</div></td>")
                prev = n
            dw = a["dwell_sum"] / a["closed"] / 1000 if a["closed"] else None
            tr += f"<tr><td>{rb}</td><td class='r'>{a['visits']:,}</td>{cells}<td class='r'>{_f(dw, 0, 's')}</td></tr>"
        top = sorted(((p, n) for (pw, rb, p), n in P.items() if pw == w), key=lambda x: -x[1])
        agg = {}
        for p, n in top:
            agg[p] = agg.get(p, 0) + n
        tv = sum(S[k]["visits"] for k in S if k[0] == w) or 1
        pt = "".join(f"<tr><td class='r'>{100 * n / tv:.1f}%</td><td class='r'>{n:,}</td><td><code>{_h.escape(p)}</code></td></tr>"
                     for p, n in sorted(agg.items(), key=lambda x: -x[1])[:8])
        rtop = ""
        for rb in RB:
            xs = sorted(((p, n) for (pw, r_, p), n in P.items() if pw == w and r_ == rb and p != "(没点就走)"), key=lambda x: -x[1])
            vv = sum(S[k]["visits"] for k in S if k == (w, rb)) or 1
            if xs:
                rtop += f"<tr><td>{rb}</td><td class='r'>{100 * xs[0][1] / vv:.1f}%</td><td><code>{_h.escape(xs[0][0])}</code></td></tr>"
        fl += (f"<details{' open' if w == pl[0] else ''}><summary>{_h.escape(pn[w][1])} <code>{w}</code> · 进入 {tv:,} 次</summary>"
               f"<table><tr><th>R 级</th><th class='r'>进入次数</th><th class='r'>点第1下</th><th class='r'>第2下</th><th class='r'>第3下</th>"
               f"<th class='r'>第4下</th><th class='r'>第5下</th><th class='r'>平均停留</th></tr>{tr}</table>"
               f"<div style='display:flex;gap:24px;flex-wrap:wrap'><table><tr><th class='r'>占进入</th><th class='r'>次数</th><th>Top 路径（前 3 步，全部 R 级）</th></tr>{pt}</table>"
               f"<table><tr><th>R 级</th><th class='r'>占该档进入</th><th>该档最常见的点击路径（不含没点就走）</th></tr>{rtop}</table></div></details>")

    # ---------- ④ 发布前后 ----------
    dl = ""
    for w in order:
        if pn[w][3] == "对照":
            continue
        for o in OS2:
            vs = sorted(((rv, a) for (ww, oo, rv), a in rvagg.items() if ww == w and oo == o and rv.isdigit() and a["taps"] >= 1000),
                        key=lambda x: int(x[0]))
            if len(vs) < 2:
                continue
            cells, prev = "", None
            flag = False
            for rv, a in vs:
                v = _m(a)["dead"]
                up = prev is not None and v is not None and v - prev >= 2 and v >= 1.5 * prev
                dn = prev is not None and v is not None and prev - v >= 2 and v <= prev / 1.5
                flag |= up or dn
                cls = "hot" if up else ("ok" if dn else "")
                fs = "节前已有" if a["first"][:10] <= days[0] else a["first"][5:16] + " 起"
                cells += (f"<span style='display:inline-block;margin:0 10px 2px 0'><span class='dim'>v{rv} · {fs}</span> "
                          f"<span class='{cls}'>{_f(v)}</span><span class='dim'>（{a['taps']:,}点）</span></span>")
                prev = v
            dl += (f"<tr><td>{_h.escape(pn[w][1])}{' <span class=hot>▲有跳变</span>' if flag else ''}<div class='dim'><code>{w}</code></div></td>"
                   f"<td>{'Android' if o == 'android' else 'iOS'}</td><td>{cells}</td></tr>")
    hf = ""
    for key, ev in sorted(c.get("events", {}).items(), key=lambda x: x[1]["time"]):
        def agg(rows, win, oss):
            a = _z()
            for r in rows:
                if r["rv"] == "*" and r["win"] == win and r["os"] in oss:
                    _add(a, r)
            return a
        tr = ""
        for w in order:
            b, a = agg(ev["before"], w, allos), agg(ev["after"], w, allos)
            if b["taps"] < 300 or a["taps"] < 300:
                continue
            vb, va = _m(b)["dead"], _m(a)["dead"]
            cls = "hot" if va - vb >= 2 else ("ok" if vb - va >= 2 else "")
            tr += (f"<tr><td>{_h.escape(pn[w][1])}</td><td class='r'>{_f(vb)}</td><td class='r {cls}'>{_f(va)}</td>"
                   f"<td class='r'>{va - vb:+.2f}pp</td><td class='r'>{_f(_m(b)['hitch'])} → {_f(_m(a)['hitch'])}</td></tr>")
        hf += (f"<details><summary>服务器热更 {ev['time'][5:16]}（{_h.escape(key)}）· 后 {ev['after_h']}h{'' if ev.get('complete') else '（未满 24h）'}</summary>"
               f"<div class='note'>{_h.escape(ev['content'])}</div><table><tr><th>板块</th><th class='r'>前 24h 死点</th><th class='r'>后 死点</th>"
               f"<th class='r'>变化</th><th class='r'>卡顿率 前→后</th></tr>{tr or '<tr><td colspan=5 class=dim>两侧样本都 ≥300 点按的板块为 0</td></tr>'}</table></details>")

    upd = datetime.fromtimestamp(max(c["days"][d]["at"] for d in days)).strftime("%m-%d %H:%M")
    note = (f"<div class='note'>数据源＝超哥的客户端 UITape（<code>v1090.ods_pb_user_event</code> 的 <code>ui_win</code> 关窗汇总 + <code>ui_tape</code> 逐次事件），"
            f"口径照搬《X3_圣诞W1_UITape试点_20261207/口径统一.md》与《X3_黑五全期_UITape巡检_20261207》，不另做口径。"
            f"<b>死点率</b>＝dead÷(clk+rej+dead)；<b>拒点</b>（按钮被拒，如滚动中、冷却）单列、不算死点；<b>连点率</b>＝rage&gt;0 的上报行占比（1.2 秒内同处 ≥3 下）；"
            f"<b>卡顿率</b>＝hitch&gt;0 的上报行占比（单帧 ≥300ms）；<b>空点访问率</b>＝dead&gt;0 的上报行占比（价值汇报里的全游戏基线 {DECK_BASELINE}% 用的是这个叫法）。"
            f"A / iOS 是按近 4 天登录平台判的账号级代理，跨端/模拟器/未知不进对比但计入合计。UITape 没有业务服字段：这里是<b>全服采样玩家</b>，不是上面那 92 服。"
            f"指标是<b>窗口级</b>：复用模板（兑换/通行证/累充/拼图等）含非圣诞活动的使用；背景、遮罩、滚动区本来就可能没有按钮，热点要结合界面设计看，不能直接当 BUG。"
            f"UTC 日切；全期＝{days[0][5:]}~{days[-1][5:]}（{days[-1][5:]} {'已完整' if c['days'][days[-1]].get('complete') else '未完'}）。缓存更新于 {upd}。"
            f"标红＝死点率 ≥ 全游戏同端 2 倍且 ≥3%。{BENCH_NAME}同界面＝{BENCH_NAME}全期 W1~W3 合计（screen_metrics.csv）。</div>")
    return (f'<div class="section ut">{CSS}<div class="section-title">UI plate：点击空置率与动线（UITape · {name}各活动界面）</div>{note}'
            f"<h4 style='margin:10px 0 4px'>① 各界面死点 / 拒点 / 连点 / 卡顿（全期，分 Android / iOS）</h4>{t1}"
            f"<h4 style='margin:14px 0 4px'>② 死点热点：哪些节点在吞点击（{last[5:]} 整日，按事件数排序的前 12 个界面）</h4>"
            f"<div class='note'>只列 ≥5 名玩家触发的节点；拒点里「scrolled」（拖动后抬起被判为滚动）是正常交互，已隐去。坐标 0~1000 归一化、左下为原点。</div>{hs}"
            f"<h4 style='margin:14px 0 4px'>③ 点击动线：进界面后点了什么（{'全期已完整日' if comp else '当日'}累计，分 R 级）</h4>"
            f"<div class='note'>一次进入＝该窗口出现到关闭；「点第 k 下」＝至少点到第 k 下的进入占比，流失＝比上一步少掉的比例，后面是这一步距上一步的平均秒数。"
            f"「开:XXX」＝从这里打开了子窗口（如连锁礼包、领奖弹窗）。R 级＝日报同一套（快照优先、累充兜底）。</div>{fl}"
            f"<h4 style='margin:14px 0 4px'>④ 发布前后：DLC 版本 / 服务器热更</h4>"
            f"<div class='note'>DLC：按客户端 <code>res_version</code>（DLC 资源版本号）切，按版本号从小到大排，Android 与 iOS 各自一串；只列全期点按 ≥1000 的版本，"
            f"「节前已有」＝节日首日就有人在用的老版本，其余标首次出现时间（北京）；同一天新老版本并存，比的是同期不同版本的玩家；"
            f"相邻版本死点率升 ≥2pp 且 ×1.5 标红、降同幅标绿。服务器热更：读 <code>KB\\_自动流水\\服务器热更\\*\\release-trace.json</code>（gold），比前后各 24 小时。</div>"
            f"<details><summary>DLC 各版本死点率（{dl.count('<tr>')} 行，{dl.count('▲有跳变')} 行有跳变，点开看）</summary>"
            f"<table><tr><th>板块</th><th>端</th><th>各版本死点率（按版本号排序）</th></tr>{dl}</table></details>{hf}</div>")


def inject_uitape(html, query, d0_ts, end_ts, plates, name, now=None):
    try:
        now = now or datetime.now()
        wins = [p[0] for p in plates]
        c = refresh(query, d0_ts, end_ts, wins, name, now)
        block = render(c, plates, name, now)
        if not block:
            return html
        k = html.find('<div class="section-title">关注点</div>')
        i = html.rfind('<div class="section">', 0, k) if k > 0 else -1
        if i > 0:
            return html[:i] + block + html[i:]
        return html.replace('<div class="footer">', block + '<div class="footer">', 1)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"[uitape] 跳过: {e}")
        return html
