#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, re, time, random
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

MUA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1"

def try_url(name, url, ua, mobile=False, vp=None, wait=8):
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
            kw = dict(user_agent=ua, locale="zh-CN", timezone_id="Asia/Shanghai")
            if vp: kw["viewport"]=vp
            ctx = b.new_context(**kw)
            page = ctx.new_page()
            page.goto(url, timeout=35000)
            time.sleep(wait)
            t = page.inner_text('body')
            ok = "whaleguard" not in t
            print(f"[{name}] LEN={len(t)} ok={ok}")
            if ok and len(t) > 500:
                idx = t.find("直飞")
                print("   直飞 idx=", idx, repr(t[idx-60:idx+60]) if idx>0 else "")
                print("   sample:", repr(t[800:1500].replace("\n"," | ")))
            b.close()
            return ok
    except Exception as e:
        print(f"[{name}] ERR {e}")
        return False

try_url("m-swift", "https://m.ctrip.com/html5/flight/swift/domestic/CTU/TYO/2026-12-08", MUA, vp={"width":390,"height":844}, wait=10)
time.sleep(6)
try_url("m-swift-intl", "https://m.ctrip.com/html5/flight/swift/intl/CTU/TYO/2026-12-08", MUA, vp={"width":390,"height":844}, wait=10)
time.sleep(6)
try_url("www-list", "https://flights.ctrip.com/online/list/oneway-ctu-tyo?depdate=2026-12-08&cabin=y_s_c_f&adult=1&child=0&infant=0",
        MUA, vp={"width":390,"height":844}, wait=10)
