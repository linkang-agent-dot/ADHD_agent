# -*- coding: utf-8 -*-
import sys, re, time, random
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
url = "https://flights.ctrip.com/online/list/oneway-ctu-bkk?depdate=2026-12-14"
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    ctx = b.new_context(user_agent=UA, viewport={"width":1920,"height":1080}, locale="zh-CN", timezone_id="Asia/Shanghai")
    pg = ctx.new_page()
    pg.goto(url, timeout=60000)
    time.sleep(random.uniform(6,9))
    t = pg.inner_text('body')
    open(r'C:\ADHD_agent\openclaw\workspace\_tmp_page.txt','w',encoding='utf-8').write(t)
    print("len:", len(t))
    print("blocked:", 'whaleguard' in t.lower())
    for kw in ['直飞','¥','低价','日历','推荐']:
        print(kw, t.count(kw))
    idx=[m.start() for m in re.finditer('直飞',t)]
    for i in idx[:10]:
        print(repr(t[max(0,i-80):i+80]))
    b.close()
