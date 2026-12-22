import sys,json
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from pathlib import Path
from unity_bridge import Bridge
out=r'D:/KB_录屏过程稿/产出-数值设计/X3_月卡会员化_券载体_20261113/页签外语_20261118'
spec=(out+'\n'+Path('langs.txt').read_text(encoding='utf-8')).replace('\r','').replace('\n',chr(182))
code=Path('measure.cs.txt').read_text(encoding='utf-8').replace('__SPEC__',spec.replace('"','""'))
b=Bridge(timeout=600)
try: r=b.call('execute_code',{'action':'execute','code':code,'safety_checks':False},retries=0)
finally: b.close()
res=r.get('result',{})
txt=res.get('data',{}).get('result') if res.get('success') else json.dumps(r,ensure_ascii=False)[:4000]
print(txt); Path(out,'measure_result.txt').write_text(str(txt),encoding='utf-8')
