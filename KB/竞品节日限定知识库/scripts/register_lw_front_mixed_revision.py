"""Register the exact mixed-host diff and freeze the owned revision before compilation."""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;TL=ROOT/'scripts/lw_timeline_front_01a1f32a';PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119');STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
old=STAGE/'原宿主_v14-before-mixed-0417';assert sha(old/'LwTimelinePlayer.cs')=='2846d4dd509ec33f84fdfb2116e9ceb4f8568dbeb66dbd473a8b69337e56872e'
assert sha(PROJECT/'Assets/OriginalPreview/LwTimelinePlayer.cs')==sha(old/'LwTimelinePlayer.cs')
assert sha(PROJECT/'Assets/Plugins/Unity.Timeline.dll')=='8adadcd12e74ed92b768ebda0839af6b838369910ab70c220825fb769787830d'
for source in (PROJECT/'Assets/OriginalRuntime').glob('*.cs'):assert sha(source)==sha(old/source.name),'No original animation semantics may change'
shutil.copyfile(TL/'LwTimelinePlayer.cs',PROJECT/'Assets/OriginalPreview/LwTimelinePlayer.cs')
p=TL/'source_origins.json';proof=read(p);revision='v15-mixed-original-simple-timeline'
assert not any(r['revision']==revision for r in proof['upstream_revisions'])
row={'revision':revision,'at':datetime.now().astimezone().isoformat(),'source':str(old/'LwTimelinePlayer.cs'),'source_sha256':sha(old/'LwTimelinePlayer.cs'),'our_timeline_sha256':sha(TL/'LwTimelinePlayer.cs'),
 'only_adaptations':['Compose existing original SimpleAnimation component with existing original Timeline host','Reuse original RequireComponent Animator activation gate from the previously validated owned Simple host','Observe each active original Default state per native frame and keep exact counts; no forced Play or source timing edits'],
 'authority':'leader04:12 continue retained28; original source inventory confirms mixed Simple+Timeline roots','semantic_source_classes_unchanged':True,'render_verified':False}
proof['upstream_revisions'].append(row);proof.update(current_revision=revision,current_revision_render_verified=False,current_revision_verified_captures=[])
p.write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(row,ensure_ascii=False))
