import json,collections
from probe_sources import ROOT
d=json.loads((ROOT/'evidence/p2_rows.json').read_text(encoding='utf-8'))
q=json.loads((ROOT/'evidence/p2_deep_rows.json').read_text(encoding='utf-8'))
for r in q['activity_drop']:
    if r['A_INT_id'] in [str(i) for i in range(21241893,21241899)] or '骰子随机' in r['N_STR_comment']:
        print('DROP',r['_line'],r['A_INT_id'],r['N_STR_comment'],r['A_STR_action'],r['A_ARR_action_time'],r['S_MAP_counter_ids'],r['A_MAP_drop'])
for t in q['iap_template']:
    if 2013510338<=int(t['A_INT_id'])<=2013510346:
        print('MONSTER PACK',t['_line'],t['A_INT_id'],t['A_INT_config_id'],t['A_FLT_price'],t['N_STR_temp_desc'],t['A_MAP_limit'],t['A_ARR_other_items'])
for i in q['iap_config']:
    if i['A_INT_id'] in [str(n) for n in range(2011500308,2011500317)]:
        print('MONSTER IAP',i['_line'],i['A_INT_id'],i['A_ARR_iap_status'],i['S_MAP_filters'],i['A_MAP_triggers'])
print('SQUARES',[(r['_line'],r['A_INT_id'],{k:v for k,v in r.items() if k not in ['_line','A_INT_id']}) for r in d['activity_monopoly_gacha_reward'][:1]] if 'activity_monopoly_gacha_reward' in d else q.get('activity_monopoly_gacha_reward',[])[:1])
print('BOSS POSITIVE',collections.Counter((r['A_INT_monster_level'],r['A_INT_health']) for r in d['activity_monopoly_monster'] if int(r['A_INT_weight'])>0))
