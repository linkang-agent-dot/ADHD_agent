# -*- coding: utf-8 -*-
r"""生成「按服批量下掉活动实例」的 GM 单（**默认只生成不发**）。

两种删法二选一：
  --by-id <雪花activityId>   → GMForceRemoveServerActivity（server-scope，精确删那一个实例）
  --by-cfg <配置ID>          → GMRemoveServerActivityByCfgId（player-scope，需 --srv-uid；
                               内部自动识别个人/服务器/跨服，跨服会转发 Center 下推各服）

⚠️ prod GM 每条都进审批队列；跨服活动各服共用同一个雪花 id（Center 统一创建），
   所以 --by-id 逐服发时 args 是同一个 id，这是对的、不是写错。

用法:
    python gen_remove_actv_gm.py --by-id 7684060705786691617 --servers-file srv.txt --out 单.txt
    python gen_remove_actv_gm.py --by-cfg 100702 --srv-uid srv_uid.json --out 单.txt
    # 审完真发加 --send
"""
import argparse, io, json, ssl, time, urllib.request, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PROD = "https://webgw-cn.tap4fun.com/ark/gm-operate/add"
UI = "https://igame.tap4fun.com"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--by-id", help="雪花 activityId，走 GMForceRemoveServerActivity")
    ap.add_argument("--by-cfg", help="活动配置ID，走 GMRemoveServerActivityByCfgId（需 --srv-uid）")
    ap.add_argument("--servers-file", help="服列表（逗号或换行分隔），--by-id 用")
    ap.add_argument("--srv-uid", help="{服:玩家uid} json，--by-cfg 用")
    ap.add_argument("--out", default="remove_actv_gm.txt")
    ap.add_argument("--send", action="store_true")
    a = ap.parse_args()
    if not (a.by_id or a.by_cfg):
        sys.exit("--by-id 或 --by-cfg 二选一")

    if a.by_id:
        raw = io.open(a.servers_file, encoding="utf-8").read()
        srvs = [x.strip() for x in raw.replace("\n", ",").split(",") if x.strip()]
        cmds = [(s, {"serverIds": s, "cmd": "GMForceRemoveServerActivity",
                     "playerIds": "", "args": [a.by_id]}) for s in sorted(srvs, key=int)]
        title = "GMForceRemoveServerActivity %s" % a.by_id
    else:
        su = json.loads(io.open(a.srv_uid, encoding="utf-8").read())
        cmds = [(s, {"serverIds": s, "cmd": "GMRemoveServerActivityByCfgId",
                     "playerIds": su[s], "args": [a.by_cfg]}) for s in sorted(su, key=int)]
        title = "GMRemoveServerActivityByCfgId %s" % a.by_cfg

    lines = ["# 下掉活动实例 GM 单（prod，每条都进审批队列）",
             "# 生成: %s" % time.strftime("%Y-%m-%d %H:%M:%S"),
             "# 命令: %s   服数: %d" % (title, len(cmds)), "#"]
    lines += [json.dumps(c, ensure_ascii=False) for _, c in cmds]
    lines += ["#", "# 真发: 同命令加 --send",
              "# 查结果: GET /ark/gm-operate/detail?id=<opid> 的 contents[].returnInfo（审批后才有值）"]
    io.open(a.out, "w", encoding="utf-8").write("\n".join(lines))
    print("已生成 %d 条 GM（%s），写入 %s" % (len(cmds), title, a.out))
    for s, c in cmds[:3]:
        print("  样例 服%s: %s" % (s, json.dumps(c, ensure_ascii=False)))

    if not a.send:
        print("\n[只生成] 未调网关。审完加 --send 真发。")
        return

    auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
    H = {"accept": "*/*", "authorization": "Bearer " + auth["token"],
         "clientid": auth.get("clientId"), "content-type": "application/json",
         "gameid": "1090", "regionid": "201", "origin": UI, "referer": UI + "/"}
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    ops = []
    for s, c in cmds:
        body = json.dumps({"operateType": 3, "gmCommand": [json.dumps(c, ensure_ascii=False)]},
                          ensure_ascii=False).encode("utf-8")
        try:
            r = urllib.request.urlopen(urllib.request.Request(PROD, data=body, headers=H, method="POST"),
                                       timeout=90, context=ctx)
            j = json.loads(r.read().decode("utf-8", "replace"))
            ops.append((s, (j.get("data") or {}).get("id")))
        except Exception as e:
            ops.append((s, "ERR:" + repr(e)[:40]))
        time.sleep(0.15)
    io.open(a.out + ".opids", "w", encoding="utf-8").write("\n".join("%s,%s" % o for o in ops))
    ok = sum(1 for _, o in ops if not str(o).startswith("ERR"))
    print("\n已提交 %d/%d 条，op id 写入 %s.opids" % (ok, len(ops), a.out))
    print("⚠️ 全部进审批队列，需人放行后才真执行。")


if __name__ == "__main__":
    main()
