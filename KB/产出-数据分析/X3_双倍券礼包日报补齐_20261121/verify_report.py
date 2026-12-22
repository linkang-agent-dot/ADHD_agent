"""本案报表验收：实际浏览器渲染、每日展开与窄屏边界；不控制用户桌面。"""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import hashlib
import json
import threading
import re
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{server.server_port}/双倍券礼包付费_核查.html", wait_until="load")
        page.get_by_text("每日成交（UTC日）", exact=True).click()
        page.screenshot(path=str(ROOT / "coupon-desktop.png"), full_page=True)
        desktop = page.locator("#coupon-pack-payments").inner_text()
        assert "$1,610.00" in desktop and "157" in desktop and "200" in desktop
        assert page.locator("details").nth(1).evaluate("el => el.open")
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=str(ROOT / "coupon-mobile.png"), full_page=True)
        overflow = page.evaluate("({body:document.documentElement.scrollWidth,viewport:innerWidth})")
        assert overflow["body"] <= overflow["viewport"], overflow
        assert not errors, errors
        actual = Path(r"C:\ADHD_agent\KB\产出-数据分析\节日日报_实时\X3黑五日报_latest.html")
        (ROOT / "现役日报_验收快照.html").write_bytes(actual.read_bytes())
        page.set_viewport_size({"width": 1440, "height": 1000})
        page.goto(f"http://127.0.0.1:{server.server_port}/现役日报_验收快照.html", wait_until="load")
        assert page.locator("#coupon-pack-payments").count() == 1
        page.locator("#coupon-pack-payments").screenshot(path=str(ROOT / "main-report-coupon-desktop.png"))
        actual_source = actual.read_text(encoding="utf-8")
        all_days = json.loads(re.search(r"const allDays = (.*?);\s*\n", actual_source, re.S).group(1))
        coupon_sum = sum(float(d.get("modules", {}).get("双倍券礼包", 0)) for d in all_days)
        assert coupon_sum == 1610 and "外显投放线" in actual_source
        assert actual.read_bytes() == actual.with_name("X3黑五日报_D8_2026-11-21.html").read_bytes()
        assert not errors, errors
        browser.close()
    server.shutdown()
    files = [ROOT / "双倍券礼包付费_核查.html", Path(r"C:\ADHD_agent\skills\x3-festival-monitor\_coupon_pack_payments.py")]
    evidence = {"desktop_and_mobile": "PASS", "daily_details_clicked": True, "js_errors": errors,
                "main_report_coupon_modules_sum": coupon_sum, "main_report_one_block": True,
                "main_report_placement_preserved": True, "latest_equals_dated": True,
                "main_report_sha256": hashlib.sha256(actual.read_bytes()).hexdigest(),
                "mobile_width": overflow, "source_sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
    (ROOT / "render_verification.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(evidence, ensure_ascii=False))


if __name__ == "__main__":
    main()
