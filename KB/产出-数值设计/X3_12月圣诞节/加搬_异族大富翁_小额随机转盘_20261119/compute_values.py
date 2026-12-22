import collections,json
from decimal import Decimal
from probe_sources import ROOT,table
EV=ROOT/'evidence'
p=json.loads((EV/'p2_rows.json').read_text(encoding='utf-8'))
d=json.loads((EV/'p2_deep_rows.json').read_text(encoding='utf-8'))
old=json.loads((EV/'p2_legacy_rows.json').read_text(encoding='utf-8'))
byiap={r['A_INT_id']:r for r in d['iap_config']}
bydrop={r['A_INT_id']:r for r in d['activity_drop']}
bytemp=collections.defaultdict(list)
for r in d['iap_template']:bytemp[r['A_INT_config_id']].append(r)
act=next(r for r in p['activity_config'] if r['A_INT_id']=='21127377')
pkgids={str(c['id']) for c in json.loads(act['A_ARR_activity_components'])}
small=[]
for pkg in p['activity_package']:
    if pkg['A_INT_id'] not in pkgids:continue
    iap=byiap[pkg['A_INT_iap']]
    statuses=json.loads(iap['A_ARR_iap_status']); status=next(r for r in statuses if r['typ']=='drop'); tab=next(r for r in statuses if r['typ']=='lc')
    drop=bydrop[str(status['id'])]; expr=json.loads(drop['A_MAP_drop']);args=expr['args']; sw=sum(a['wgt'] for a in args)
    t=bytemp[iap['A_INT_id']][0]
    fixed=0
    for k,v in t.items():
        if k.startswith('A_ARR_') and k.endswith('_items'):
            for a in json.loads(v or '[]'):
                if a.get('asset',{}).get('id')==args[0]['id']:fixed+=a['asset']['val']
    small.append({'package':pkg['A_INT_id'],'package_line':pkg['_line'],'iap':iap['A_INT_id'],'iap_line':iap['_line'],'template':t['A_INT_id'],'template_line':t['_line'],'tab':tab['val'],'label':t['N_STR_temp_desc'].split('-')[-1],'price':t['A_FLT_price'],'limit':json.loads(t['A_MAP_limit']),'drop':drop['A_INT_id'],'drop_line':drop['_line'],'item':args[0]['id'],'fixed':fixed,'random_values':[a['num'] for a in args],'probabilities':[a['wgt']/sw for a in args],'random_ev':sum(a['num']*a['wgt']/sw for a in args),'weights':[a['wgt'] for a in args]})
small.sort(key=lambda r:int(r['template']))
randomdice=[]
for did,tid in [('21242187','2013510339'),('21242188','2013510340'),('21242189','2013510341')]:
    dr=bydrop[did];ar=json.loads(dr['A_MAP_drop'])['args'];sw=sum(a['wgt'] for a in ar);t=next(t for t in d['iap_template'] if t['A_INT_id']==tid)
    randomdice.append({'drop':did,'drop_line':dr['_line'],'template':tid,'template_line':t['_line'],'price':t['A_FLT_price'],'amounts':[a['num'] for a in ar],'weights':[a['wgt'] for a in ar],'weight_sum':sw,'ev':sum(a['num']*a['wgt']/sw for a in ar)})
vals={
    'small':small,
    'small_total_price':str(sum(Decimal(r['price']) for r in small)),
    'small_each_tab_price':str(sum(Decimal(r['price']) for r in small if r['tab']==0)),
    'small_probability_patterns':list({tuple(r['weights']) for r in small}),
    'dice':randomdice,
    'legacy_square_types':dict(collections.Counter(r['A_STR_type'] for r in old['activity_monopoly_gacha_reward'])),
    'latest_square_types':dict(collections.Counter(r['A_STR_type'] for r in d['activity_monopoly_gacha_reward'])),
}
(EV/'computed_values.json').write_text(json.dumps(vals,ensure_ascii=False,indent=2),encoding='utf-8')
print('small groups',[(tab,rows[0]['label'],len(rows)) for tab,rows in __import__('itertools').groupby(small,key=lambda r:r['tab']) for rows in [list(rows)]])
print('small totals',vals['small_each_tab_price'],vals['small_total_price'],'weight patterns',vals['small_probability_patterns'])
print('dice',randomdice)
print('squares',vals['legacy_square_types'],vals['latest_square_types'])
