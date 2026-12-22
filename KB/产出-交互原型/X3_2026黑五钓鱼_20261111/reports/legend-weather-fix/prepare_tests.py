from pathlib import Path
import shutil
R=Path(__file__).parent;old=R.parent/'reward-runtime-v1'
for n in ['source-info.json','verify_boundaries.py','summarize_delivery.py']:shutil.copyfile(old/n,R/n)
s=(old/'record_clean.py').read_text(encoding='utf-8').replace('/harvest-approved','/legend-weather-fixed')
a="phase(p,'reeling');p.screenshot(path=str(R/f'cast{n}-reeling.png'))"
b=a+"\n  check(p.evaluate(\"document.querySelectorAll('#weather .rain,#weather .speedRay').length===0\"),f'cast{n}: no diagonal rain or white speed veil');check(p.evaluate(\"getComputedStyle(document.querySelector('#weather')).backgroundColor==='rgba(0, 0, 0, 0)'&&+getComputedStyle(document.querySelector('#weather')).zIndex<+getComputedStyle(document.querySelector('#catchLayer')).zIndex\"),f'cast{n}: sea atmosphere transparent and below UI fish');check(p.evaluate(\"document.querySelectorAll('#weather .seaAccent').length\")==int(q>1),f'cast{n}: rarity keeps only local sea accent')"
assert s.count(a)==1;s=s.replace(a,b)
a="phase(p,'lifting');p.wait_for_function"
b="phase(p,'lifting');check(p.evaluate(\"document.querySelector('#weather').childElementCount===0&&document.querySelector('#weather').className===''\"),f'cast{n}: weather removed before lift');p.wait_for_function"
assert s.count(a)==1;s=s.replace(a,b)
a="p.screenshot(path=str(R/f'cast{n}-handoff.png'));p.wait_for_function"
b="p.screenshot(path=str(R/f'cast{n}-handoff.png'));p.wait_for_timeout(130);check(p.evaluate(\"+getComputedStyle(document.querySelector('#catchLayer img')).opacity>.95&&document.querySelector('#weather').childElementCount===0\"),f'cast{n}: actual fish fully opaque without weather covering flight');p.screenshot(path=str(R/f'cast{n}-flight-clear.png'));p.wait_for_function"
assert s.count(a)==1;s=s.replace(a,b)
a="p.screenshot(path=str(R/f'cast{n}-landing.png'));phase(p,'result');"
b="check(p.evaluate(\"document.querySelector('#basketFeedback').textContent==='+1'&&+getComputedStyle(document.querySelector('.groundedBasketPlus')).opacity>.75&&document.querySelector('#weather').childElementCount===0\"),f'cast{n}: actual +1 clear and uncovered on landing');p.screenshot(path=str(R/f'cast{n}-landing.png'));phase(p,'result');"
assert s.count(a)==1;s=s.replace(a,b)
(R/'record_clean.py').write_text(s,encoding='utf-8')
print('Reused proven flow and boundary checks; added weather lifecycle/layer/visibility assertions')
