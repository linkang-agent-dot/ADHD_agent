"""Audit assigned original legacy Animation components under an exact world root."""
import argparse,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);args=ap.parse_args();ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
audit=json.loads((ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'/(args.id+'.json')).read_text(encoding='utf-8-sig'));env=UnityPy.load(Path(audit['source']['path']).read_bytes());root=next(o for o in env.objects if str(o.path_id)==audit['root_path_id']);objects=root.assets_file.objects
trs={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};todo=[next(pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==root.path_id)];gos=set()
while todo:
    t=trs[todo.pop()];gos.add(t['m_GameObject']['m_PathID']);todo.extend(c['m_PathID'] for c in t['m_Children'])
rows=[]
for o in objects.values():
    if o.type.name!='Animation':continue
    t=o.read_typetree()
    if t['m_GameObject']['m_PathID'] in gos:rows.append({'path_id':str(o.path_id),'gameobject':objects[t['m_GameObject']['m_PathID']].read_typetree()['m_Name'],'fields':t})
result={'id':args.id,'source':audit['source'],'legacy_animations':rows};out=BASE/(args.id+'_original_legacy_animation.json');out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proof':str(out),**result},ensure_ascii=False))
