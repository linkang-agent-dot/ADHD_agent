"""Round 2 pinned read-only intake: build rules, relevant YAML blocks, and exact GUID history."""
import sys,re,json,subprocess,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).parent;sys.path.insert(0,str(ROOT));from snapshot import Snapshot,PINS,REPO
R2=ROOT/'第二轮_20261119';R2.mkdir(exist_ok=True)
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df'
GUIDS={'985358949ca17e3419f7af9bebbd7bd5':'client/Assets/Res/UI/ActvAC/Prefab/Fx_ui_item_flare.prefab','7291f8f9485e9a845ae3c1c46a963e65':'client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_Bone035.prefab','4dd239c67e4ea904cb55d583983d5576':'client/Assets/Res/Effect/JuneSkin2025/Common/Material/Vein_8824_rjn_1b.mat'}
allout={}
for b in ['df','audit']:
 s=Snapshot(b);out={'sha':s.sha,'candidate_files':[],'guid_blocks':{}}
 for p in s.tree:
  if not p.endswith('.meta') and (any(x in p.rsplit('/',1)[-1] for x in ['BundleMarkConfig','BuildConfigValidator','PathLoadedAsset','AssetBundleConfig']) or p.startswith('client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/') and p.endswith('.cs')):
   out['candidate_files'].append(p);t=s.get(p);dest=R2/'source'/b/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(t)
 for g,p in GUIDS.items():
  t=s.text(p);dest=R2/'source'/b/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(t,encoding='utf-8');i=t.index(g);start=t.rfind('--- !u!',0,i);end=t.find('\n--- !u!',i);block=t[start:end if end>=0 else len(t)];out['guid_blocks'][g]={'path':p,'line':t.count('\n',0,i)+1,'block':block}
 out['meta_tree_paths']=[p for p in s.tree if any(x.lower() in p.lower() for x in ['buildconfigvalidator','bundlemark','pathloaded'])];allout[b]=out;print(b,'candidates',out['candidate_files'],flush=True);s.close()
(R2/'intake.json').write_text(json.dumps(allout,ensure_ascii=False,indent=2),encoding='utf-8')
def history(g):
 p=GUIDS[g];base=['git','-C',str(REPO),'log','--all','--format=%H %ad %s','--date=iso-strict','-S',g]
 a=subprocess.run(base+['--',p],capture_output=True);b=subprocess.run(base+['--',':(glob)client/**/*.meta'],capture_output=True)
 out={'guid':g,'reference_path':p,'reference_history':a.stdout.decode('utf-8','replace'),'meta_history':b.stdout.decode('utf-8','replace'),'returncodes':[a.returncode,b.returncode]};(R2/('history_'+g+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('HISTORY',g,'reference',out['reference_history'][:800],'meta',out['meta_history'][:1000],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(history,GUIDS))
