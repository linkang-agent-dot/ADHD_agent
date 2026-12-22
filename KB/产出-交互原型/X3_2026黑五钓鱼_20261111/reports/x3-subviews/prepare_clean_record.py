from pathlib import Path
R=Path(__file__).parent;P=R.parents[1]
s=(R.parent/'master-only/record_clean.py').read_text(encoding='utf-8').replace('/master-only\'','/x3-subviews\'')
needle=" bounds=p.evaluate('window.__fishBounds');"
assert needle in s
insert=''' subviews=[]
 def visit(name,code):
  started=p.evaluate('performance.now()');p.evaluate(code);p.wait_for_timeout(350);p.screenshot(path=str(R/('record-'+name+'.png')));p.wait_for_timeout(950);subviews.append({'view':name,'t':started});p.evaluate('closeOverlay()');p.wait_for_timeout(180)
 for name,code in [('piggy','piggy()'),('world','ranking(false)'),('daily','ranking(true)'),('rank-reward',"X3UI.rank(true,'reward')"),('rod','rods()'),('achievement','achievement()'),('baitpacks','baitPacks()'),('basket','basket()'),('select','select()'),('book','book()'),('record','X3UI.record()'),('info','X3UI.info()'),('itemtips',"onAction('x3item','9201070')"),('confirm',"X3UI.rodBuy('4903086')")]:visit(name,code)
 # Actual catch result flow also covers skip, level unlock and world-record branches.
 p.evaluate("()=>{S.levelExp=19;S.rod=3;S.skip=true;S.multi=1;S.bait+=20;S.orderFishIds=X3UI.unlocked().slice(0,3);S.orderQuality=1;S.targetHits=S.orderFishIds.slice(0,2);S.selected=S.orderFishIds[2];S.forceWorldRecord=S.selected;persist()}");p.wait_for_timeout(900);subviews.append({'view':'target-before','t':p.evaluate('performance.now()')});p.screenshot(path=str(R/'record-target-before.png'));started=p.evaluate('performance.now()');p.locator('#cast').click();phase(p,'result');p.wait_for_function("modal==='reward'");p.wait_for_timeout(900);subviews.append({'view':'skip-single-result','t':p.evaluate('performance.now()')});p.locator('[data-action=rewardclose]').dispatch_event('click');p.wait_for_function("modal==='worldrecord'");p.wait_for_timeout(350);subviews.append({'view':'worldrecord','t':p.evaluate('performance.now()')});p.screenshot(path=str(R/'record-worldrecord.png'));p.wait_for_timeout(1000);p.locator('[data-action=x3afterrecord]').click();p.wait_for_function("modal==='levelup'");p.wait_for_timeout(350);subviews.append({'view':'levelup','t':p.evaluate('performance.now()')});p.screenshot(path=str(R/'record-levelup.png'));p.wait_for_timeout(1000);p.locator('#overlay [data-action=close]').first.click();p.wait_for_timeout(500);subviews.append({'view':'target-after','t':p.evaluate('performance.now()')});p.screenshot(path=str(R/'record-target-after.png'));p.wait_for_timeout(1000)
'''
s=s.replace(needle,insert+" x3events=p.evaluate('X3UI.events');\n"+needle)
s=s.replace("'flows':flows}","'flows':flows,'subviews':stamp(subviews),'x3_events':stamp(x3events)}")
(R/'record_clean.py').write_text(s,encoding='utf-8');(R/'source-info.json').write_bytes((R.parent/'master-only/source-info.json').read_bytes());print('Prepared continuous actual-browser recording; no frame stitching or notes panel')
