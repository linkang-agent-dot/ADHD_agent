"""Resume live reconciliation after already-written approved30; do not rewrite approved media or receipts."""
import hashlib,json,copy
from pathlib import Path
P=Path(__file__).with_name('ss_final0921_apply_01a1f316_20261120.py');s=P.read_text(encoding='utf-8-sig')
prefix=s.split("statefile=R/'美术资产")[0]
old="previous=read(aggregate/'manifest.json');previous_sha=sha(aggregate/'manifest.json');assert previous['leader_accepted_count']==20"
new="previous=read(aggregate/'历史_20款_0901/manifest.json');previous_sha=sha(aggregate/'历史_20款_0901/manifest.json');assert previous['leader_accepted_count']==20"
assert prefix.count(old)==1;prefix=prefix.replace(old,new)
env={'__file__':str(P),'__name__':'__main__'};exec(compile(prefix,str(P),'exec'),env)
R,A,aggregate=env['R'],env['A'],env['aggregate'];read,sha=env['read'],env['sha'];D=A/'leader已批_主城0912_最终0921';formal=read(D/'manifest.json');allm=read(aggregate/'manifest.json');assert formal['ids']==env['ids'] and formal['ready_for_gallery'] and allm['leader_accepted_count']==30 and len(allm['records'])==30
formalhash=sha(D/'manifest.json');aggregatehash=sha(aggregate/'manifest.json');statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile)
env.update(D=D,allrecords=allm['records'],at=formal['at'],records=formal['records'],history=aggregate/'历史_20款_0901',statefile=statefile,state=state,events=copy.deepcopy(state['qualified_events']))
suffix=s[s.index('combo=lambda r:'):];exec(compile(suffix,str(P),'exec'),env)
assert sha(D/'manifest.json')==formalhash and sha(aggregate/'manifest.json')==aggregatehash
print(json.dumps({'existing_approved30_and_formal10_unchanged':True,'source_report_unchanged':sha(env['S'])==env['sourcehash']},ensure_ascii=False))
