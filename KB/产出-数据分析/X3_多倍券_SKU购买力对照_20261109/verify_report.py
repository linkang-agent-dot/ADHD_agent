"""Audit final-file data, interactions, rendering and isolated offline portability."""
from pathlib import Path
import hashlib
import json
import math
import shutil
import sys
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'多倍券_19SKU经营与购买力对照_FINAL.html'
g=json.loads((ROOT/'ground_truth.json').read_text(encoding='utf-8'))
raw=json.loads((ROOT/'sources/configuration.json').read_text(encoding='utf-8'))
rows={x['id']:x for x in g['catalog']}
items={x['ID']:x for x in raw['items']}
assert len(g['selected_ids'])==19 and len(rows)==62
assert g['audit']['explicit_catalog_left_join'] and not g['price_mismatches']
assert rows['2810040']['sales30']['orders']==0
assert rows['19220']['sales30']['orders']==3725
assert rows['4903008']['components']['dungeon_stamina']['quantity']==440
for c in g['catalog']:
    # Recompute normalized content from archived rewards and Item.UseParameter.
    rr=[x for x in raw['rewards'] if x['RewardID']==c['reward_id']]
    # Shared RewardID may be referenced more than once in a catalog snapshot.
    rr=list({x['ID']:x for x in rr}.values())
    if c['family']=='地牢药水包':
        assert sum(int(x['MinNum'])*int(items[x['ItemID']]['UseParameter']) for x in rr)==c['components']['dungeon_stamina']['quantity']
    if c['family']=='通用加速礼包':
        durations={'11001':1,'11002':5,'11004':60}
        minutes=sum(int(x['MinNum'])*durations[x['ItemID']] for x in rr if x['ItemID'] in durations)
        assert math.isclose(minutes/60,c['components']['speed_hours']['quantity'])
    for bid in c['higher_ids']:
        b=rows[bid]
        assert b['price']>c['price'] and b['family']==c['family']
        for key,value in c['vs_higher'][bid].items():
            a=c['components'][key]['quantity'];v=b['components'][key]['quantity']
            expected=2*a*b['price']/(v*c['price'])-1
            assert math.isclose(expected,value,rel_tol=1e-10,abs_tol=1e-10)

EVIDENCE=ROOT/'网页验证';EVIDENCE.mkdir(exist_ok=True)
isolated=Path('D:/CodexEvidence/coupon3740-sku-20261109');isolated.mkdir(parents=True,exist_ok=True)
copy=isolated/'report.html';shutil.copy2(SOURCE,copy)
result=dict(source=str(SOURCE),sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),views=[],
            data_audit=dict(selected=19,catalog=62,explicit_left_join=124,formula_recomputed=True))
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True)
    for name,size,path in [('desktop',dict(width=1440,height=1000),SOURCE),
                           ('mobile',dict(width=390,height=900),SOURCE),
                           ('isolated',dict(width=1440,height=1000),copy)]:
        page=browser.new_page(viewport=size)
        errors=[];external=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('request',lambda req:external.append(req.url) if req.url.startswith(('http:','https:')) else None)
        page.goto(path.as_uri(),wait_until='load')
        embedded=page.locator('#ground-truth').text_content()
        assert json.loads(embedded)==g
        assert page.locator('.sku').count()==19
        assert page.locator('#power tbody tr').count()==19
        assert page.locator('#sales tbody tr').count()==19
        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
        assert not page.locator('img:not([src^="data:"])').count()
        # Each row displays the same computed value, not only an embedded audit payload.
        for i in g['selected_ids']:
            c=rows[i];row=page.locator(f'#sales tr[data-sku="{i}"]')
            assert row.locator('td').nth(1).inner_text()==f'{c["sales30"]["orders"]:,}'
            assert row.locator('td').nth(3).inner_text()==f'${c["sales30"]["gmv"]:,.2f}'
            assert c['location'] in page.locator(f'#power tr[data-sku="{i}"]').inner_text()
        page.screenshot(path=str(EVIDENCE/f'{name}_full.png'),full_page=True)
        page.locator('#search').fill('19220')
        assert page.locator('.sku:not(.hidden)').count()==1
        page.locator('#expand').click()
        assert page.locator('#sku-19220').get_attribute('open') is not None
        page.locator('#sku-19220').screenshot(path=str(EVIDENCE/f'{name}_treatment.png'))
        page.locator('#search').fill('')
        page.locator('#collapse').click()
        page.locator('#family').select_option(label='地牢药水包')
        assert page.locator('.sku:not(.hidden)').count()==3
        page.locator('#family').select_option('')
        page.locator('#search').fill('2810077')
        page.locator('#expand').click()
        page.locator('#sku-2810077').screenshot(path=str(EVIDENCE/f'{name}_adventure.png'))
        assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
        assert not errors and not external,(errors,external)
        result['views'].append(dict(name=name,path=str(path),visible_skus=19,search=True,family_filter=True,
          expand_collapse=True,no_document_overflow=True,external_requests=external,js_errors=errors))
        page.close()
    browser.close()
(EVIDENCE/'render_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
