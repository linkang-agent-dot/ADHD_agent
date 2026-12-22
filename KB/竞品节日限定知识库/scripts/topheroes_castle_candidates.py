"""Find exact reward-slot membership and exchange links for Christmas castle goods."""
import csv
import json
from pathlib import Path

BASE=Path('D:/gamelab_cache/TopHeroes/probe_20261116')
def rows(name):
    with (BASE/'tables'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
rewards=rows('reward');exchanges=rows('exchange');matches=[]
slots=[k for k in rewards[0] if k.startswith('reward_')]
for r in rewards:
    for slot in slots:
        values=json.loads(r[slot]) if r[slot] else []
        if not isinstance(values,list):continue
        for target in [20201,20202]:
            if target not in values:continue
            idx=values.index(target);suffix=slot.split('_',1)[1]
            matches.append({'candidate_numeric_id':target,'reward_namespace_type':r['type_'+suffix],
                'direct_goods_type2':r['type_'+suffix]=='2','goods':target,'reward':r,'slot':slot,'index':idx,
                'exchange':[e for e in exchanges if e['reward']==r['id']]})
out=BASE/'christmas_castle_candidates.json'
out.write_text(json.dumps(matches,ensure_ascii=False,indent=2),encoding='utf-8')
proof={'scope':'numeric candidates only; type8 slots cannot be treated as type2 goods',
    'matching_slots':len(matches),'type2_slots':sum(r['direct_goods_type2'] for r in matches),
    'type8_slots':sum(r['reward_namespace_type']=='8' for r in matches),
    'linked_exchanges':sum(len(r['exchange']) for r in matches),
    'raw_candidates':str(out),
    'limitations':['type2 matches are both generic row562, not a proven activity reward',
        'root ScriptProj enum metadata is unbound to APK/table revision; no type8 business name asserted',
        'castle acquisition channel remains unresolved']}
(Path(__file__).resolve().parent.parent/'TopHeroes/castle_followup_evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'matching_reward_slots':len(matches),'linked_exchanges':sum(len(r['exchange']) for r in matches),
    'samples':[{'goods':r['goods'],'reward':r['reward']['id'],'slot':r['slot'],
        'exchanges':[{k:e[k] for k in ['id','dollar','condition','time_para1','time_para2'] if k in e} for e in r['exchange'][:2]]}
        for r in matches[:8]],'output':str(out)},ensure_ascii=False))
