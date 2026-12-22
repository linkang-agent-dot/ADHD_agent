"""Validate and render the X3 Christmas monitor HTML (12-21 version: + UI plate / UITape section, + pack mapping)."""
import json
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
report = Path(sys.argv[1]).resolve()
out = Path(__file__).parent
html = report.read_text(encoding="utf-8")
match = re.search(r"const allDays = (.*?);\s*\n", html)
assert match, "Missing daily data"
days = json.loads(match.group(1))
assert isinstance(days, list) and days
for day in days:
    assert abs(day["total"] - day["festival"] - day["non_festival"]) <= 1
    assert abs(sum(day["modules"].values()) - day["festival"]) <= len(day["modules"])
assert "其他节日礼包" not in {m for d in days for m, v in d["modules"].items() if v}, "白名单仍有包掉进其他节日礼包"
assert "D0 = 12-14 08:00" in html
# 投放线：不应再有未归线模块
unl = re.search(r"未归线模块：([^<]*)", html)
assert not unl, f"仍有未归线模块：{unl.group(1) if unl else ''}"
# UI plate 一节
assert "UI plate：点击空置率与动线" in html, "缺 UI plate 一节"
for k in ("① 各界面死点", "② 死点热点", "③ 点击动线", "④ 发布前后", "全游戏基线", "UIActvVoyage", "UIActvCrafting"):
    assert k in html, f"UI plate 缺：{k}"
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(report.as_uri(), wait_until="load")
    page.screenshot(path=str(out / "report.png"), full_page=False)
    assert page.title().startswith("X3圣诞日报")
    assert page.locator("canvas").count() > 0
    sec = page.locator("div.section.ut")
    assert sec.count() == 1, sec.count()
    # 全天页签里各节可能在不同 tab：把 UI plate 一节滚到视口并截图
    page.evaluate("document.querySelectorAll('div.section.ut details').forEach(d=>d.open=false)")
    try:
        sec.scroll_into_view_if_needed(timeout=3000)
        sec.screenshot(path=str(out / "uiplate.png"))
        shot = "uiplate.png"
    except Exception as e:
        shot = f"未截到（该节在非当前页签里：{str(e)[:60]}）"
    assert not errors, errors
    browser.close()
rows = len(re.findall(r"<code>UI[A-Za-z]+</code>", html.split("UI plate：点击空置率与动线", 1)[1]))
result = {"report": str(report), "days": len(days), "last_day": {k: days[-1].get(k) for k in ("date", "total", "festival", "non_festival")},
          "page_errors": errors, "uiplate_window_mentions": rows, "uiplate_screenshot": shot}
(out / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False))
