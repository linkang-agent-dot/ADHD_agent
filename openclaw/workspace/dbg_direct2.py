import re, time, random, sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')

url = "https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-02"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

def probe(label, launch_kw, ctx_kw):
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True, **launch_kw)
            ctx = b.new_context(**ctx_kw)
            pg = ctx.new_page()
            pg.goto(url, timeout=40000)
            time.sleep(6)
            txt = pg.inner_text('body')
            print(f"[{label}] LEN={len(txt)} title={pg.title()!r} head={txt[:200]!r}")
            b.close()
    except Exception as e:
        print(f"[{label}] ERROR {e}")

probe("headless-shell", {}, {"user_agent": UA, "locale": "zh-CN"})
probe("chrome-channel", {"channel": "chrome"}, {"user_agent": UA, "locale": "zh-CN"})
