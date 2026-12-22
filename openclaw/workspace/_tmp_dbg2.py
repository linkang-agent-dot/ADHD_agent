# -*- coding: utf-8 -*-
import sys, re, time, random
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
sys.path.insert(0, r'C:\ADHD_agent\openclaw\workspace')
import ctrip_tracker as ct

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ua = random.choice(ct.USER_AGENTS)
    vp = random.choice(ct.VIEWPORTS)
    print("UA:", ua)
    context = browser.new_context(user_agent=ua, viewport=vp, locale="zh-CN", timezone_id="Asia/Shanghai")
    page = context.new_page()
    for date in ["2026-12-12", "2026-12-19", "2026-12-26"]:
        url = f"https://flights.ctrip.com/online/list/oneway-ctu-bkk?depdate={date}"
        page.goto(url, timeout=25000)
        time.sleep(random.uniform(2.5, 5.0))
        t = page.inner_text('body')
        blocked = 'whaleguard' in t.lower()
        print(date, "len:", len(t), "blocked:", blocked, "直飞:", t.count('直飞'), "prices:", ct.parse_calendar_prices(t, 2026, "2026-12-01", "2026-12-31")[:3])
        time.sleep(random.uniform(3.0, 7.0))
    browser.close()
