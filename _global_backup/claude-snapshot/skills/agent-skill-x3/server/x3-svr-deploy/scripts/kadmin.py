#!/usr/bin/env python3
"""x3-svr-deploy 的第二验活数据源:kadmin 应用状态(Run / Down、最近部署时刻、宿主机)。

Loki 慢 / 空响应时逐批验活与收尾验活全部失效(2026-10-29 gold 1956:Loki 频繁 `b''`、150s 超时,
第 14 批 2161 是 agent 手查 kadmin 才发现 `MapService Down`、部署时刻早于本单 = 新容器没建出来)。
接口与解析同 x3-svr-hotfix `query_apps` / `parse_app`(只读 accessKey,不碰前端登录态)。

命名:kadmin 应用名 = `default_<类型>_<service 自己的 id>`(2571 → default_MapService_2571,2026-10-29 gold 实查);
宿主机上的 Docker 容器名不同:Map 用 Play 服号(iGame 报错里的 `containers/create?name=default_MapService_2570` 是 2571)。

子命令:audit(只读:逐 service 输出 kadmin 状态 + Loki 起服结论,回答「有没有漏部署 / 没起来」)。
"""

from __future__ import annotations

import datetime
import os
import sys
import time


class _Deploy:
    """延迟代理:运行期反查 deploy_cli(作为 __main__ 运行时以别名注册),避免导入期循环依赖。"""

    def __getattr__(self, k):
        return getattr(sys.modules["deploy_cli"], k)


D = _Deploy()

import rounds as R

SERVER_TYPES = ["PlayService", "MapService", "CenterService", "KvkMapService"]
# 同 x3-svr-hotfix KA_CONF;.env 的 X3_KADMIN_KEY_<ENV> 可覆盖
KA_CONF = {
    "dev": ("https://api-kadmin-inner.tap4fun.com", "76f13089-3318-11f1-8ffb-0242ac1f0003"),
    "beta": ("https://api-kadmin-beta.tap4fun.com", "d5ba1c1a-6948-11f1-ac6a-0242ac130002"),
    "gold": ("https://kadmin-api.a3games.com", "7d76cef8-4b62-11f0-8f42-0242ac130003"),
}
QUERY_TIMEOUT = 60
DEPLOY_SLACK = 60  # 部署时刻比本单停服早这么多以内仍算本次部署(时钟误差)


def _iso(s):
    if not s:
        return None
    try:
        return int(datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())
    except ValueError:
        return None


def query_apps(env):
    """{(类型, 容器服号): {status, deploy_ts, host, name}}。失败抛 RuntimeError。"""
    host, key = KA_CONF[env]
    res = D.curl_json(host + "/api/application-key/query-application-info",
                      body={"name": ["default_%s_" % t for t in SERVER_TYPES], "limit": 10000,
                            "accessKey": os.environ.get("X3_KADMIN_KEY_%s" % env.upper()) or key},
                      timeout=QUERY_TIMEOUT)
    if res.get("success") is False:
        raise RuntimeError("kadmin 查应用失败:%s" % (res.get("error") or res))
    out = {}
    for a in (res.get("info") or {}).get("list") or []:
        p = (a.get("Name") or "").split("_")
        if len(p) != 3 or p[1] not in SERVER_TYPES:
            continue
        out[(p[1], p[2])] = {"name": a["Name"], "status": a.get("Status", ""),
                             "deploy_ts": _iso(a.get("LastDeployTime", "")),
                             "host": (a.get("HostInst") or {}).get("Name", "")}
    return out


def app_key(rec):
    """部署记录(service id + 类型)→ kadmin 应用键。应用名用 service 自己的 id(不是 Docker 容器名的 Play 服号)。"""
    return rec.get("typeName"), str(rec.get("id"))


def _hm(ts):
    return time.strftime("%m-%d %H:%M:%S", time.localtime(ts)) if ts else "?"


def status(env, recs, since_ts, apps=None):
    """{serverid: (结论, 说明)},结论 ∈ ok(Run 且本单后部署)/ down / stale(没重新部署)/ absent / error。"""
    try:
        apps = apps if apps is not None else query_apps(env)
    except (RuntimeError, SystemExit) as e:
        return {str(x.get("id")): ("error", "kadmin 查不了:%s" % str(e)[:80]) for x in recs}
    out = {}
    for x in recs:
        a = apps.get(app_key(x))
        sid = str(x.get("id"))
        if not a:
            out[sid] = ("absent", "kadmin 无容器 default_%s_%s" % app_key(x))
            continue
        where = "%s 部署于 %s,宿主机 %s" % (a["status"], _hm(a["deploy_ts"]), a["host"])
        if not a["deploy_ts"]:
            out[sid] = ("stale", "部署时刻未知,判断不了是不是本单部署的(%s)" % where)  # 不 fail-open
        elif a["deploy_ts"] < since_ts - DEPLOY_SLACK:
            out[sid] = ("stale", "没重新部署(%s,早于本单停服 %s)" % (where, _hm(since_ts)))
        elif a["status"] != "Run":
            out[sid] = ("down", where)
        else:
            out[sid] = ("ok", where)
    return out


def cmd_audit(args):
    """逐 service:kadmin 状态 + Loki 起服结论。只读。"""
    env = args.env
    mids = [m.strip() for m in str(args.mid).split(",") if m.strip()]
    rows = []
    for m in mids:
        o = R._order_detail(env, m)
        recs = R.recs_from_order(o)
        stop = (R.order_stop_ms(o) or time.time() * 1000) / 1000
        rows.append((m, recs, stop))
    try:
        apps = query_apps(env)
    except RuntimeError as e:
        apps = None
        print("⚠ kadmin 查不了:%s" % e)
    bad = 0
    for m, recs, stop in rows:
        ka = status(env, recs, stop, apps) if apps is not None else {}
        lo = D.pipeline.start_outcomes(sys.modules["deploy_cli"], env, recs, stop) if args.loki else {}
        print("\n=== 维护单 %s:%d 个 service,本单停服 %s ===" % (m, len(recs), _hm(stop)))
        for x in sorted(recs, key=lambda r: R._numkey(str(r.get("id")))):
            sid = str(x.get("id"))
            kv, kinfo = ka.get(sid, ("error", "kadmin 未查"))
            lv = lo.get(sid, ("-", ""))[0] if lo else "-"
            mark = "✔" if kv == "ok" and lv in ("ok", "-") else "✗"
            bad += mark == "✗"
            if mark == "✗" or args.all:
                print("  %s %-6s %-14s kadmin=%-6s loki=%-7s %s" % (mark, sid, x.get("typeName"), kv, lv, kinfo))
    print("\n结论:%s" % ("全部 Run 且为本单部署" if not bad else "%d 个 service 有问题(见上 ✗)" % bad))
    sys.exit(0 if not bad else 2)


def register(sub, add):
    q = add("audit", "只读:逐 service 查 kadmin(Run / Down、部署时刻、宿主机)+ 可选 Loki,回答有没有漏部署 / 没起来")
    q.add_argument("--mid", required=True, help="维护单 id,逗号分隔")
    q.add_argument("--loki", action="store_true", help="同时查 Loki 起服锚点(Loki 慢时别加)")
    q.add_argument("--all", action="store_true", help="正常的也列出来")


COMMANDS = {"audit": cmd_audit}
