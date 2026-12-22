"""X3 网页版节日活动 · 与 Unity 原件逐界面对照

前提：
  1) Unity 侧已把各活动 prefab 渲染到 <ubase>/<面板名>.png，并导出 <面板名>.tsv（节点路径 x y w h，1080x2260 像素坐标）。
     做法：Unity NewPreviewScene 实例化 prefab → Canvas 设 ScreenSpaceCamera → 渲染到 1080x2260 RenderTexture（不改场景不保存）。
  2) 本地服 + x3_webactv_devgw.py 网关已起。
  python x3_webactv_unity_diff.py --ubase <目录> --out <目录>
产出：<out>/<面板名>_web.png、diff.json（每个面板：同路径节点位置/尺寸偏差 >阈值 的列表）、report.html（左 Unity 原件 / 右网页，单文件）。
判读：rect 偏差 = 布局类问题；rect 对得上但图看着不对 = 贴图裁切/缩放/字体类问题，要看图。
"""
import argparse
import base64
import io
import json
import os
import re
import urllib.request
from PIL import Image
from playwright.sync_api import sync_playwright

DEMO_SHELL = "https://demo.tap4fun.com/x3-halloween-h5_80b84023/"


def panel_map(ee_json):
    ee = json.load(open(ee_json, encoding="utf-8"))
    inst = ee["instances"] if isinstance(ee["instances"], list) else list(ee["instances"].values())
    out = {}
    for i in inst:
        name = os.path.splitext(os.path.basename(ee["panels"][i["panel"]]["source"]))[0]
        out.setdefault(name, (i["panel"], i["cfgId"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ubase", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ee", required=True, help="H5 内嵌界面 JSON（从 activity.js 解出的 ee）")
    ap.add_argument("--base", default="http://localhost:8770")
    ap.add_argument("--tol", type=float, default=16)
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    pm = panel_map(args.ee)
    result = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=args.chrome, headless=True)
        pg = b.new_page(viewport={"width": 1080, "height": 2260})
        for fname in sorted(f[:-4] for f in os.listdir(args.ubase) if f.endswith(".tsv")):
            if fname not in pm:
                continue
            panel, cfg = pm[fname]
            pg.goto(f"{args.base}/?raw=1&activity={cfg}", wait_until="load", timeout=180000)
            try:
                pg.wait_for_function("document.querySelector('#app')?.dataset?.nativeBootstrap==='ready'", timeout=90000)
            except Exception:
                pass
            pg.wait_for_timeout(3500)
            pg.screenshot(path=os.path.join(args.out, f"{fname}_web.png"))
            web = pg.evaluate("""(panel) => { const root=[...document.querySelectorAll('[data-native-path]')].find(e=>e.dataset.nativePath===panel);
              if(!root) return null; const sr=root.getBoundingClientRect();
              return [...root.querySelectorAll('[data-native-path]')].filter(e=>e.dataset.nativeClone===undefined && getComputedStyle(e).display!=='none')
                .map(e=>{const r=e.getBoundingClientRect(); return [e.dataset.nativePath.slice(panel.length+1), r.x-sr.x, r.y-sr.y, r.width, r.height]}) }""", panel)
            uni = {}
            for line in open(os.path.join(args.ubase, fname + ".tsv"), encoding="utf-8"):
                parts = line.rstrip("\n").split("\t")
                if len(parts) == 5:
                    uni[parts[0]] = [float(v) for v in parts[1:]]
            w = {}
            for path, x, y, ww, hh in (web or []):
                w.setdefault(path, [x, y, ww, hh])
            off, compared = [], 0
            for path, (ux, uy, uw, uh) in uni.items():
                if path not in w or uw < 4 or uh < 4:
                    continue
                compared += 1
                wx, wy, ww, wh = w[path]
                if ww == 0 and wh == 0:
                    continue  # 网页刻意隐藏（运行时逻辑）不算布局偏差
                d = max(abs(ux - wx), abs(uy - wy), abs(uw - ww), abs(uh - wh))
                if d > args.tol:
                    off.append({"path": path, "d": round(d), "unity": [round(v) for v in (ux, uy, uw, uh)], "web": [round(v) for v in (wx, wy, ww, wh)]})
            off.sort(key=lambda o: -o["d"])
            result[fname] = {"cfgId": cfg, "compared": compared, "off": off, "webFound": web is not None}
            print(fname, cfg, "compared", compared, "off", len(off), flush=True)
        b.close()
    json.dump(result, open(os.path.join(args.out, "diff.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def b64(path, w=430):
        im = Image.open(path).convert("RGB")
        im = im.resize((w, int(im.height * w / im.width)))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=80)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

    cards = []
    for fname, r in result.items():
        offs = "".join(f"<li>{o['path']}：原件 {o['unity']} / 网页 {o['web']}</li>" for o in r["off"][:12])
        cards.append(f"<section><h2>{fname} · {r['cfgId']} <small>对比 {r['compared']} 个节点，位置偏差 {len(r['off'])} 个</small></h2>"
                     f"<div class=pair><figure><figcaption>Unity 原件</figcaption><img src='{b64(os.path.join(args.ubase, fname + '.png'))}'></figure>"
                     f"<figure><figcaption>网页</figcaption><img src='{b64(os.path.join(args.out, fname + '_web.png'))}'></figure>"
                     f"<ul class=off>{offs}</ul></div></section>")
    html = ("<!doctype html><html lang=zh-CN><head><meta charset=utf-8><title>网页 vs Unity 原件</title><style>"
            "body{margin:0;padding:16px;background:#14161c;color:#e8e8ee;font:13px/1.5 'Microsoft YaHei',sans-serif}"
            "section{margin:0 0 28px}h2{font-size:15px}small{color:#f0b35a;font-weight:400}.pair{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-start}"
            "figure{margin:0}figcaption{color:#9aa3b5}img{width:300px;border:1px solid #333;border-radius:6px}.off{max-width:420px;color:#c9cfdb;font-size:12px}"
            "</style></head><body><h1>万圣网页活动 · 网页 vs Unity 原件</h1>" + "".join(cards) + "</body></html>")
    open(os.path.join(args.out, "report.html"), "w", encoding="utf-8").write(html)
    print("done", os.path.join(args.out, "report.html"))


if __name__ == "__main__":
    main()
