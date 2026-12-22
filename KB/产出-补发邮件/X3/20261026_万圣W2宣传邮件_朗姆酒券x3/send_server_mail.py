"""X3 万圣 W2 宣传邮件（朗姆酒券破冰）（全服邮件 + 等级条件）。

缺省 dry-run：只建 payload、调 checkPlayerCount 估人数，不发。加 --send 才真发（发后 status=2 待审，需人在 iGame 后台放行）。
接口：POST /ark/mails/send/servers（email/write2 sendToMap2）；条件结构抄自发件箱 4883084（labels 数组，type=2 是区间）。
"""
import json, os, pathlib, ssl, sys, urllib.request

HERE = pathlib.Path(__file__).parent
HOST = "https://webgw-cn.tap4fun.com"

# 万圣 W1 部署服：10-16 开服满 35 天存活服 114 个，减去在跑周年 R2 W4 的 2640~2750（同 deploy_halloween_w1_20261015.py）
S114 = ("1170,1270,1310,1350,1390,1420,1440,1460,1510,1530,1560,1590,1610,1620,1640,1660,1710,1760,1810,1860,"
        "1900,1910,1920,1930,1940,1950,1960,1970,1980,1990,2000,2010,2020,2030,2040,2050,2060,2070,2080,2090,"
        "2100,2110,2120,2130,2140,2150,2160,2170,2180,2190,2200,2210,2220,2230,2240,2250,2260,2270,2280,2290,"
        "2300,2310,2320,2330,2340,2350,2360,2370,2380,2390,2400,2410,2420,2430,2440,2450,2460,2470,2480,2490,"
        "2500,2510,2520,2530,2540,2550,2560,2570,2580,2590,2600,2610,2620,2630,2640,2650,2660,2670,2680,2690,"
        "2700,2710,2720,2730,2740,2750,2760,2770,2780,2790,2800,2810,2820,2830").split(",")
S12 = set("2640,2650,2660,2670,2680,2690,2700,2710,2720,2730,2740,2750".split(","))
# 第二周服列表 = 第二周提单脚本 deploy_halloween_w2_20261023.py 同口径：S114 剔合服(Server.MergeTo 非空)=94，再剔第二批 12 服=82
#（猜酒杯 109301 单 15300 就是这 82 服；第二批 16 服 10-27 另开，不在本封）
import subprocess
_t = subprocess.check_output(["git", "-C", r"C:\x3-project", "show",
                              "origin/master:gdconfig/tsv/Server__Server.tsv"]).decode("utf-8", "replace")
SRVT = {r[0]: r for r in (l.split("\t") for l in _t.split("\n")) if r and r[0].isdigit()}
SERVERS = [s for s in S114 if not SRVT[s][2].strip() and s not in S12]
assert len(SERVERS) == 82, len(SERVERS)

KEY_ID, KEY_N = "9201001", 3       # 朗姆酒券；猜酒杯 109301 10-30 23:59:59 UTC 结束时回收（ItemRecycle）
VALID_HOURS = 108                   # 10-26 中午(UTC)起约到猜酒杯结束；审批拖久尾巴会超过回收时刻，届时券已被回收、无害
CONDITION = {"gameId": "1090", "labels": [{
    "labelName": "player_level", "labelNameCn": "玩家等级", "labelNote": "玩家经验等级 (预计比线上延迟1天)",
    "selectedValues": ["10", "999"], "type": 2, "gameCd": 1090}]}
REMARK = "万圣W2宣传邮件_朗姆酒券x3_Lv10+_82服_20261026"

content = json.load(open(HERE / "content.json", encoding="utf-8"))
payload = {
    "to": SERVERS,
    "assets": [{"assetType": "PROP", "id": KEY_ID, "amount": KEY_N}],
    "content": [{"lang": k, "title": v["title"], "body": v["body"], "collectionId": -1} for k, v in content.items()],
    "mailCategoryId": 1, "sendType": -1, "validPeriod": VALID_HOURS,
    "customParams": "", "rewardVersion": "", "remark": REMARK, "condition": CONDITION,
}
(HERE / "payload.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8"))
H = {"Authorization": "Bearer " + auth["token"], "clientid": auth.get("clientId"), "gameid": auth.get("gameId", "1090"),
     "regionid": auth.get("regionId", "201"), "content-type": "application/json",
     "origin": "https://igame.tap4fun.com", "referer": "https://igame.tap4fun.com/"}

def post(path, body):
    req = urllib.request.Request(HOST + path, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), headers=H, method="POST")
    with urllib.request.urlopen(req, context=ssl.create_default_context(), timeout=60) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

cnt = post("/ark/mails/condition/mail/player/count", {"to": SERVERS, "condition": CONDITION})
print("服 %d / 语言 %d %s / 附件 %s x%d / 有效期 %dh / 预计收件 %s 人" % (
    len(SERVERS), len(payload["content"]), [c["lang"] for c in payload["content"]], KEY_ID, KEY_N, VALID_HOURS, cnt.get("data")))
if "--send" not in sys.argv:
    print("dry-run，未发送。payload 已写 payload.json"); sys.exit(0)
res = post("/ark/mails/send/servers", payload)
print("send:", json.dumps(res, ensure_ascii=False)[:500])
print("success 只是登记(status=2 待审)，需在 iGame 后台放行；mailId 按 remark 去发件箱查：", REMARK)
