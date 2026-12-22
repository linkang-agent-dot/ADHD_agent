"""Read retained original root SimpleAnimation flags; do not infer missing playback calls."""
import argparse,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--types',nargs='+',default=['SimpleAnimation']);ap.add_argument('--summary-only',action='store_true');args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night');result=[]
for sid in args.ids:
    audit=json.loads((ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'/(sid+'.json')).read_text(encoding='utf-8-sig'));env=UnityPy.load(Path(audit['source']['path']).read_bytes());root=next(o for o in env.objects if str(o.path_id)==audit['root_path_id']);objects=root.assets_file.objects
    trs={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'};first=next(pid for pid,t in trs.items() if t['m_GameObject']['m_PathID']==root.path_id);todo=[first];gos=set()
    while todo:
        t=trs[todo.pop()];gos.add(t['m_GameObject']['m_PathID']);todo.extend(c['m_PathID'] for c in t['m_Children'])
    rows=[]
    for o in objects.values():
        if o.type.name!='MonoBehaviour':continue
        t=o.read_typetree()
        if t['m_GameObject']['m_PathID'] not in gos:continue
        sp=t['m_Script'];assert sp['m_FileID']==0;name=objects[sp['m_PathID']].read_typetree()['m_ClassName']
        if name not in args.types:continue
        rows.append({'class':name,'path_id':str(o.path_id),'gameobject':objects[t['m_GameObject']['m_PathID']].read_typetree()['m_Name'],'fields':t})
    value={'id':sid,'source':audit['source'],'scripts':rows,'scope':'Exact serialized flags only; no source semantic edits or assumed external initialization.'};p=BASE/(sid+('_original_simple_fields.json' if args.types==['SimpleAnimation'] else '_original_script_fields.json'));p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    display=rows if not args.summary_only else [{**r,'fields':{k:len(v) if isinstance(v,list) else v for k,v in r['fields'].items()}} for r in rows]
    result.append({'id':sid,'proof':str(p),'scripts':display})
print(json.dumps(result,ensure_ascii=False))
