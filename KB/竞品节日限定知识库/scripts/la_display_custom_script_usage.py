"""Identify which full selected roots actually reference custom runtime scripts."""
import json,sys
from pathlib import Path
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
OUT=Path(r'D:\gamelab_cache\la_display_chain_20261117')
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
def main():
    report=json.loads((OUT/'platform_probe_raw.json').read_text(encoding='utf-8'));scripts={(r['cab'],str(r['pathId'])):r['data'] for r in report['scripts']};man=json.loads((SRC/'restore_pack/manifest.json').read_text(encoding='utf-8'));h=json.loads((OUT/'selected_prefab_hierarchies.json').read_text(encoding='utf-8'));selected={str(n['go_id']):(s['assetPath'],v['context'],n['path']) for s in h for v in s['variants'] for n in v['nodes']};rows=[]
    for f in man['files']:
        b=Path(f['path']).read_bytes();env=UnityPy.load(b[8:] if b.startswith(b'UnityRawUnityFS\0') else b)
        for o in env.objects:
            if o.type.name!='MonoBehaviour':continue
            try:t=o.read_typetree()
            except Exception:continue
            c=str(o.assets_file.name).rsplit('/',1)[-1].lower();p=t.get('m_Script',{});fid=p.get('m_FileID',0);sc=str(o.assets_file.externals[fid-1].path).rsplit('/',1)[-1].lower() if fid else c;s=scripts.get((sc,str(p.get('m_PathID'))))
            if not s or s.get('m_AssemblyName')=='Unity.Timeline':continue
            go=t.get('m_GameObject',{});membership=selected.get(str(go.get('m_PathID')))
            row={'cab':c,'pathId':str(o.path_id),'bundle':f['bundle'],'script':s,'gameObject':go,'in_selected_UI_or_world_root':membership,'data':t};rows.append(row)
    target=OUT/'custom_script_usage.json';target.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    for r in rows:print(r['script'].get('m_ClassName'),r['script'].get('m_AssemblyName'),'selected',r['in_selected_UI_or_world_root'],'data_keys',list(r['data']))
if __name__=='__main__':main()
