"""Validate and render a festival daily HTML, without uploading its contents."""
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
assert "其他节日礼包" not in {m for d in days for m, v in d["modules"].items() if v}
assert "D0 = 12-14 08:00" in html
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(report.as_uri(), wait_until="load")
    page.screenshot(path=str(out / "report.png"), full_page=False)
    assert page.title().startswith("X3圣诞日报")
    assert page.locator("canvas").count() > 0
    assert not errors, errors
    browser.close()
result = {"report": str(report), "days": len(days), "last_day": days[-1], "page_errors": errors}
(out / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False))
