"""Stage byte-exact decompiled original classes in the owned preview; no shared editor changes."""
import hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night')
sources={'SimpleAnimation.decompiled.cs':'SimpleAnimation.cs','SimpleAnimationPlayable.decompiled.cs':'SimpleAnimationPlayable.cs','FibMatrix.ObjectPool`1.decompiled.cs':'ObjectPool.cs','CustomPlayableExtensions.decompiled.cs':'CustomPlayableExtensions.cs'}
rows=[]
for source,name in sources.items():
    p=BASE/'decompiled_restorable'/source;raw=p.read_bytes()
    for folder in [ROOT/'scripts/lw_city_original_preview/original_runtime',Path(r'D:\CompetitorRender\LWCity_20261119\Assets\OriginalRuntime')]:
        folder.mkdir(parents=True,exist_ok=True);dest=folder/name
        if dest.exists():assert dest.read_bytes()==raw,'Do not overwrite a manually changed original clone'
        else:shutil.copyfile(p,dest)
    rows.append({'type_source':str(p),'runtime_name':name,'sha256':hashlib.sha256(raw).hexdigest(),'semantic_changes':False})
proof={'scope':'Original SimpleAnimation/SimpleAnimationPlayable from original Assembly-CSharp; ObjectPool from original BaseUtils; C#7.3 decompilation, no hand-written replacement animation',
       'assemblies_origin':str(BASE/'original_managed/origin.json'),'files':rows,'render_verified':False}
(BASE/'simple_animation_source_restore.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
