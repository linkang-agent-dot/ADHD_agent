import sys,re,subprocess,json
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df';r2=root/'第二轮_20261119';s=Snapshot('df');paths=['client/Assets/Res/UI/ActvAC/Prefab/Fx_ui_item_flare.prefab','client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_Bone035.prefab'];gs=set();out={'prefabs':{},'script_sources':[],'dynamic_hits':[]}
for p in paths:
 t=s.text(p);guids=sorted(set(re.findall(r'm_Script: \{fileID: \d+, guid: (\w+)',t)));gs.update(guids);out['prefabs'][p]={'scripts':guids,'renderers':[]}
 for m in re.finditer(r'--- !u!199 &[^\n]+\n(.*?)(?=\n--- !u!|\Z)',t,re.S):
  b=m.group(1)
  if any(g in b for g in ['985358949ca17e3419f7af9bebbd7bd5','7291f8f9485e9a845ae3c1c46a963e65']):out['prefabs'][p]['renderers'].append({'line':t.count('\n',0,m.start())+1,'enabled':re.findall(r'm_Enabled: (\d+)',b),'renderMode':re.findall(r'm_RenderMode: (\d+)',b),'mesh':re.findall(r'm_Mesh: ([^\n]+)',b)})
pat=r2/'particle_script_guids.txt';pat.write_text('\n'.join(gs),encoding='ascii');proc=subprocess.run(['git','-C',r'C:\x3-project','grep','-l','-F','-f',str(pat),s.sha,'--',':(glob)client/**/*.cs.meta'],capture_output=True)
for l in proc.stdout.decode().splitlines():
 p=l.split(':',1)[1][:-5];t=subprocess.check_output(['git','-C',r'C:\x3-project','show',s.sha+':'+p]).decode();dst=r2/'source'/'df'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(t,encoding='utf-8');out['script_sources'].append(p)
 for i,line in enumerate(t.splitlines(),1):
  if re.search(r'\.renderMode\s*=|SetMeshes|BakeMesh|SetTexture|\.shader\s*=',line):out['dynamic_hits'].append({'path':p,'line':i,'text':line.strip()})
print('scripts',out['script_sources'],'renderers',out['prefabs'],'hits',out['dynamic_hits'][:8]);(r2/'particle_runtime_followup.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');s.close()
