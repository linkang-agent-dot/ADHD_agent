"""Fresh two-layer audit; distinguishes completed isolation from missing consumer/recycle."""
from pathlib import Path
import csv,io,json,re,subprocess,hashlib
P=Path(__file__).resolve().parent.parent;OUT=P/'currency_1458'
WT=Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
PLAN=json.loads((OUT/'patch_plan.json').read_text(encoding='utf-8'));BASE=PLAN['before'];COIN=PLAN['coin_id']
M=json.loads((P/'clone_manifest.json').read_text(encoding='utf-8'))
FILES={f.stem.split('__')[-1]:f for f in (WT/'gdconfig/tsv').glob('*.tsv')};cache={}
def git(*a):return subprocess.check_output(['git','-C',str(WT),*a])
def table(name,ref=None):
    key=name,ref
    if key not in cache:
        file=FILES[name];raw=git('show',ref+':'+file.relative_to(WT).as_posix())if ref else file.read_bytes()
        it=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t');heads=[next(it)for _ in range(6)];h=heads[5];rows={r[0]:r for r in it if r and r[0].isdigit()};cache[key]=(raw,h,rows)
    return cache[key]
def row(name,rid,ref=None):
    raw,h,rows=table(name,ref);return {k:v for k,v in zip(h,rows[str(rid)])if v and not k.startswith('列')}
expected={(x['table'],x['id'],x['field']):(x['old'],x['new'])for x in PLAN['changes']}
actual={}
for name in ['Item','ItemObtain','ActvOnline','Reward']:
    old,h,oldrows=table(name,BASE);cur,nh,newrows=table(name);assert h==nh
    if name in ['Item','ItemObtain']:assert cur.startswith(old),name
    for rid,a in oldrows.items():
        b=newrows[rid]
        for j,(av,bv)in enumerate(zip(a,b)):
            if av!=bv:actual[name,rid,h[j]]=(av,bv)
assert actual==expected,(actual,expected)
assert set(table('Item')[2])-set(table('Item',BASE)[2])=={COIN}
assert set(table('ItemObtain')[2])-set(table('ItemObtain',BASE)[2])==set(PLAN['obtain_ids'])
ao=row('ActvOnline','10072148');assert ao['ExpiredItemReplace']=='9820047,4,15921908'
assert 'ItemRecycle'not in ao and 'ItemRecycle'not in row('ActvOnline','10072151')
assert row('ActvOnline','10072151')['TopResource']==COIN
raw,h,rr=table('Reward')
coin_rewards=[row('Reward',r)for r in ['98600493','98600529','98600530']]
assert [r['MinNum']for r in coin_rewards]==['150','2','10'] and all(r['ItemID']==COIN for r in coin_rewards)
for rid in ['98600493','98600529','98600530']:
    a=row('Reward',rid,BASE);b=row('Reward',rid);assert {k:v for k,v in a.items()if k!='ItemID'}=={k:v for k,v in b.items()if k!='ItemID'}
login=[row('ActvLogin',str(n))for n in range(543,561)]
assert all(r['Reward']=='98222313'for r in login[:17]) and login[-1]['Reward']=='98222314'
assert 17*2+10==44
item=row('Item',COIN);assert item['ObtainID']=='|'.join(PLAN['obtain_ids'])
routes=[row('ItemObtain',x)for x in PLAN['obtain_ids']]
assert [r['Value']for r in routes]==['10072148','10072151'] and all(r['ObtainType']=='5'for r in routes)
legacy_hits=[];new_uses=[];consumers=[]
cost_fields={'CostItem','CostItems','ConsumeItem','ConsumeItems','Consume','NeedItem','NeedItems'}
for name in M['tables']:
    raw,h,rs=table(name);mother=table(name,M['base'])[2];owned=set(rs)-set(mother)
    for rid in owned:
        for field,value in zip(h,rs[rid]):
            if re.search(r'(?<!\d)(3791001|230015)(?!\d)',value):legacy_hits.append({'table':name,'id':rid,'field':field,'value':value})
            if re.search(r'(?<!\d)'+COIN+r'(?!\d)',value):
                x={'table':name,'id':rid,'field':field,'value':value};new_uses.append(x)
                if field in cost_fields:consumers.append(x)
assert not legacy_hits,legacy_hits
assert not consumers,'Consumer scope changed; explicitly audit its end time/recycle before proceeding'
# All non-owned historical rows are exact; no shared legacy book/shop/coin/recycle modification.
for name in ['Item','ActvOnline','Reward','ItemObtain']:
    h,rs=table(name)[1:];prior=table(name,BASE)[2]
    for rid,r in prior.items():
        if not any(n==name and i==rid for n,i,f in expected):assert r==rs[rid],(name,rid)
for name in ['ShopItemCfg','ShopGroupCfg','CardGallaryBook','ActvSlotMachine','ActvExchange','TimeCycle','ActvGroupSchedule']:
    assert table(name)[0]==table(name,BASE)[0],name
r2100=[row('Reward',r[0])for r in rr.values()if r[h.index('RewardID')]=='2100'] if False else [row('Reward',rid)for rid,r in rr.items()if r[table('Reward')[1].index('RewardID')]=='2100']
assert len(r2100)==1 and r2100[0]['ItemID']=='1002' and r2100[0]['MinNum']=='1'
text=WT/'gdconfig/tsv/i18n/Text__Text.tsv';old=git('show',BASE+':'+text.relative_to(WT).as_posix());cur=text.read_bytes();assert cur.startswith(old)
textrows=list(csv.reader(io.StringIO(cur.decode('utf-8-sig'),newline=''),delimiter='\t'));textmap={k:r for r in textrows[3:]if r and r[0]for k in r[0].split('|')}
for k in PLAN['new_i18n_keys']:assert len(textmap[k])>=19 and all(textmap[k][3:19])
new_recycle=[row('ActvOnline',rid)for rid,r in table('ActvOnline')[2].items()if re.search(r'(?<!\d)'+COIN+r'(?!\d)',r[table('ActvOnline')[1].index('ItemRecycle')])]
assert not new_recycle
result={'before':BASE,'static_isolation_passed':True,'new_coin':item,'new_routes':routes,'grant_chain':['AO10072148 -> Chain5090 -> Pack5826540 -> Reward98222297/row98600493 -> '+COIN+' x150','AO10072151 -> Login9242/543..559 -> Reward98222313/row98600529 -> '+COIN+' x2 (17 cells)','AO10072151 -> Login9242/560 -> Reward98222314/row98600530 -> '+COIN+' x10'],
 'only_two_grant_sources_total_per_player':194,'all_old_owned_coin_references':legacy_hits,'new_coin_references':new_uses,'owned_consumers':consumers,'all_black_festival_and_shared_rows_preserved':True,'key_sku_and_all_exchange_bytes_unchanged':True,'R2100_actual':r2100,'final_recycle_ao':None,'business_blockers':['No final Christmas consumer AO or activity window has been identified; end recycle not configured.','Late pre-order replacement for new coin must be added only with a real consumer/recycle instance so it is not prematurely converted.','230015 legacy collection book/shop/boxes remain as return assets; independent Christmas book/star scope pending.'],
 'text_new_keys':PLAN['new_i18n_keys'],'all_new_texts_16_languages':True,'text_sha256':hashlib.sha256(cur).hexdigest()}
(OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps({k:v for k,v in result.items()if k not in ['new_coin_references','new_coin','new_routes','R2100_actual']},ensure_ascii=False,indent=2))
