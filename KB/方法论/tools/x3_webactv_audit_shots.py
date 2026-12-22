"""X3 网页版节日活动 · 全活动截图对比（demo 演示模式 vs 接真服务端）

前提：本地服 + x3_webactv_devgw.py 网关已起。活动清单取自 demo 外壳页内嵌的 activities 数组。
  python x3_webactv_audit_shots.py --out <目录> [--uid 30978] [--only 101410,101041]
产出：<目录>/<cfgId>_demo.png、<cfgId>_real.png、index.json（每个活动：标题、服务端有没有这个活动、页面是否初始化成功），
     以及 compare.html（左右对比，图片内嵌，可单文件转发）。
判读：demo 也错 = H5 前端问题（要源码）；只有 real 错 = 服务端快照数据没给全（WebActivity 侧修）。
"""
import argparse
import base64
import json
import os
import re
import urllib.request
from playwright.sync_api import sync_playwright

VIEW = {"width": 430, "height": 900}
DEMO_SHELL = "https://demo.tap4fun.com/x3-halloween-h5_80b84023/"


def demo_activity_list():
    html = urllib.request.urlopen(DEMO_SHELL, timeout=60).read().decode("utf-8")
    return json.loads(re.search(r"const activities=(\[.*?\]);", html).group(1))


def server_snapshot(uid, nid):
    body = json.dumps({"playerId": uid, "request": {"id": "audit", "method": "snapshot", "params": {}}}).encode()
    req = urllib.request.Request(f"http://localhost:{24000 + nid}/webactv/rpc", data=body, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode("utf-8"))["data"]


def shoot(pg, url, path):
    pg.goto(url, wait_until="load", timeout=180000)
    try:
        pg.wait_for_function("['ready','failed'].includes(document.querySelector('#app')?.dataset?.nativeBootstrap) || document.querySelector('#app')?.childElementCount>0", timeout=60000)
    except Exception:
        pass
    pg.wait_for_timeout(4500)
    pg.screenshot(path=path)
    return pg.evaluate("document.querySelector('#app')?.dataset?.nativeBootstrap || ''")


def main():
    ap = argparse.ArgumentParser(description="网页活动全量截图对比")
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", default="http://localhost:8770")
    ap.add_argument("--uid", type=int, default=30978)
    ap.add_argument("--nid", type=int, default=3080)
    ap.add_argument("--only", default="")
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    acts = demo_activity_list()
    if args.only:
        keep = {int(x) for x in args.only.split(",")}
        acts = [a for a in acts if a["cfgId"] in keep]
    snap = server_snapshot(args.uid, args.nid)
    on_server = {}
    for a in snap["activities"]:
        on_server.setdefault(a["cfgId"], a)

    rows = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=args.chrome, headless=True)
        pg = b.new_page(viewport=VIEW)
        for i, a in enumerate(acts, 1):
            cfg = a["cfgId"]
            demo_state = shoot(pg, f"{args.base}/app/index.html?demo=1&demoSession=audit{cfg}&activity={cfg}", os.path.join(args.out, f"{cfg}_demo.png"))
            real_state = shoot(pg, f"{args.base}/?raw=1&activity={cfg}", os.path.join(args.out, f"{cfg}_real.png"))
            sa = on_server.get(cfg)
            rows.append({"cfgId": cfg, "title": a["title"], "onServer": bool(sa), "open": bool(sa and sa["open"]),
                         "type": sa["type"] if sa else None, "demoState": demo_state, "realState": real_state})
            print(f"[{i}/{len(acts)}] {cfg} {a['title']} server={'Y' if sa else 'N'} demo={demo_state} real={real_state}", flush=True)
        b.close()

    with open(os.path.join(args.out, "index.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)

    def img(name):
        fp = os.path.join(args.out, name)
        return "data:image/png;base64," + base64.b64encode(open(fp, "rb").read()).decode() if os.path.exists(fp) else ""

    cards = []
    for r in rows:
        note = "服务端无此活动（真数据模式会退回默认页）" if not r["onServer"] else ("活动未开启" if not r["open"] else "")
        cards.append(
            f'<section><h2>{r["cfgId"]} · {r["title"]} <small>type={r["type"]} {note}</small></h2>'
            f'<div class="pair"><figure><figcaption>demo 演示</figcaption><img loading="lazy" src="{img(str(r["cfgId"]) + "_demo.png")}"></figure>'
            f'<figure><figcaption>接真服务端</figcaption><img loading="lazy" src="{img(str(r["cfgId"]) + "_real.png")}"></figure></div></section>')
    html = ("<!doctype html><html lang=zh-CN><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            "<title>网页活动对比</title><style>body{margin:0;padding:16px;background:#14161c;color:#e8e8ee;font:14px 'Microsoft YaHei',sans-serif}"
            "section{margin:0 0 28px}h2{font-size:16px;margin:0 0 8px}small{color:#f0b35a;font-weight:400}"
            ".pair{display:flex;gap:12px;flex-wrap:wrap}figure{margin:0}figcaption{color:#9aa3b5;margin:0 0 4px}"
            "img{width:300px;max-width:100%;border:1px solid #333;border-radius:6px}</style></head><body>"
            "<h1>万圣网页活动 · demo 演示 vs 接真服务端</h1>" + "".join(cards) + "</body></html>")
    with open(os.path.join(args.out, "compare.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("done:", os.path.join(args.out, "compare.html"))


if __name__ == "__main__":
    main()
