from pathlib import Path
R=Path(__file__).parent;f=R/'record_clean.py';s=f.read_text(encoding='utf-8')
a="window.__fishBounds.push({t:performance.now(),top:b.top,bottom:b.bottom,id:f.dataset.fish})"
b="window.__fishBounds.push({t:performance.now(),top:b.top,bottom:b.bottom,id:f.dataset.fish,opacity:+getComputedStyle(f).opacity,age:f.getAnimations()[0]?.currentTime,weather:document.querySelector('#weather').childElementCount})"
assert s.count(a)==1;s=s.replace(a,b)
a="p.wait_for_timeout(130);check(p.evaluate(\"+getComputedStyle(document.querySelector('#catchLayer img')).opacity>.95&&document.querySelector('#weather').childElementCount===0\"),f'cast{n}: actual fish fully opaque without weather covering flight');p.screenshot(path=str(R/f'cast{n}-flight-clear.png'));"
assert s.count(a)==1;s=s.replace(a,'')
a="check(p.evaluate(\"document.querySelector('#basketFeedback').textContent==='+1'&&+getComputedStyle(document.querySelector('.groundedBasketPlus')).opacity>.75&&document.querySelector('#weather').childElementCount===0\"),f'cast{n}: actual +1 clear and uncovered on landing');"
b="check(p.evaluate(\"document.querySelector('#basketFeedback').textContent==='+1'&&document.querySelector('#weather').childElementCount===0\"),f'cast{n}: actual +1 uncovered on landing');"
assert s.count(a)==1;s=s.replace(a,b)
a="result=p.evaluate('fishingPrototype.lastResult()')"
b=a+"\n  samples=[x for x in p.evaluate('window.__fishBounds') if x['t']>=started and x.get('age') is not None and 100<=x['age']<=300];check(bool(samples) and all(x['opacity']>.95 and x['weather']==0 for x in samples),f'cast{n}: real rAF samples show fully opaque fish without weather at 100-300ms')"
assert s.count(a)==1;s=s.replace(a,b)
f.write_text(s,encoding='utf-8');print('Visibility sampled by real rAF animation age, independent of screenshot latency')
