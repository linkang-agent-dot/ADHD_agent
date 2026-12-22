"""独立项目美元口径的交付约束，防回渲染误恢复跨项目借价。"""
import json,math,hashlib
from research import ROOT,save

v=json.loads((ROOT/'evidence/per_bait_native_usd.json').read_text('utf-8'))
s=json.loads((ROOT/'evidence/report_sections.json').read_text('utf-8'))
checks=[]
def ck(n,ok):checks.append({'name':n,'passed':bool(ok)})
ck('presentation USD',v['presentation_currency']=='USD')
p2=v['P2'];src=ROOT/p2['source_snapshot']
ck('P2 independent snapshot SHA',hashlib.sha256(src.read_bytes()).hexdigest()==p2['source_sha256'])
raw=json.loads(src.read_text('utf-8'))
book={r[0]:r for r in raw['rows'] if r and r[0].isdigit()}
u=100/float(book['11111101'][3]);fish=100/float(book['11111154'][3])
ck('P2 native source success',raw['status']=='READ_SUCCESS' and p2['access_status']=='AUTHORIZED_READ_SUCCESS')
ck('P2 own native prices',math.isclose(p2['unit_values']['universal_minute_usd'],u) and math.isclose(p2['unit_values']['residual_fish_usd'],fish))
ck('P2 train cross-check',math.isclose(100/float(book['11111156'][3])/4,fish))
for x in p2['historical']:
    ev=x['universal_speed_minutes_per_bait']*u+x['training_speed_minutes_per_bait']*fish/15
    ck(x['period']+' native total',math.isclose(ev,x['usd_per_bait']))
    ck(x['period']+' native route cash ratio',math.isclose(ev/(99.99/500),x['usd_return_ratio']))
for x in p2['shop']:
    ck('P2 native shop '+str(x['p2_id']),math.isclose(x['native_usd_per_item'],100/float(book[str(x['p2_item'])][3])))
ck('P2 recovery not falsely optimal',set(p2['shop_above_recovery'])=={21162501,21162503,21165391,21165392})
ck('X3 L1 own USD',math.isclose(v['X3']['levels'][0]['usd_per_bait'],.57599956))
ck('X3 L8 own USD',math.isclose(v['X3']['levels'][-1]['usd_per_bait'],.649999375))
for x in v['P2']['historical']:
    ck(x['period']+' physical coin to minutes',math.isclose(x['universal_speed_minutes_per_bait'],3*x['coin_per_bait']))
for sec in [s[0],s[-1]]:
    for i,b in enumerate(sec['blocks']):
        if b['type']=='table':ck(sec['key']+' USD/physical table headers '+str(i),not any('钻' in h for h in b['headers']))
text=(ROOT/'钓鱼数值摸底报告_20261105.md').read_text('utf-8')
ck('withdraw old P2 absolute claim','现撤回作为跨项目价值结论' in text)
ck('no X3 substitution','不能用X3单价代入' in text)
result={'passed':all(c['passed'] for c in checks),'checks':checks,
        'html_sha256':hashlib.sha256((ROOT/'钓鱼数值摸底报告_单文件_20261105.html').read_bytes()).hexdigest()}
save(ROOT/'evidence/native_usd_verification.json',result)
print('native USD checks',len(checks),'passed',sum(c['passed'] for c in checks))
raise SystemExit(0 if result['passed'] else 1)
