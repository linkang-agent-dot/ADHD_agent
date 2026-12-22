"""Bind exact leader01:49 approval to frozen Night2 PNGs. Never alters review/media bytes."""
import copy,json,hashlib
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121');R=Path(__file__).resolve().parent.parent;C=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7';F=D/'报审_Night2_日间原生静图/manifest.json';O=D/'leader已批_Night2_0149';assert not O.exists(),'Preserve existing approval; do not duplicate'
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now().astimezone().isoformat()
frozen_sha='fc9d24f61284c75562b88b8ae9929a1f5acd96da014d0428a9299bfd3e617118';assert sha(F)==frozen_sha;frozen=rd(F);ids=['29200832','29200690'];assert frozen['ids']==ids
for r in frozen['records']:
 for f in r['files'].values():assert sha(Path(f['path']))==f['sha256']
assert sha(Path(frozen['contact_sheet']['path']))==frozen['contact_sheet']['sha256'];O.mkdir()
approval=dict(authority='leader linkang-25，用户授权派单',declared_at='2026-11-21T01:49:00+08:00',recorded_at=now,quote='0832/0690 静图通过，已转夜班。1233/0964 照口径收口。',ids=ids,scope='原生日间默认形态PNG；夜间灯效未还原。has_dynamic=true保原源UV机制，本次默认态观察静止。',source_review_manifest=str(F),source_review_manifest_sha256=frozen_sha,approved_media_does_not_imply_online=True)
m=copy.deepcopy(frozen);m.update(at=now,approved_ids=ids,approved_count=2,leader_approval=approval,ready_for_gallery=True,published=False,publication_receipt=None)
for r in m['records']:
 r.update(qualified=True,ready_for_gallery=True,leader_approval='approved',leader_verdict='approved',leader_approval_receipt=approval,published=False,cover=dict(r['files']['cover.png'],format='PNG'),mp4=dict(r['files']['native_observation_6s.mp4'],scope='原生日间默认态6秒观察区间，不代表完整夜效'),original_frames=r['files']['native_frames.zip'],original_native_full_png=r['files']['native_full.png'])
 for name in ['cover','mp4','original_frames','original_native_full_png']:assert sha(Path(r[name]['path']))==r[name]['sha256']
(O/'approved_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');manifest_sha=sha(O/'approved_manifest.json')
(O/'README.md').write_text('# Night2静图已获leader01:49批准\n\n精确29200832、29200690；[正式已批清单](approved_manifest.json)。原日间默认形态PNG，夜间灯效未还原；has_dynamic=true保持原源夜UV机制，本次观察静止，不造GIF。\n\n冻结报审SHA '+frozen_sha+'，原媒体与报审均不改。leader已转夜班，本窗补交正式绑定；尚无本窗核实的实际上线回执。29201233/29200964按施工中收口，964继承两失败不重试。\n',encoding='utf-8')
state=rd(D/'状态.json');state.update(at=now,phase='新增四根收口：2原生静图已批待夜班上线回执、2施工中不重试',approved_ids=ids,approved_manifest=str(O/'approved_manifest.json'),approved_manifest_sha256=manifest_sha,approval=approval,construction_closed_ids=['29201233','29200964'])
for r in state['records']:
 if r['id'] in ids:r.update(status='原生日间默认PNG已获leader01:49批准·待实际上线回执',leader_approval='approved',ready_for_gallery=True,published=False)
 else:r.update(closed_by_leader='leader2026-11-21 01:49照口径收口',further_native_retry_allowed=False)
(D/'状态.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
pointer=rd(C/'后续NightSound4_当前指针.json');pointer.update(at=now,qualified_pending=[],approved=ids,approved_manifest=str(O/'approved_manifest.json'),approved_manifest_sha256=manifest_sha,publication_verified=False,construction_closed_ids=state['construction_closed_ids']);(C/'后续NightSound4_当前指针.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8')
readme=D/'README.md';text=readme.read_text(encoding='utf-8-sig').replace('2原生静图待批','2原生静图已批').replace('夜效未还原；待leader批准','夜效未还原；leader01:49已批准').replace('批准仍为0，网页未操作；待leader审核2静图，夜班按两施工中映射处理。','leader01:49已批准2静图并转夜班；本窗未操作网页、未核实实际上线。1233/964照口径施工中收口，不再投入原生。');readme.write_text('# 最新：leader01:49已批Night2静图\n\n[正式批准与精确媒体SHA](leader已批_Night2_0149/approved_manifest.json)；原冻结报审不改，夜班实际上线回执另计。\n\n'+text,encoding='utf-8')
p=C/'README.md';text=p.read_text(encoding='utf-8-sig');marker='<!-- NIGHTSOUND4_LEADER_APPROVED_0149 -->';assert marker not in text;p.write_text(marker+'\n# 新增4已收口：832/690静图已批，1233/964施工中\n\nleader01:49明确通过29200832/29200690原生日间默认态PNG、已转夜班；[正式批准清单]('+str(O/'approved_manifest.json').replace('\\','/')+')绑定冻结报审与逐媒体SHA，保留夜效未还原标签。1233/964照口径施工中收口，964保两失败不重试；不把批准当已上线，不重开旧技术15。下方“待审/批准0”为历史。\n\n'+text,encoding='utf-8')
shared=C.parent/'SS_01a1f316/分工_SS_20261120.md';text=shared.read_text(encoding='utf-8-sig');shared.write_text('<!-- NIGHTSOUND4_APPROVED_0149 -->\n6a7新增4：leader01:49已批29200832/29200690静图并转夜班；29201233/29200964施工中收口，不再重试。正式批准D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121/leader已批_Night2_0149/approved_manifest.json，实际上线另计；本次新增批准2，新增原生/编码0。\n\n'+text,encoding='utf-8')
recipe=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');text=recipe.read_text(encoding='utf-8-sig');lines=text.splitlines(keepends=True);idx=next(i for i,line in enumerate(lines) if line.startswith('- **SS原世界主城GIF精确批准与闭集去重**'));addition=' 11-21 01:49另批29200832/29200690原生日间默认静图：R14b真机72帧/6s逐帧RGB一致则交PNG+观察MP4+原帧ZIP、不造GIF；原夜UV机制has_dynamic=true保留，标签夜效未还原，不混原提取Sprite参考。正式批准入口=D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121/leader已批_Night2_0149/approved_manifest.json；1233/964施工中收口，964保两失败。';assert addition not in text;lines[idx]=lines[idx].rstrip('\r\n')+addition+'\n';recipe.write_text(''.join(lines),encoding='utf-8')
assert sha(F)==frozen_sha
print(json.dumps(dict(ids=ids,approved_manifest=str(O/'approved_manifest.json'),approved_manifest_sha256=manifest_sha,review_unchanged=True,new_AWM_jobs=0,new_encoding_runs=0,published=False),ensure_ascii=False))
