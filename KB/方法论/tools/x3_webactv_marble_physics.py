"""X3 网页版弹珠 · H5 物理 vs 原生标定落点 逐角度对照
弹珠结果由客户端物理算（服务端只给发射角、校验范围），配置 ActvMarbleAngle 里每个角度有原生物理标定的
ExpectSlot / ExpectCollide。这里在浏览器里用 H5 自带物理（补丁 P18 暴露的 window.__x3Vm）逐角度各跑 N 次，
统计：落槽 = 标定的比例、同角度多次是否一致、碰撞次数偏差、按奖励折算的期望收益偏差。
前提：网关 + 本地服已起，弹珠活动在玩家身上。
  python x3_webactv_marble_physics.py --tsv-dir <gdconfig/tsv> --actv 101042 --runs 3 --out <目录>
"""
import argparse
import csv
import json
import os

from playwright.sync_api import sync_playwright


def load(path):
    rows = list(csv.reader(open(path, encoding="utf-8"), delimiter="\t"))
    hi = next(i for i, r in enumerate(rows[:12]) if r and r[0] == "ID")
    return [dict(zip(rows[hi], r)) for r in rows[hi + 1:] if r and r[0].strip().isdigit()]


RUN_JS = """async ({angles, port, welfare, runs, par}) => {
  const jobs = []; for (const a of angles) for (let k = 0; k < runs; k++) jobs.push(a);
  const out = []; let i = 0;
  async function worker(){ while (i < jobs.length) { const a = jobs[i++]; const el = document.createElement('div'); document.body.appendChild(el);
    try { const r = await window.__x3Vm(el, {dropAngle:[a.angle], launchPortIdx: a.port, isWelfareLevel: welfare}, {});
          out.push({id:a.id, slot:r.result[0], collide:r.collideNum.reduce((x,y)=>x+y,0)}); }
    catch(e){ out.push({id:a.id, err:String(e.message||e)}); } finally { el.remove(); } } }
  await Promise.all(Array.from({length: par}, worker)); return out; }"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv-dir", default=r"C:\x3p-wt-webactv\gdconfig\tsv")
    ap.add_argument("--actv", type=int, default=101042)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--par", type=int, default=6, help="同时跑几个独立物理世界")
    ap.add_argument("--base", default="http://localhost:8770")
    ap.add_argument("--out", required=True)
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    marble = load(os.path.join(a.tsv_dir, "ActvMarble__ActvMarble.tsv"))
    angles = load(os.path.join(a.tsv_dir, "ActvMarble__ActvMarbleAngle.tsv"))
    rewards = load(os.path.join(a.tsv_dir, "ActvMarble__ActvMarbleReward.tsv"))
    online = load(os.path.join(a.tsv_dir, "ActvOnline__ActvOnline.tsv"))
    content = next(r["ContentID"] for r in online if r["ID"] == str(a.actv))
    cfg = next(r for r in marble if r["ID"] == content)
    groups = {False: cfg["AngleGroup"], True: cfg["WelfareAngleGroup"]}
    slot_reward = {False: cfg.get("SlotRewardGroup"), True: cfg.get("WelfareSlotRewardGroup")}
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome, headless=True)
        pg = b.new_page(viewport={"width": 430, "height": 900})
        pg.goto(f"{a.base}/?raw=1&activity={a.actv}", wait_until="load", timeout=180000)
        pg.wait_for_function("document.querySelector('#app')?.dataset?.nativeBootstrap==='ready'", timeout=90000)
        pg.wait_for_timeout(2000)
        for welfare in (False, True):
            rows = [r for r in angles if r["Group"] == groups[welfare]]
            js_angles = [{"id": r["ID"], "angle": float(r["Angle"]), "port": int(r["PortIndex"])} for r in rows]
            res = pg.evaluate(RUN_JS, {"angles": js_angles, "port": 0, "welfare": welfare, "runs": a.runs, "par": a.par})
            by = {}
            for x in res:
                by.setdefault(x["id"], []).append(x)
            per = []
            for r in rows:
                xs = by.get(r["ID"], [])
                slots = [x.get("slot") for x in xs if "slot" in x]
                per.append({"id": r["ID"], "port": int(r["PortIndex"]), "angle": float(r["Angle"]), "weight": int(r["Weight"]),
                            "expect": int(r["ExpectSlot"]), "expectCollide": int(r["ExpectCollide"]), "slots": slots,
                            "collides": [x.get("collide") for x in xs if "collide" in x], "errors": [x["err"] for x in xs if "err" in x]})
            report["welfare" if welfare else "main"] = {"group": groups[welfare], "slotRewardGroup": slot_reward[welfare], "angles": per}
            hit = sum(s == x["expect"] for x in per for s in x["slots"])
            tot = sum(len(x["slots"]) for x in per)
            print("welfare" if welfare else "main", "angles", len(per), "runs", tot, "hit", hit, f"{hit / max(1, tot):.1%}", flush=True)
        b.close()
    report["slotRewards"] = [r for r in rewards if r.get("Group") in {slot_reward[False], slot_reward[True]}]
    json.dump(report, open(os.path.join(a.out, "marble_physics.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
