"""Read-only source audit for slot BP/recharge; resolve real row keys and prices."""
import subprocess,csv,io,re,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];OUT=R/'外部供币_BP与累充_2039';OUT.mkdir(exist_ok=True)
REPO='C:/x3-project';REF='origin/dev_festival';cache={};hashes={}
def git(*a):return subprocess.check_output(['git','-C',REPO,*a])
def table(name,ref=REF):
    key=(ref,name)
    if key not in cache:
        raw=git('show',ref+':gdconfig/tsv/'+name+'.tsv');a=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));h=a[5]
        use=[i for i,k in enumerate(h) if k and not re.fullmatch('列[0-9]+',k)]
        cache[key]={r[0]:{'_key':r[0],**{h[i]:r[i] if i<len(r) else '' for i in use}} for r in a[6:] if r and r[0]}
        hashes[ref+':'+name]=hashlib.sha256(raw).hexdigest()
    return cache[key]
def reward(group,ref=REF):
    return [{k:r.get(k) for k in ['ID','RewardID','ItemID','MinNum','MaxNum','DropType','DropPara','DisplayOrder']} for r in table('Reward__Reward',ref).values() if r.get('RewardID')==str(group)]
def fixed_sum(groups):
    sums={}
    for g in groups:
        for r in reward(g):
            assert r['DropType']=='1' and r['DropPara']=='10000',r
            sums[r['ItemID']]=sums.get(r['ItemID'],0)+int(r['MinNum'])
    return sums
def price(pack):
    p=table('Pack__Pack')[str(pack)];v=table('Pack__PackPrice')[p['Price']]
    return {'id':str(pack),'name':p['Name'],'price_row':p['Price'],'cents':int(v['Dollar']),'points':int(v['Points']),'type':p['PackType'],'content':p.get('Content'),'raw':p}
def audit():
    ao=table('ActvOnline__ActvOnline');bps=[];charges=[]
    for aid in ['102267','102278','102268','102259','102261']:
        a=ao[aid];b=table('ActvBattlePassScore__BattlePassScore')[a['ContentID']];levels=sorted([r for r in table('ActvBattlePassScore__BattlePassScoreReward').values() if r['Group']==b['RewardGroup']],key=lambda r:int(r['Level']))
        totals={track:fixed_sum([r[col] for r in levels if r.get(col)]) for track,col in [('free','FreeReward'),('advance','AdvanceReward'),('super','SuperReward')]}
        bps.append({'ao':a,'bp':b,'levels':levels,'nominal_sum_count':sum(int(r['Count']) for r in levels),'actual_last_unlock_if_accumulate':sum(int(r['Count']) for r in levels[:-1]),'packs':[price(x) for x in b['Pack'].split('|')],'tracks_nominal':totals,'tasks':[table('ActvScore__ActvScoreTask')[x] for x in b['TaskID'].split('|')],'free_double_super':True})
    for aid in ['101048','101040','100650','100614','100646','100652']:
        if aid not in ao:continue
        a=ao[aid];tasks=sorted([r for r in table('ActvTask__ActvTask').values() if r['ContentID']==a['ContentID']],key=lambda r:int(r['Count']));tiers=[]
        for r in tasks:tiers.append({'task':r,'rewards':reward(r['Reward']),'totals_at_this_tier':fixed_sum([r['Reward']])})
        charges.append({'ao':a,'tiers':tiers,'whitelist':[price(x) for x in a.get('RechargePointPackWhitelist','').split('|') if x in table('Pack__Pack')]})
    ids=set()
    for x in bps:
        for d in x['tracks_nominal'].values():ids.update(d)
    for x in charges:
        for r in x['tiers']:ids.update(r['totals_at_this_tier'])
    names={k:table('Item__Item').get(k,{}).get('Name','未查到') for k in sorted(ids)}
    data={'ref':git('rev-parse',REF).decode().strip(),'branches':{b:git('rev-parse','origin/'+b).decode().strip() for b in ['dev','master','dev_festival']},'bps':bps,'charges':charges,'item_names':names,'source_sha256':hashes}
    (OUT/'往期BP与累充_原始证据.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    for b in bps:print('BP',b['ao']['ID'],'levels',len(b['levels']),'tracks',b['tracks_nominal'],'paid',[(p['id'],p['cents'],p['points']) for p in b['packs']])
    for x in charges:
        print('CHARGE',x['ao']['ID'],'content',x['ao']['ContentID'],'points',[r['task']['Count'] for r in x['tiers']],'tier rewards',[r['totals_at_this_tier'] for r in x['tiers']])
if __name__=='__main__':audit()
