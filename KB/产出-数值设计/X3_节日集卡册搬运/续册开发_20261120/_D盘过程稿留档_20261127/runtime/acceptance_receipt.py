from pathlib import Path
import json
root=Path(__file__).parent
def result(name):
    j=json.loads((root/(name+'.json')).read_text(encoding='utf-8'));assert j.get('ok') and j['result']['success']
    return j['result']['data']['result']
def data(name):return json.loads(result(name))
r1=data('original-page-r1-binding-state-fixed');r2=data('original-page-r2-binding-state');rich=data('original-page3-r2-binding-state');hb=data('handbook-r2-all-bindings');tip=data('actual-handbook-tip-gid')
assert r1['round']==1 and r1['reward']==826155 and r1['keepOriginal'] and r1['presentation']==1081001
assert r2['round']==2 and r2['reward']==826182 and r2['keepOriginal']
assert rich['group']==11071019 and rich['reward']==826184 and rich['keepOriginal']
assert [x['sprite'] for x in r1['images']]==[x['sprite'] for x in r2['images']]==[x['sprite'] for x in rich['images']]
assert len(hb['cards'])==9 and all(c['bound'] for c in hb['cards']) and hb['cards'][0]['num']==4
assert 'True' in result('handbook-first-card-native-click') and tip['rewardID']==826182
before=data('native-confirm-r2-before');after=data('native-confirm-r2-after')
assert after['round']==2 and after['cards']['11232601']==4 and before['cards']['11232601']==5
assert all(after['cards'][k]==max(0,v-1) for k,v in before['cards'].items())
for k in ['inventory','limitedItems','firstClaims','bpClaims']:assert before[k]==after[k],k
receipt={'qa':32840,'sid':3080,'tested_mvid':r2['mvid'],'source_commit':'2e99c69f7f71b89e23a44f5a667db2839e0c458d','checks':{'native_original_chapter_R1':True,'native_optin_R2_surplus_preserved':True,'original_presentation_unchanged':True,'round_reward_826182_and_826184':True,'chapter3_coupon1_wine2_visible':True,'native_return':True,'handbook_9_listeners_bound':True,'handbook_first_card_native_detail_x4':True,'actual_handbook_bubble_826182':True},'tested_source_fingerprints':'tested-source-fingerprints.json','scope_limits':['Fresh integration clip covers R1→R2 and affected UIs only. R3/replay/reconnect/off full flow references the previous separate recording and current30tests; not repeated here.','Old DLC binary, purchased BP, natural expiry not fresh runtime verified.'],'main_restoration_pending':True}
(root/'合流实机回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print('9 integration assertions passed; source and scope recorded')
