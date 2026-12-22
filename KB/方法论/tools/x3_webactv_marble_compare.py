"""X3 弹珠 · 原生 vs 网页 同角度回放对照（1000 颗级）
原生：Unity 里真实玩若干局，服务端日志里成对记录 StartMarbleGameAck(dropAngle/launchPortIdx) 与 EndMarbleGameReq(result/collideNum)。
网页：把同一批局的 dropAngle 原样（每局同颗数、同发射口）喂给 H5 自带物理（补丁 P18 的 window.__x3Vm），可重复 N 遍看波动。
对比：落槽分布（含配置标定 ExpectSlot 分布）、每颗期望金币、幸运环碰撞，出 json。
  python x3_webactv_marble_compare.py --since 11:38:00 --reps 1 --out <目录>
"""
import argparse
import csv
import glob
import json
import os
import re

from playwright.sync_api import sync_playwright

LOG_GLOB = r"C:\x3p-wt-webactv\server\GameServer\bin\Debug\net8.0\logs\game-3080.2026*.log"
TSV = r"C:\x3p-wt-webactv\gdconfig\tsv"


def load_tsv(name):
    rows = list(csv.reader(open(os.path.join(TSV, name), encoding="utf-8"), delimiter="\t"))
    hi = next(i for i, r in enumerate(rows[:12]) if r and r[0] == "ID")
    return [dict(zip(rows[hi], r)) for r in rows[hi + 1:] if r and r[0].strip().isdigit()]


def native_games(since, uid):
    log = max(glob.glob(LOG_GLOB), key=os.path.getmtime)
    games, cur = [], None
    for line in open(log, encoding="utf-8", errors="ignore"):
        m = re.match(r"\S+ (\d\d:\d\d:\d\d)", line)
        if not m or m.group(1) < since:
            continue
        if f"SendToClient[{uid}]->StartMarbleGameAck:" in line:
            j = json.loads(line.split("StartMarbleGameAck:", 1)[1])
            if j.get("errCode", 0) == 0 and j.get("dropAngle"):
                cur = {"port": j.get("launchPortIdx", 0), "welfare": bool(j.get("isWelfareLevel")), "angles": j["dropAngle"]}
        elif f"ServerPlayer[{uid}].ActivityMeta->EndMarbleGameReq:" in line and cur:
            j = json.loads(line.split("EndMarbleGameReq:", 1)[1])
            if len(j.get("result", [])) == len(cur["angles"]):
                cur.update(result=j["result"], collide=j.get("collideNum", []), time=m.group(1))
                games.append(cur)
            cur = None
    return games


REPLAY_JS = """async (games) => { const out = [];
  for (const g of games) { const el = document.createElement('div'); document.body.appendChild(el);
    try { const r = await window.__x3Vm(el, {dropAngle: g.angles, launchPortIdx: g.port, isWelfareLevel: g.welfare}, {});
          out.push({result: r.result, collide: r.collideNum}); }
    catch (e) { out.push({err: String(e.message || e)}); } finally { el.remove(); } }
  return out; }"""


def dist(slots, n):
    c = [0] * n
    for s in slots:
        if 0 <= s < n:
            c[s] += 1
    tot = max(1, sum(c))
    return c, [x / tot for x in c]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="11:38:00")
    ap.add_argument("--uid", default="30978")
    ap.add_argument("--actv", type=int, default=101042)
    ap.add_argument("--reps", type=int, default=1, help="网页侧把同一批局重放几遍")
    ap.add_argument("--base", default="http://localhost:8770")
    ap.add_argument("--out", required=True)
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    games = native_games(a.since, a.uid)
    online = load_tsv("ActvOnline__ActvOnline.tsv")
    cfg = next(r for r in load_tsv("ActvMarble__ActvMarble.tsv")
               if r["ID"] == next(o["ContentID"] for o in online if o["ID"] == str(a.actv)))
    angles = load_tsv("ActvMarble__ActvMarbleAngle.tsv")
    rewards = load_tsv("ActvMarble__ActvMarbleReward.tsv")
    nslot = int(cfg["SlotNum"])

    web = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome, headless=True)
        pg = b.new_page(viewport={"width": 430, "height": 900})
        pg.goto(f"{a.base}/?raw=1&activity={a.actv}", wait_until="load", timeout=180000)
        pg.wait_for_function("document.querySelector('#app')?.dataset?.nativeBootstrap==='ready'", timeout=90000)
        pg.wait_for_timeout(2000)
        for rep in range(a.reps):
            web.append(pg.evaluate(REPLAY_JS, [{"angles": g["angles"], "port": g["port"], "welfare": g["welfare"]} for g in games]))
            print("web rep", rep + 1, "done", flush=True)
        b.close()

    report = {"games": len(games), "levels": {}}
    for welfare, name in ((False, "main"), (True, "welfare")):
        idx = [i for i, g in enumerate(games) if g["welfare"] == welfare]
        if not idx:
            continue
        grp = cfg["WelfareAngleGroup" if welfare else "AngleGroup"]
        rgrp = cfg["WelfareSlotRewardGroup" if welfare else "SlotRewardGroup"]
        coin = {int(r["Index"]): int(r["ItemNum"]) for r in rewards if r["Group"] == rgrp}
        expect = {(int(r["PortIndex"]), int(float(r["Angle"]))): int(r["ExpectSlot"]) for r in angles if r["Group"] == grp}
        nat = [s for i in idx for s in games[i]["result"]]
        cal = [expect.get((games[i]["port"], int(ang)), -1) for i in idx for ang in games[i]["angles"]]
        webs = [[s for i in idx for s in (rep[i].get("result") or [])] for rep in web]
        same = [sum(1 for i in idx for k, s in enumerate(rep[i].get("result") or []) if s == games[i]["result"][k]) for rep in web]
        ev = lambda ss: sum(coin.get(s, 0) for s in ss) / max(1, len(ss))
        lvl = {"marbles": len(nat), "slotCoins": coin,
               "native": dict(zip(("count", "share"), dist(nat, nslot))), "nativeCoinPerMarble": ev(nat),
               "calibration": dict(zip(("count", "share"), dist(cal, nslot))), "calibrationCoinPerMarble": ev(cal),
               "nativeVsCalibrationSameSlot": sum(1 for x, y in zip(nat, cal) if x == y) / max(1, len(nat)),
               "web": [], "nativeRingHits": [sum(games[i]["collide"][k] if k < len(games[i]["collide"]) else 0 for i in idx) for k in range(int(cfg["RingNum"]))]}
        for r, ws in enumerate(webs):
            lvl["web"].append({**dict(zip(("count", "share"), dist(ws, nslot))), "coinPerMarble": ev(ws),
                               "sameSlotAsNative": same[r] / max(1, len(nat)),
                               "ringHits": [sum((web[r][i].get("collide") or [0, 0])[k] for i in idx) for k in range(int(cfg["RingNum"]))],
                               "errors": [web[r][i]["err"] for i in idx if "err" in web[r][i]]})
        tv = [0.5 * sum(abs(x - y) for x, y in zip(lvl["native"]["share"], w["share"])) for w in lvl["web"]]
        lvl["webVsNativeTotalVariation"] = tv
        report["levels"][name] = lvl
        print(name, "marbles", len(nat), "native coin/marble %.1f" % lvl["nativeCoinPerMarble"],
              "web %s" % [round(w["coinPerMarble"], 1) for w in lvl["web"]], "TV", [round(x, 3) for x in tv], flush=True)
    json.dump({"report": report, "games": games, "web": web}, open(os.path.join(a.out, "marble_compare.json"), "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
