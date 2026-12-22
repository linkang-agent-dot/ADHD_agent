"""Group currently retained unfinished roots from original component/script evidence."""
import argparse,json,subprocess,sys
from collections import Counter
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--export-support',action='store_true');args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119';BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=read(STAGE/'LW_前半_范围与进度.json');ids=scope['retained_unstaged_ids']
missing=[sid for sid in ids if not (BASE/'night'/(sid+'_runtime_support.json')).exists()]
if args.export_support and missing:
    subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('export_lw_city_runtime_support.py')),'--skin-ids',*missing],check=True,stdout=subprocess.DEVNULL)
blocked={r['id']:r for r in read(STAGE/'LW_前半_阻塞清单.json')['records']}
rows=[]
for sid in ids:
    p=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'/(sid+'.json');audit=read(p);support=BASE/'night'/(sid+'_runtime_support.json');s=read(support) if support.exists() else {}
    scripts=s.get('scripts');counts=audit['component_counts']
    group=('native_or_quality_block' if sid in blocked else 'source_support_not_exported' if scripts is None else 'original_timeline' if counts.get('PlayableDirector') else 'original_simple' if 'SimpleAnimation' in scripts else 'original_animator' if counts.get('Animator') else 'particles_only_or_other_script')
    rows.append({'id':sid,'name':audit['name'],'configured_root':audit['configured_root'],'has_dynamic':audit['has_dynamic'],'component_counts':counts,'scripts':dict(Counter(scripts)) if scripts is not None else None,'group':group,'source_audit':str(p),'runtime_support':str(support) if s else None,'quality_block':blocked.get(sid)})
out=STAGE/'LW_本窗保留未交_原源分家.json';out.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'scope':'Only retained unfinished configurations after leader04:08 transfer; categories describe observed source components, not playability or qualification.','records':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'groups':dict(Counter(r['group'] for r in rows)),'records':[{k:r[k] for k in ['id','name','group','scripts','component_counts']} for r in rows]},ensure_ascii=False))
