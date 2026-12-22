# -*- coding: utf-8 -*-
"""X3 iGame 部署前两道检查（用户 2026-10-23 定）：
  ① 列出 iGame 里该节日还没结束的单（status 2/4/5/7/9），防之前提错的单误上线；
  ② 每张单的服 + 本次要提的服，对 iGame 提单页服务器下拉框（/ark/game_info/brief_maps）交叉，找已合掉/不存在的服。
用法：
  python igame_festival_precheck.py --keyword 万圣 [--servers 1980,1990,...] [--all]
  --all 连已结束的单也列。只读，不改任何单。
☠ 下拉框接口是 _common/global_game_info/getServers；别用 serverMgr/serverList/getServerList（导量表，只有 1980 以后的服）。
"""
import argparse, io, json, pathlib, ssl, sys, time, datetime, urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
HOST = "https://webgw-cn.tap4fun.com"
UI = "https://igame.tap4fun.com"


def headers():
    auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
    return {"accept": "*/*", "authorization": "Bearer " + auth["token"],
            "clientid": auth.get("clientId") or auth.get("clientid"),
            "gameid": "1090", "regionid": auth.get("regionId", "201"), "origin": UI, "referer": UI + "/"}


CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def get(path):
    r = urllib.request.urlopen(urllib.request.Request(HOST + path, headers=headers()), timeout=120, context=CTX)
    return json.loads(r.read().decode("utf-8", "replace"))


def dropdown_servers():
    j = get("/ark/game_info/brief_maps")
    return {str(s["id"]) for s in (j.get("data") or [])}


def all_orders():
    ex = []
    for pi in range(1, 10):
        j = get("/ark/activity/list?pageIndex=%d&pageSize=300" % pi)
        d = j.get("data") if isinstance(j, dict) else j
        if not d:
            break
        ex += d
    return ex


def fmt(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%m-%d %H:%M")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keyword", required=True, help="单名关键词，如 万圣 / 黑五")
    ap.add_argument("--servers", default="", help="本次要提的服，逗号分隔")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    dd = dropdown_servers()
    print("下拉框服数", len(dd))
    if a.servers:
        mine = [s.strip() for s in a.servers.split(",") if s.strip()]
        bad = [s for s in mine if s not in dd]
        print("本次 %d 服，不在下拉框：%s" % (len(mine), bad or "无"))
    now = time.time() * 1000
    hit = [x for x in all_orders() if a.keyword in (x.get("name") or "") and x.get("status") in (2, 4, 5, 7, 9)
           and (a.all or x.get("endTime", 0) > now)]
    print("\n「%s」相关单 %d 张（status 2/4/5/7/9%s）：" % (a.keyword, len(hit), "" if a.all else "，未结束"))
    for x in sorted(hit, key=lambda x: (x["startTime"], x["id"])):
        sv = [s for g in (x.get("servers") or []) for s in g]
        bad = [s for s in sv if s not in dd]
        print("%s st=%s cfg=%s %s~%s %d服 %s %s" % (x["id"], x.get("status"), x.get("activityConfigId"),
              fmt(x["startTime"]), fmt(x["endTime"]), len(sv), ("不在下拉:%s" % bad) if bad else "", (x.get("name") or "")[:30]))


if __name__ == "__main__":
    main()
