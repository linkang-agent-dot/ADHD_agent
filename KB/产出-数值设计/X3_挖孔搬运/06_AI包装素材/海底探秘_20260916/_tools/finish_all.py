# -*- coding: utf-8 -*-
"""把已下载的 _raw 绿幕图批量走完透明链，产出可落库的 350×350 成品。

为什么要它：
worker 按协议交还轮询后就结束了自己那一轮，`poll_all.py` 只负责**下载**。
下载完之后的透明链（抠绿幕→验证→去绿溢→复验→缩放）本来要各 worker 回来做，
但它们在等消息——结果是「原图 31/40、成品只有 8/40」，20 件原图躺着没人处理。
而这条链**步骤完全固定、不需要任何 agent 判断**，脚本化即可，比给 20 个 worker 逐个发消息可靠得多。

链路（与 x3-media 透明硬规则一致）：
    remove_background → verify_transparency → despill_alpha → 复验 → resize 350×350（保比例居中）

用法：
    python finish_all.py --dry                 # 列出会处理谁
    python finish_all.py --workers 4           # 全跑
    python finish_all.py --only 850214,850215  # 只跑指定件

幂等：成品已存在就跳过，可反复跑。
"""
import argparse
import glob
import io
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

for _s in ("stdout", "stderr"):
    try:
        getattr(sys, _s).reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SKILL = r"C:\Users\linkang\.claude\skills\x3-media"
GRFAL = r"C:\Users\linkang\.claude\skills\grfal-api\scripts\call_grfal.py"
VERIFY = os.path.join(SKILL, "scripts", "verify_transparency.py")
DESPILL = os.path.join(SKILL, "scripts", "despill_alpha.py")
OUT = r"C:\ADHD_agent\KB\产出-数值设计\X3_挖孔搬运\06_AI包装素材\海底探秘_20260916"

CANVAS = 350
INTERMEDIATE = ("_raw", "_nobg", "_despill", "_cutout", "_2x", "_despilled")


def run(cmd, timeout=900):
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def find_jobs(only=None):
    """扫出所有「有 _raw 但没成品」的件。返回 [(基名, raw路径, 成品路径)]"""
    jobs = []
    for raw in sorted(glob.glob(os.path.join(OUT, "*_raw*.png"))):
        base = os.path.basename(raw)
        m = re.match(r"^(\d+_[^_]+)_raw(_alt\d+)?\.png$", base)
        if not m:
            continue
        stem, alt = m.group(1), (m.group(2) or "")
        if only and stem.split("_")[0] not in only:
            continue
        final = os.path.join(OUT, stem + alt + ".png")
        if os.path.exists(final):
            continue
        jobs.append((stem + alt, raw, final))
    return jobs


def fit_canvas(src, dst):
    """等比缩放进 CANVAS 方形画布并居中，绝不拉伸。"""
    from PIL import Image
    im = Image.open(src).convert("RGBA")
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    w, h = im.size
    scale = min(CANVAS / float(w), CANVAS / float(h))
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.paste(im, ((CANVAS - nw) // 2, (CANVAS - nh) // 2), im)
    canvas.save(dst)
    return canvas.getbbox()


def _first_url(obj):
    """remove_background 的 result 是嵌套的 [[url], null]，递归挖出第一个 http 串。"""
    if isinstance(obj, str):
        return obj if obj.startswith("http") else None
    if isinstance(obj, (list, tuple)):
        for it in obj:
            u = _first_url(it)
            if u:
                return u
    if isinstance(obj, dict):
        return _first_url(obj.get("result"))
    return None


def remove_bg(raw, dst):
    """同步调用 grfal remove_background 并把结果下载到 dst。"""
    rc, out = run([sys.executable, GRFAL, "--tool", "remove_background",
                   "--file", "image_paths=" + raw, "--timeout", "280"], timeout=320)
    if rc != 0:
        return False, out.strip()[-200:]
    try:
        data = json.loads(out[out.index("{"):out.rindex("}") + 1])
    except Exception:
        return False, "返回非 JSON: " + out.strip()[-200:]
    if not data.get("success"):
        return False, "success=false: " + str(data.get("error"))[-200:]
    url = _first_url(data.get("result"))
    if not url:
        return False, "结果里没有 URL: " + str(data.get("result"))[-200:]

    import urllib.request
    tok = None
    try:
        store = os.path.expanduser(r"~\.config\grfal-api\token_store.json")
        tok = json.load(io.open(store, encoding="utf-8")).get("access_token")
    except Exception:
        pass
    req = urllib.request.Request(url)
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=180) as r, open(dst, "wb") as f:
        f.write(r.read())
    return os.path.getsize(dst) > 0, url


def has_real_alpha(path):
    """判断图是否已经是「真透明」：有 alpha 通道且四边边框基本透明。
    用来区分「gpt 原生透明直出」和「绿幕实底」，前者不需要抠图。
    注意这只是路由判据，**真正的假透明体检仍由 verify_transparency 负责**。"""
    try:
        from PIL import Image
        im = Image.open(path)
        if im.mode != "RGBA":
            return False
        a = im.convert("RGBA").split()[-1]
        w, h = a.size
        px = a.load()
        edge = []
        for x in range(0, w, max(1, w // 64)):
            edge.append(px[x, 0])
            edge.append(px[x, h - 1])
        for y in range(0, h, max(1, h // 64)):
            edge.append(px[0, y])
            edge.append(px[w - 1, y])
        clear = sum(1 for v in edge if v < 16)
        return clear >= len(edge) * 0.8
    except Exception:
        return False


def process(job, native=False):
    name, raw, final = job
    nobg = final.replace(".png", "_nobg.png")
    desp = final.replace(".png", "_despill.png")
    try:
        # 2026-09-16 起新图走 gpt 原生透明，没有绿幕 ⇒ 跳过抠图与去绿溢，
        # 但**验证闸门保留**（gpt 会输出把棋盘格烤进 RGB 的假透明）。
        if native or has_real_alpha(raw):
            rc, out = run([sys.executable, VERIFY, raw])
            if rc != 0:
                return name, "FAIL", "原生透明验证不过（可能是假透明）: " + out.strip()[-200:]
            bb = fit_canvas(raw, final)
            size = "%dx%d" % (bb[2] - bb[0], bb[3] - bb[1]) if bb else "?"
            return name, "OK", "原生透明，bbox " + size
        if not os.path.exists(nobg):
            good, info = remove_bg(raw, nobg)
            if not good:
                return name, "FAIL", "remove_background: " + str(info)

        rc, out = run([sys.executable, VERIFY, nobg])
        if rc != 0:
            return name, "FAIL", "verify(1): " + out.strip()[-200:]

        rc, out = run([sys.executable, DESPILL, "--in", nobg, "--out", desp])
        if rc != 0 or not os.path.exists(desp):
            return name, "FAIL", "despill: " + out.strip()[-200:]
        spill = re.search(r"(\d+(?:\.\d+)?)\s*(?:->|→)\s*(\d+(?:\.\d+)?)", out)

        rc, out2 = run([sys.executable, VERIFY, desp])
        if rc != 0:
            return name, "FAIL", "verify(2): " + out2.strip()[-200:]

        bb = fit_canvas(desp, final)
        size = "%dx%d" % (bb[2] - bb[0], bb[3] - bb[1]) if bb else "?"
        note = "bbox " + size
        if spill:
            note += "，绿溢 %s→%s" % (spill.group(1), spill.group(2))
        return name, "OK", note
    except Exception as e:
        return name, "FAIL", "异常: %s" % e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", default=None, help="逗号分隔的 ID 列表")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--native-alpha", action="store_true",
                    help="强制按 gpt 原生透明处理（跳过抠图与去绿溢，仍跑验证闸门）。"
                         "不加也会自动识别：图已有有效 alpha 时自动走这条")
    a = ap.parse_args()

    only = set(a.only.split(",")) if a.only else None
    jobs = find_jobs(only)
    print("待处理 %d 件" % len(jobs))
    for n, r, f in jobs:
        print("  *", n)
    if a.dry or not jobs:
        return 0

    ok = fail = 0
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(process, j, a.native_alpha) for j in jobs]
        for fu in as_completed(futs):
            name, flag, note = fu.result()
            if flag == "OK":
                ok += 1
            else:
                fail += 1
            print("[%s] %s  %s" % (flag, name, note))
            sys.stdout.flush()
    print("\n完成：成功 %d / 失败 %d" % (ok, fail))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
