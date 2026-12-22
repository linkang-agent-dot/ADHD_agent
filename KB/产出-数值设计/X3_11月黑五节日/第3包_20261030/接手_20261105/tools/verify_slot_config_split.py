"""Read back every changed owned cell, target preservation, shop depth and EV."""
import csv,io,subprocess,json,hashlib
from collections import Counter
from pathlib import Path
W=Path('D:/X3Worktrees/bf-slot-config-df-20261106')
E=Path(__file__).resolve().parents[1]/'数值配置_v1_1502/配置MR拆分'
plan=json.loads((E/'replay_plan.json').read_text(encoding='utf-8'))
P='gdconfig/tsv/'
def raw(ref,p):return subprocess.check_output(['git','-C',str(W),'show',ref+':'+p])
def tab(b):
    a=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
    return {r[0]:dict(zip(a[5],r)) for r in a[6:] if r and r[0]}
def physical(name):return tab((W/(P+name+'.tsv')).read_bytes())
checks=[];target_checks=0
for entry in plan['audit']:
    p=entry['path']
    if 'i18n/' in p:continue
    current=tab((W/p).read_bytes());src=tab(raw(plan['source'],p))
    b=subprocess.run(['git','-C',str(W),'show',plan['base']+':'+p],capture_output=True)
    base=tab(b.stdout) if b.returncode==0 else {}
    t=subprocess.run(['git','-C',str(W),'show',plan['target']+':'+p],capture_output=True)
    target=tab(t.stdout) if t.returncode==0 else {}
    for k,sr in src.items():
        br=base.get(k)
        if br==sr:continue
        for field,value in sr.items():
            if br is not None and br.get(field)==value:continue
            expect={'103791':'507','103792':'508'}.get(k,value) if p.endswith('ActvOnline__ActvOnline.tsv') and field=='ActvType' else value
            for override in plan.get('cell_overrides',[]):
                if (p,k,field)==(override['path'],override['id'],override['field']):expect=override['after']
            assert current[k].get(field)==expect,(p,k,field,expect,current[k].get(field))
            checks.append((p,k,field))
    for k,tr in target.items():
        for field,value in tr.items():
            if base.get(k,{}).get(field)!=src.get(k,{}).get(field):continue
            assert current[k].get(field)==value,('lost target cell',p,k,field)
            target_checks+=1
shop=physical('ActvExchange__ActvExchange');mine=[x for x in shop.values() if x['ContentID']=='103791'];assert len(mine)==21
finite=sum(int(x['NeedItemNum'])*int(x['Limit']) for x in mine if int(x['Limit'])>0);assert finite==152498
reward=physical('Reward__Reward');groups={}
for r in reward.values():groups.setdefault(r['RewardID'],[]).append(r)
outcomes=[x for x in physical('ActvSlotMachineReward__ActvSlotMachineReward').values() if x['Group']=='103791']
assert len(outcomes)==216
assert sum(int(x['Weight']) for x in outcomes)==1000000
ev=Counter()
for x in outcomes:
    for y in groups[x['RewardID']]:ev[y['ItemID']]+=int(x['Weight'])/1e6*int(y['MinNum'])
box=groups['379701'];boxev=sum(int(x['MinNum'])*int(x['DropPara'])/10000 for x in box);assert abs(boxev-7)<1e-12
total=ev['3791002']+ev['3791003']*boxev;assert abs(total-5.478445)<1e-10
for p,expected in plan['outputs'].items():assert hashlib.sha256((W/p).read_bytes()).hexdigest()==expected,p
receipt={'owned_source_cells_equal_except_explicit_overrides':True,'accepted_cell_overrides':plan.get('cell_overrides',[]),'cell_checks':len(checks),'target_unchanged_cells_preserved':target_checks,'shop_rows':21,'base_rows':16,'returning_card_rows':5,'finite_depth':finite,'unlimited_rows':[x['ID'] for x in mine if x['Limit']=='0'],'joint_outcomes':216,'box_coin_ev':boxev,'per_entry_ev':dict(ev),'coin_ev_including_boxes':total,'source':plan['source'],'target':plan['target'],'input_files':plan['outputs']}
(E/'配置拆分数值同一性.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in receipt.items() if k!='input_files'},ensure_ascii=False))
