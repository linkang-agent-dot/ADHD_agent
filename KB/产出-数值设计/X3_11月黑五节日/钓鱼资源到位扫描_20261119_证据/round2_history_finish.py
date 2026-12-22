import json,sys,re,subprocess
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df';r2=root/'第二轮_20261119';a=__import__('audit_resources').Audit('df');info=json.loads((r2/'packaging_and_literals.json').read_text(encoding='utf-8'));out={}
for p in info['df']['uncovered']:
 out[p]={'all_registered_dks':[k for k,vs in a.paths.items() if any(v['path']==p for v in vs)]}
print('registered candidates',out);(r2/'uncovered_dk_registry.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');a.s.close()
rows=[]
for g,sha,p in [('985358949ca17e3419f7af9bebbd7bd5','b5e5deec26d89ca43c55327b3fa22270f2fca7cd','client/Assets/Res/UI/ActvAC/Prefab/Fx_ui_item_flare.prefab'),('7291f8f9485e9a845ae3c1c46a963e65','32e7104760e505d3a7a5cc7cbd67130fb4f45cf6','client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_Bone035.prefab'),('4dd239c67e4ea904cb55d583983d5576','32e7104760e505d3a7a5cc7cbd67130fb4f45cf6','client/Assets/Res/Effect/JuneSkin2025/Common/Material/Vein_8824_rjn_1b.mat')]:
 proc=subprocess.run(['git','-C',r'C:\x3-project','show',sha+':'+p],capture_output=True);t=proc.stdout.decode('utf-8','replace');rows.append({'guid':g,'commit':sha,'path':p,'exists':proc.returncode==0,'already_present':g in t,'line':t.count('\n',0,t.find(g))+1 if g in t else None});dest=r2/'history_source'/sha[:12]/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(proc.stdout)
print('initial commits',rows);(r2/'initial_guid_imports.json').write_text(json.dumps({'shallow':subprocess.check_output(['git','-C',r'C:\x3-project','rev-parse','--is-shallow-repository']).decode().strip(),'entries':rows},ensure_ascii=False,indent=2),encoding='utf-8')
