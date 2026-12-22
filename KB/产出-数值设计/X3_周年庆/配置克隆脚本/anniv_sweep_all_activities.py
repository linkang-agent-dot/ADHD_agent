# -*- coding: utf-8 -*-
r"""周年 W1 全活动实机巡检：逐个开面板 → 截图 → 出汇总图。

用户 2026-08-26：「你处理一下，然后整体过一下全部活动」

## 为什么要脚本而不是手点
12 个活动 × (打开→空转帧→截图→空转帧) ≈ 60 次桥调用，手工不可控且容易漏。
脚本跑完直接出一张汇总图，一眼看哪个界面不对。

## 关键前提（踩过的坑，别省）
1. **必须 Play 模式**：Edit 模式下 `ScreenCapture.CaptureScreenshot` 调用返回 ok 但 **PNG 永不落盘**。
2. **截图是帧末异步写盘**：调完必须再空转几帧逼它刷盘，否则文件不出现。
3. **要用运行时 activityId 而非 cfgId**：`UIHelper.OpenActivityPanel(long activityId, bool)` 收的是
   GM 创建时返回的那个雪花 id；传 cfgId 打不开。本脚本从服务端日志里反查 activityId。
4. **`DKVideo`/DK 类问题看不出来的话先查白名单**：`tableResInfo.txt` 里没有的 DK 一律解析成空，
   症状是**显示成别的活动的图**（不是白图），Edit 模式测不出来。见 memory reference_x3_client_resources。
"""
import io
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

CLIENT = r"C:\x3-project\client"
BRIDGE = os.path.join(CLIENT, "..", ".claude", "skills", "DebugUtils", "scripts", "client.py")
LOG = (r"C:\Users\linkang\AppData\Local\Temp\x3-3080-isolated-build-20260820"
       r"\game\logs\game-3080-isolated.20260826.log")
LOG_ALT = LOG.replace("20260826", "20260825")
OUT = r"C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\_实机巡检_W1"

W1 = [("101031", "周年福箱·池1凌霜"), ("101346", "周年珍宝集市·期1"), ("101348", "巡游集市·W1"),
      ("101833", "巡游拼图·W1-W2"), ("102257", "巡航通行证·W1-W2"), ("102806", "大富翁·凌霜"),
      ("101408", "签到·W1"), ("102995", "每日礼包·W1"), ("100601", "周年累充"),
      ("101037", "限时抢购·W1周末"), ("105607", "周年庆典之约"), ("10071706", "周年酒馆")]


def bridge(args, timeout=90):
    r = subprocess.run([sys.executable, BRIDGE] + args, capture_output=True, timeout=timeout)
    return r.stdout.decode("utf-8", "replace")


def tick(n=4):
    for _ in range(n):
        try:
            bridge(["eval", "--code", "UnityEngine.Time.frameCount"], timeout=40)
        except Exception:
            pass


def activity_ids():
    """从服务端日志反查 cfgId → 运行时 activityId（取最后一次成功创建）。"""
    m = {}
    for p in (LOG, LOG_ALT):
        if not os.path.exists(p):
            continue
        with io.open(p, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                g = re.search(r"AddServerActivityByCfgId (\d+) success\. activityId=(\d+)", line)
                if g:
                    m[g.group(1)] = g.group(2)
    return m


def main():
    os.makedirs(OUT, exist_ok=True)
    ids = activity_ids()
    print("从日志反查到 %d 个 activityId" % len(ids))

    res = []
    for cfg, name in W1:
        aid = ids.get(cfg)
        if not aid:
            print("  %-10s %-18s ⚠️ 日志里没有 activityId（可能未开或开失败）" % (cfg, name))
            res.append((cfg, name, None, "无 activityId"))
            continue
        try:
            bridge(["invoke", "--type", "UI.UIHelper", "--member", "OpenActivityPanel",
                    "--kind", "call", "--args", aid, "false",
                    "--arg-types", "System.Int64", "System.Boolean"])
        except Exception as e:
            res.append((cfg, name, None, "打开异常 %s" % e))
            continue
        tick(5)
        png = os.path.join(OUT, "%s_%s.png" % (cfg, name))
        try:
            bridge(["invoke", "--type", "UnityEngine.ScreenCapture", "--member", "CaptureScreenshot",
                    "--kind", "call", "--args", png])
        except Exception as e:
            res.append((cfg, name, None, "截图异常 %s" % e))
            continue
        tick(5)                                   # 帧末异步写盘，必须再 tick
        ok = os.path.exists(png)
        size = os.path.getsize(png) // 1024 if ok else 0
        print("  %-10s %-18s %s" % (cfg, name, ("✅ %dKB" % size) if ok else "🔴 PNG 未落盘"))
        res.append((cfg, name, png if ok else None, "OK" if ok else "PNG 未落盘"))

    json.dump([(c, n, s) for c, n, _, s in res],
              io.open(os.path.join(OUT, "_result.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    good = [r for r in res if r[2]]
    print("\n成功 %d/%d" % (len(good), len(W1)))

    if good:
        from PIL import Image, ImageDraw
        CW = 300
        thumbs = []
        for cfg, name, p, _ in good:
            im = Image.open(p).convert("RGB")
            thumbs.append((name, im.resize((CW, int(im.height * CW / im.width)), Image.LANCZOS)))
        mh = max(t.height for _, t in thumbs)
        cols = 4
        rows = (len(thumbs) + cols - 1) // cols
        cv = Image.new("RGB", (cols * (CW + 12) + 12, rows * (mh + 30) + 12), (28, 28, 36))
        d = ImageDraw.Draw(cv)
        for k, (name, t) in enumerate(thumbs):
            r, c = divmod(k, cols)
            x, y = 12 + c * (CW + 12), 12 + r * (mh + 30)
            d.text((x, y), name, fill=(232, 234, 240))
            cv.paste(t, (x, y + 18))
        s = os.path.join(OUT, "_汇总.png")
        cv.save(s)
        print("汇总图: %s" % s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
