"""Complete source hash manifest before a fresh R10 verification build; no C# source changes."""
import json,hashlib
from datetime import datetime
from pathlib import Path
Q=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/UnityProjectNightR6');p=Q/'outputs/semantic-source.json'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(p);assert m['runtime_revision'].startswith('R10')
assert sha(Q/'Assets/FXQualityPlayer.cs')==m['fxquality_source_host']['sha256']
assert sha(Q/'Assets/Preview/SsNativePlayer.cs')==m['preview_player_source']['sha256']
m['source_files']={str(f.relative_to(Q)):sha(f) for f in (Q/'Assets').rglob('*') if f.is_file() and f.suffix in ('.cs','.asmdef','.xml')}
m['at']=datetime.now().astimezone().isoformat()
m['changes']='R10 adds source-scoped original FXQuality lifecycle and authored LOD arrays; preserves R9 default prefab Night/PS/Animator fields. No host-triggered Play, source asset edit or invented setting-module value. Any unsupported source game-setting branch hard fails.'
m['source_digest_note']='Initial R10 preparation recorded new explicit FX/player hashes but inherited old source_files map. Reconciled the map from unchanged C# sources here; perform a fresh build after this timestamp before staging any request.'
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(at=m['at'],fresh_build_required=True,source_count=len(m['source_files'])),ensure_ascii=False))
