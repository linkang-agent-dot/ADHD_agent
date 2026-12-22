"""Use one nonempty native group, then bind original sorter fields before submission."""
import json,hashlib
from pathlib import Path
DATA=Path('D:/CompetitorRender/SSCity_01a1f316_20261120')
(DATA/'原生输入').mkdir(parents=True,exist_ok=True)
p=Path(__file__).with_name('ss_visibility_stage_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig')
old='s=s.replace(placeholder,"[("+repr(groups[0])+",ids[:5]),("+repr(groups[1])+",ids[5:])]")';assert s.count(old)==1;s=s.replace(old,'s=s.replace(placeholder,"[("+repr(groups[0])+",ids)]")')
anchor="exec(compile(s,str(p),'exec'),env)";assert s.count(anchor)==1
patches={"write(B/'原AnimationEvents审计.json'":"write(Path('D:/CompetitorRender/SSCity_01a1f316_20261120/来源证据/M417')/'原AnimationEvents审计.json'","f=E/'宿主源码/v23_冻结宿主.json'":"f=Path('D:/CompetitorRender/SSCity_01a1f316_20261120')/'宿主源码/v23_冻结宿主.json'","out=E/'原生输入'/":"out=Path('D:/CompetitorRender/SSCity_01a1f316_20261120')/'原生输入'/","os.link(p,out/":"shutil.copyfile(p,out/"}
injection='\n'.join('assert s.count('+repr(old)+')==1;s=s.replace('+repr(old)+','+repr(new)+')' for old,new in patches.items())+'\n'+anchor
s=s.replace(anchor,injection)
ns={'__file__':str(p),'__name__':'__main__'};exec(compile(s,str(p),'exec'),ns)
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');audit=E/'批量303'/('前段Visibility_'+ns['a'].revision)/'原排序逐组件字段绑定.json';bindings=json.loads(audit.read_text(encoding='utf-8-sig'));assert len(bindings['records'])==1 and bindings['records'][0]['id']=='29200417';expected=bindings['records'][0]['original_sorters']
outputs=ns['env']['outputs'];assert len(outputs)==1 and outputs[0]['ids']==['29200417'];D=DATA/'原生输入'/outputs[0]['input']
for phase in ['diagnostic','cycle']:
 f=D/'requests'/('29200417-'+phase+'.json');cfg=json.loads(f.read_text(encoding='utf-8-sig'));assert cfg['expectedOriginalSorters']==len(expected);cfg.update(originalSorters=expected,originalSortingLayer=None);f.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
(D/'source_sorter_binding_audit.json').write_bytes(audit.read_bytes());f=D/'input.json';identity=json.loads(f.read_text(encoding='utf-8-sig'));identity.update(original_sorter_binding_audit=str(audit),original_sorter_binding_audit_sha256=hashlib.sha256(audit.read_bytes()).hexdigest(),original_sorter_fields_checked_per_component=True);f.write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'input':str(D),'per_component_sorters':len(expected),'source_layers_preserved':True},ensure_ascii=False))
