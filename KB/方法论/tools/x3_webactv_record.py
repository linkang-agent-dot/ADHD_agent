"""X3 网页版节日活动 · 实点录屏（无头 Chrome，带中文字幕条）

前提：本地服 + x3_webactv_devgw.py 网关已起（http://localhost:8770）。
  python x3_webactv_record.py --out <目录> [--base http://localhost:8770] [--chrome <chrome.exe>]
产出：<目录>\\webactv_<时间>.webm（Playwright 原始录像），以及同名 .mp4（有 ffmpeg 时自动转）。

剧本写在 SCENARIOS[名字] 里（--scenario 选）：每段 = (活动 cfgId, [(字幕, 动作, 参数, 停留秒)])，动作 = click(x,y) / wait。
坐标按 430x900 竖屏取（与 H5 原生面板 1080x1920 等比缩放）。换节日/换按钮位置改 SCRIPT 即可。
"""
import argparse
import base64
import sys
import os
import shutil
import subprocess
import time
from playwright.sync_api import sync_playwright

VIEW = {"width": 430, "height": 900}

SCENARIOS = {}
SCENARIOS["main"] = [
    (101410, [
        ("万圣签到：读的是服务端真实进度（第1、7天已领）", "wait", None, 3),
        ("点第4天（未签）→ 出现补签按钮", "click", (85, 565), 2.5),
        ("点「立即完成」补签：服务端扣钻、发奖", "click", (215, 733), 4),
        ("关掉奖励弹窗：第4天变为已领", "click", (215, 818), 3),
    ]),
    (101041, [
        ("万圣福箱：右侧钥匙数 = 服务端背包", "wait", None, 3),
        ("点「开启1次」：服务端开箱，扣1把钥匙", "click", (118, 793), 6),
        ("额外奖励计数 +1，钥匙 -1（与服务端一致）", "wait", None, 3),
    ]),
    (101043, [
        ("万圣扭蛋机：顶部扭蛋币/扭蛋券 = 服务端背包", "wait", None, 3),
        ("点普通机「X1 立即开启」：服务端抽奖", "click", (63, 520), 6),
        ("关掉抽奖结果", "click", (394, 186), 2),
        ("打开礼包：价格为金砖（不走平台支付）", "click", (378, 90), 3.5),
        ("点 4999 金砖档：服务端扣 4999 金砖并发货", "click", (215, 697), 5),
        ("顶部扭蛋币/扭蛋券随发货增加", "wait", None, 3),
    ]),
]

# 金砖闭环：不足 → 去充值 → 充值中心 → 到账 → 再买成功
# 录前先用 GM 把测试号金砖调到不够买 9999：!gm @<uid> GMRemoveInnerCurrency <美元数>（单位美元，×100=金砖）
SCENARIOS["goldbrick"] = [
    (101043, [
        ("金砖流程：万圣扭蛋机 · 高级扭蛋券礼包（礼包按金砖定价）", "wait", None, 3),
        ("打开礼包（前两档已买，第三档 9999 金砖）", "click", (378, 90), 3.5),
        ("点 9999 金砖档 → 当前金砖不够", "click", (350, 697), 3),
        ("弹出「金砖不足」（同游戏内弹窗）：当前 / 本次需要", "wait", None, 4),
        ("点「去充值金砖」→ 新页面打开官方金砖充值中心", "sel", "#x3wh-go", 1),
        ("（新页面）金砖充值中心：与游戏内跳转同一地址", "popup", None, 6),
        ("模拟在充值中心付款 $99.99 → 平台回调到账 10,500 金砖（本地用 GM 代替真实支付）", "gm", "GMOapPaySimulate com.gamename.oap.99.99", 5),
        ("回到活动页：页面 2 秒轮询，余额已刷新", "wait", None, 3),
        ("重新打开礼包（金砖不足时礼包窗会自动关闭）", "click", (378, 90), 3.5),
        ("再点 9999 金砖档 → 扣 9999 金砖、发货成功", "click", (350, 697), 5),
        ("关掉奖励弹窗，扭蛋币/扭蛋券到账", "click", (215, 818), 3),
        ("再开礼包：三档全部已购", "click", (378, 90), 4),
    ]),
]

CAPTION_JS = """(t) => {
  let el = document.getElementById('__cap');
  if (!el) {
    el = document.createElement('div'); el.id = '__cap';
    el.style.cssText = 'position:fixed;left:0;right:0;top:0;z-index:2147483647;padding:8px 10px;'
      + 'background:rgba(0,0,0,.78);color:#ffe9a8;font:600 15px/1.35 "Microsoft YaHei",sans-serif;pointer-events:none';
    document.body.appendChild(el);
  }
  el.textContent = t;
}"""

PIP_JS = """(b64) => {
  const w = document.createElement('div'); w.id = '__pip';
  w.style.cssText = 'position:fixed;inset:44px 14px 14px;z-index:2147483640;background:#000;border:3px solid #ffd77a;'
    + 'border-radius:10px;overflow:hidden;box-shadow:0 10px 40px rgba(0,0,0,.6)';
  w.innerHTML = '<img style="width:100%;height:100%;object-fit:cover;object-position:top" src="data:image/png;base64,' + b64 + '">';
  document.body.appendChild(w);
}"""

DOT_JS = """([x, y]) => {
  const d = document.createElement('div');
  d.style.cssText = `position:fixed;left:${x-16}px;top:${y-16}px;width:32px;height:32px;border-radius:50%;`
    + 'border:3px solid #ff4d4f;z-index:2147483646;pointer-events:none;transition:opacity .8s';
  document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; }, 600); setTimeout(() => d.remove(), 1500);
}"""


# 无 DLC 网页购买 → 奖励到账 → 关联累充/挚礼进度联动（10-27）
SCENARIOS["buyverify"] = [
    (100651, [
        ("买之前：万圣累充 4000 档进度（只认节日礼包积分）", "wait", None, 4),
    ]),
    (100661, [
        ("买之前：万圣挚礼已攒满 8,000/8,000（封顶，可领，与游戏内一致）", "wait", None, 4),
    ]),
    (103014, [
        ("万圣每日礼包：第1天礼包按金砖定价 499（不走平台支付）", "wait", None, 3),
        ("点 499 金砖：服务端扣金砖、发货", "click", (217, 803), 4),
        ("收到物品：罗盘/钥匙/钻石/VIP点，第1天打勾", "wait", None, 3),
        ("点确认", "click", (215, 818), 2),
    ]),
    (100651, [
        ("回到万圣累充：进度 +50（$4.99 礼包 = 50 积分）", "wait", None, 4),
    ]),
    (100661, [
        ("万圣挚礼：已封顶仍为 8,000/8,000（服务端也是 8000，封顶不再显示增加）", "wait", None, 4),
    ]),
]

# 付费全链路（10-27）：录前先把金砖调到不够 499（GMRemoveInnerCurrency 单位美元），每日礼包要按 ark 方式部署出未买的新实例
SCENARIOS["pay"] = [
    (100651, [
        ("付费链路 · 买之前：万圣累充 4000 档进度", "wait", None, 4),
    ]),
    (103013, [
        ("万圣每日礼包第1天：标价 499 金砖（$4.99 × 100），不走平台支付", "wait", None, 3),
        ("点 499：当前只有 161 金砖，不够", "click", (217, 803), 3),
        ("弹「金砖不足」：当前余额 / 本次需要（服务端校验，不是前端算）", "wait", None, 4),
        ("点「去充值金砖」→ 新页面打开官方金砖充值中心（与游戏内同一地址）", "sel", "#x3wh-go", 1),
        ("（新页面）金砖充值中心：玩家在这里付真钱买金砖", "popup", None, 6),
        ("模拟付款 $99.99 → 平台回调 → 服务端到账 10,500 金砖（本地用 GM 代替真实支付）", "gm", "GMOapPaySimulate com.gamename.oap.99.99", 5),
        ("回到活动页：页面自动刷新，余额已够", "wait", None, 3),
        ("再点 499：服务端扣 499 金砖、计累计付费/累充积分、发货", "click", (217, 803), 4),
        ("收到物品，第1天打勾", "wait", None, 3),
        ("点确认", "click", (215, 818), 2),
    ]),
    (100651, [
        ("回到万圣累充：+50 积分（$4.99 礼包 = 50 积分，与游戏内金砖直购同一套计算）", "wait", None, 5),
    ]),
]

def main():
    ap = argparse.ArgumentParser(description="X3 网页活动实点录屏")
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", default="http://localhost:8770")
    ap.add_argument("--uid", type=int, default=30978, help="gm 步骤用的测试号")
    ap.add_argument("--sid", type=int, default=3080, help="gm 步骤连的本地服")
    ap.add_argument("--scenario", default="main", choices=sorted(SCENARIOS))
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=args.chrome, headless=True)
        ctx = b.new_context(viewport=VIEW, record_video_dir=args.out, record_video_size=VIEW)
        pg = ctx.new_page()
        popups = []
        ctx.on("page", lambda p2: popups.append(p2))
        for cfg, steps in SCENARIOS[args.scenario]:
            pg.goto(f"{args.base}/?raw=1&activity={cfg}", wait_until="load", timeout=180000)
            pg.wait_for_function("document.querySelector('#app')?.dataset?.nativeBootstrap==='ready'", timeout=120000)
            pg.wait_for_timeout(2500)
            for caption, kind, xy, stay in steps:
                pg.evaluate(CAPTION_JS, caption)
                if kind == "click":
                    pg.wait_for_timeout(700)
                    pg.evaluate(DOT_JS, list(xy))
                    pg.mouse.click(*xy)
                elif kind == "gm":  # 执行一条玩家 GM（x3_gm.py，同目录）
                    gm = os.path.join(os.path.dirname(os.path.abspath(__file__)), "x3_gm.py")
                    subprocess.run([sys.executable, gm, "--sid", str(args.sid), "--wait", "8", f"!gm @{args.uid} {xy}"],
                                   capture_output=True, timeout=120)
                elif kind == "popup":  # 把新开页面截图叠在主页面上（画中画），录像里能看到跳转结果
                    if popups:
                        pp = popups[-1]
                        try:
                            pp.wait_for_load_state("networkidle", timeout=30000)
                        except Exception:
                            pass
                        pp.wait_for_timeout(2500)
                        print("新页面地址:", pp.url)
                        shot = base64.b64encode(pp.screenshot()).decode()
                        pg.evaluate(PIP_JS, shot)
                        pg.wait_for_timeout(int(stay * 1000))
                        pg.evaluate("() => document.getElementById('__pip')?.remove()")
                        pp.close()
                        continue
                elif kind == "sel":  # 按元素点（宿主外壳弹窗等坐标不固定的）
                    pg.wait_for_timeout(700)
                    box = pg.locator(xy).bounding_box()
                    if box:
                        pg.evaluate(DOT_JS, [box["x"] + box["width"] / 2, box["y"] + box["height"] / 2])
                    pg.locator(xy).click()
                pg.wait_for_timeout(int(stay * 1000))
        video = pg.video.path()
        ctx.close()
        b.close()

    webm = os.path.join(args.out, f"webactv_{args.scenario}_{stamp}.webm")
    shutil.move(video, webm)
    print("webm:", webm)
    if shutil.which("ffmpeg"):
        mp4 = webm[:-5] + ".mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", webm, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", mp4], check=True)
        print("mp4:", mp4)


if __name__ == "__main__":
    main()
