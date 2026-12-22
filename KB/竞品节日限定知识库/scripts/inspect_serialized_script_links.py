"""Read basic MonoBehaviour script links even when custom field type trees are stripped.

check_read=False is intentionally partial: never treat missing custom fields as empty.
"""
import argparse,json,sys
from pathlib import Path
ap=argparse.ArgumentParser(__doc__)
ap.add_argument('folder',type=Path)
ap.add_argument('--deps',type=Path,required=True)
ap.add_argument('--file',required=True)
ap.add_argument('--id',type=int,action='append',required=True)
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args();sys.path.insert(0,str(args.deps))
import UnityPy
env=UnityPy.load(str(args.folder))
def leaf(name):return str(name).replace('\\','/').rsplit('/',1)[-1]
scripts={}
for o in env.objects:
    if o.type.name=='MonoScript':
        t=o.read_typetree(check_read=False)
        scripts[(leaf(o.assets_file.name),o.path_id)]={k:t.get(k) for k in ['m_Name','m_ClassName','m_Namespace','m_AssemblyName']}
results=[]
for o in env.objects:
    if leaf(o.assets_file.name)!=args.file or o.path_id not in args.id:continue
    t=o.read_typetree(check_read=False);ptr=t.get('m_Script',{})
    fid=ptr.get('m_FileID',0)
    target=leaf(o.assets_file.name) if fid==0 else leaf(o.assets_file.externals[fid-1].path)
    results.append({'file':leaf(o.assets_file.name),'pathId':o.path_id,'type':o.type.name,'object_bytes':o.byte_size,'basic_fields':t,'resolved_script_file':target,'resolved_script':scripts.get((target,ptr.get('m_PathID'))),'scope':'Basic fields only; custom serialized fields omitted, not empty.'})
assert len(results)==len(args.id),'Some requested objects missing'
assert not args.out.exists()
args.out.write_bytes((json.dumps(results,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print(json.dumps([{k:r[k] for k in ['file','pathId','object_bytes','resolved_script']} for r in results],ensure_ascii=False))
