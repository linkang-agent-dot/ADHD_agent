from __future__ import annotations

import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "即梦投喂台_军训白T_V07.html"
QC = ROOT.parent / "qc"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

if not HTML.exists():
    raise FileNotFoundError(HTML)
if not CHROME.exists():
    raise FileNotFoundError(CHROME)

results: dict[str, object] = {}
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=str(CHROME))

    desktop = browser.new_page(viewport={"width": 1440, "height": 1600})
    desktop.goto(HTML.as_uri(), wait_until="load")
    desktop.wait_for_selector(".card")
    desktop.wait_for_timeout(1000)
    desktop.screenshot(path=str(QC / "jimeng_web_desktop.png"), full_page=False)
    results["desktop_shots"] = desktop.locator(".card").count()
    results["desktop_images"] = desktop.locator(".frame img").count()

    mobile = browser.new_page(
        viewport={"width": 390, "height": 844},
        device_scale_factor=1,
        is_mobile=True,
        has_touch=True,
    )
    mobile.goto(HTML.as_uri(), wait_until="load")
    mobile.wait_for_selector(".card")
    mobile.wait_for_timeout(1000)
    mobile.screenshot(path=str(QC / "jimeng_web_mobile.png"), full_page=False)
    metrics = mobile.evaluate(
        """() => ({
          innerWidth: window.innerWidth,
          scrollWidth: document.documentElement.scrollWidth,
          bodyScrollWidth: document.body.scrollWidth,
          loadedImages: [...document.images].filter(i => i.complete && i.naturalWidth > 0).length
        })"""
    )
    results["mobile"] = metrics
    mobile.locator('[data-copy="S01"]').click()
    mobile.wait_for_timeout(300)
    results["copy_toast"] = mobile.locator("#toast").inner_text()

    with mobile.expect_download() as download_info:
        mobile.locator('[data-dl="S01|1"]').click()
    results["download_name"] = download_info.value.suggested_filename
    browser.close()

assert results["desktop_shots"] == 7, results
assert results["desktop_images"] == 16, results
assert metrics["innerWidth"] == 390, results
assert metrics["scrollWidth"] <= 390, results
assert metrics["bodyScrollWidth"] <= 390, results
assert metrics["loadedImages"] == 16, results
assert "已复制" in str(results["copy_toast"]), results
assert str(results["download_name"]).endswith("M01A_visible_trace.png"), results

print(json.dumps(results, ensure_ascii=False, indent=2))
