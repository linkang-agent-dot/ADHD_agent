# -*- coding: utf-8 -*-
r"""生成「按服批量 print 活动实例」的 GM 单子（**只生成不发**，遵 feedback_production_ops_announce_first）。

用途：iGame 上查不到「GS 绑定自动带出」的活动实例（它们不在任何 iGame 单里），
只能靠 `printserveractivitybycfgid` 逐服查雪花 activityId。
⚠️ prod GM **每条都进审批队列**（含只读的 print），量大时先跟审批人打招呼。

用法:
    python gen_print_actv_gm.py --cfgs 100604,103904 --srv-uid srv_uid.json --out 审核单.txt
    # 审完要真发： python gen_print_actv_gm.py ... --send
"""
import argparse, io, json, ssl, time, urllib.request, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PROD = "https://webgw-cn.tap4fun.com/ark/gm-operate/add"
UI = "https://igame.tap4fun.com"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cfgs", required=True, help="逗号分隔的活动配置ID，如 100604,103904")
    ap.add_argument("--srv-uid", required=True, help="{服:玩家uid} 的 json")
    ap.add_argument("--out", default="print_actv_gm.txt")
    ap.add_argument("--send", action="store_true", help="真发（默认只生成单子）")
    a = ap.parse_args()

    su = json.loads(io.open(a.srv_uid, encoding="utf-8").read())
    cfgs = [c.strip() for c in a.cfgs.split(",") if c.strip()]
    rows = [(s, su[s], c) for c in cfgs for s in sorted(su, key=int)]

    lines = ["# print 活动实例 GM 单（prod，每条都要审批）",
             "# 生成时间: %s" % time.strftime("%Y-%m-%d %H:%M:%S"),
             "# 活动配置ID: %s   服数: %d   GM 总条数: %d" % (",".join(cfgs), len(su), len(rows)),
             "# 目的: 拿到每服「GS 绑定自动带出」实例的雪花 activityId，供后续 GMForceRemoveServerActivity 精确删除",
             "#", "# 内层 JSON（operateType=3 自由文本）:"]
    for s, uid, c in rows:
        lines.append(json.dumps({"serverIds": s, "cmd": "printserveractivitybycfgid",
                                 "playerIds": uid, "args": [c]}, ensure_ascii=False))
    lines += ["#", "# 审完真发: python gen_print_actv_gm.py --cfgs %s --srv-uid %s --send" % (a.cfgs, a.srv_uid),
              "# 发完查结果: GET /ark/gm-operate/detail?id=<opid> 的 contents[].returnInfo（审批后才有值）"]
    io.open(a.out, "w", encoding="utf-8").write("\n".join(lines))
    print("已生成 %d 条 GM，写入 %s" % (len(rows), a.out))
    print("  活动: %s   服: %d 个" % (",".join(cfgs), len(su)))
    for s, uid, c in rows[:3]:
        print("  样例: serverIds=%s playerIds=%s cmd=printserveractivitybycfgid args=[%s]" % (s, uid, c))

    if not a.send:
        print("\n[只生成] 未调网关。审完加 --send 真发。")
        return

    auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
    H = {"accept": "*/*", "authorization": "Bearer " + auth["token"],
         "clientid": auth.get("clientId"), "content-type": "application/json",
         "gameid": "1090", "regionid": "201", "origin": UI, "referer": UI + "/"}
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    ops = []
    for s, uid, c in rows:
        inner = json.dumps({"serverIds": s, "cmd": "printserveractivitybycfgid",
                            "playerIds": uid, "args": [c]}, ensure_ascii=False)
        body = json.dumps({"operateType": 3, "gmCommand": [inner]}, ensure_ascii=False).encode("utf-8")
        try:
            r = urllib.request.urlopen(urllib.request.Request(PROD, data=body, headers=H, method="POST"),
                                       timeout=90, context=ctx)
            j = json.loads(r.read().decode("utf-8", "replace"))
            ops.append((s, c, (j.get("data") or {}).get("id")))
        except Exception as e:
            ops.append((s, c, "ERR:" + repr(e)[:40]))
        time.sleep(0.15)
    io.open(a.out + ".opids", "w", encoding="utf-8").write(
        "\n".join("%s,%s,%s" % (s, c, o) for s, c, o in ops))
    print("\n已提交 %d 条，op id 写入 %s.opids" % (len(ops), a.out))
    print("⚠️ 全部进审批队列，审批放行后用 detail?id=<opid> 取 returnInfo。")


if __name__ == "__main__":
    main()
