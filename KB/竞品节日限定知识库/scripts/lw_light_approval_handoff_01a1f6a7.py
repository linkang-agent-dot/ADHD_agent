"""Refresh the single approval knowledge entry from exact receipts; never modify frozen manifests or publish."""
import json,hashlib,re
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';C=A/'LW角色发黑_01a1f6a7';S=C/'冲刺_1356';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
state=read(S/'状态.json');events=sorted(state['LW_bulk_approval_events'],key=lambda e:e['dispatch_at']);approved_ids={sid for e in events for sid in e['ids']};current=read(S/'当前进度与接管.json');assert current['bulk_approved_count']==len(approved_ids);latest=events[-1]
for event in events:assert sha(Path(event['approved_manifest']))==event['approved_manifest_sha256'] and sha(Path(event['source_manifest']))==event['source_manifest_sha256']
milestones='；'.join(e['dispatch_at'][11:16]+' '+Path(e['source_manifest']).parent.name.removeprefix('报审_修复')+'：'+e['source_manifest_sha256'][:12]+'→'+e['approved_manifest_sha256'][:12] for e in events)
closed_note=str(len(approved_ids))+'替换媒体已批＋3方法样本＋'+','.join(current.get('original_preserved_ids',[]))+'保原=154，来源/验收余0。21:13已批准16027冻结新媒体，覆盖21:07该款保原处置；16023原空槽保原结案。'
recipe='- **LW角色V28修法及精确批量媒体已批** → leader11-20 14:04通过16166/16216/16054，后续精确批准：'+milestones+'。原黑恢复原色，Shader/材质/贴图不改，仅原URP每对象LightData|OcclusionProbe＋Cull前中性白方向光，保旧机位/原周期/源native SHA；6秒高光仅从原完整周期逐款择窗，不补色。各批40媒体实际SHA核验后另出approved_manifest，旧报审逐字节不动；16100按同SHA本地补取，第三10仅高光冻结版，不泛放普通草稿。精确ID与四媒体SHA取D:/CompetitorRender/LWLight_01a1f6a7_20261120/leader已批_*/approved_manifest.json；最新数量取当前机器账。批准不等于实际上线，未收精确上线回执不清新原帧；夜班仅换媒体、保ID/标签/配置，旧GIF/MP4保历史。APK97ef21d2硬链接禁覆盖，冷工程不复制Library。入口='+str(C/'README.md')+'。（2026-11-20）'
recipe=recipe.replace('各批40媒体','各批实际全部四类媒体')
if current.get('LW_closed'):recipe=recipe.replace('（2026-11-20）',closed_note+'最终入口='+current['closeout']['table']+'。（2026-11-20）')
p=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');text=p.read_text(encoding='utf-8-sig');pattern=r'^- \*\*LW角色V28[^\n]*$';assert len(re.findall(pattern,text,re.M))==1;p.write_text(re.sub(pattern,lambda _:recipe,text,count=1,flags=re.M),encoding='utf-8')
memory='- [LW最新批准状态：精确已批'+str(len(approved_ids))+'，最新'+latest['dispatch_at'][11:16]+'派单](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/当前进度与接管.json)：150批量自验中已批'+str(len(approved_ids))+'/待批'+str(current['bulk_pending_approval_count'])+'，另3方法样本；已收实际上线回执'+str(current['formal_replacement_count'])+'。最新批准路径'+latest['approved_manifest']+'，SHA '+latest['approved_manifest_sha256']+'，绑定冻结'+latest['source_manifest_sha256']+'；各批媒体实际SHA已核，不改原报审/冻结150来源索引，不加自验或新增计数。夜班按独立已批映射保ID/标签仅换媒体，未收精确上线回执不清新原帧。第三10批准只属高光ee92f07e版，普通草稿不继承；采集已齐，后续回送现成批次证据。'
if current.get('LW_closed'):memory+=' 已收口：'+closed_note+'最终接管及夜班映射='+current['closeout']['table']+'；之后转SS尾部协作，不重复本线渲染。'
p=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');text=p.read_text(encoding='utf-8-sig');pattern=r'^- \[LW最新批准状态：[^\n]*$';assert len(re.findall(pattern,text,re.M))==1;p.write_text(re.sub(pattern,lambda _:memory,text,count=1,flags=re.M),encoding='utf-8')
marker='<!--LW_APPROVAL_CURRENT_6A7_START-->';end='<!--LW_APPROVAL_CURRENT_6A7_END-->';section=marker+'\n最新精确批准共'+str(len(approved_ids))+'款、待批'+str(current['bulk_pending_approval_count'])+'款；实际上线回执'+str(current['formal_replacement_count'])+'。'+milestones+'。最新独立批准：`'+latest['approved_manifest']+'`，同目录夜班媒体替换_已批.json可用。未改冻结报审，已批不当上线，未上线不清新原帧；第三10仅高光版获批。\n'+end+'\n\n'
if current.get('LW_closed'):section=section.replace(marker,marker+'\n**LW154款最终收口：'+closed_note+'** [最终接管与夜班映射]('+current['closeout']['table'].replace(chr(92),'/')+')。下方旧待批字样仅来源历史，实际上线回执仍另计。')
p=A/'接管_续做.md';text=p.read_text(encoding='utf-8-sig')
if marker in text:text=re.sub(re.escape(marker)+r'.*?'+re.escape(end)+r'\s*',lambda _:section,text,count=1,flags=re.S)
else:
 heading='## LW受光修复接管：150款新媒体已交审（C窗，11-20 21:15）';assert text.count(heading)==1;text=text.replace(heading,heading+'\n\n'+section,1)
p.write_text(text,encoding='utf-8')
p=D/'150款报审总索引/README.md';text=p.read_text(encoding='utf-8-sig');start='<!--LW_APPROVAL_SUMMARY_START-->';end='<!--LW_APPROVAL_SUMMARY_END-->';summary=start+'\n当前精确已批'+str(len(approved_ids))+'、待批'+str(current['bulk_pending_approval_count'])+'，实际上线回执'+str(current['formal_replacement_count'])+'；本目录manifest仍为冻结来源快照。\n'+'\n'.join('- '+e['dispatch_at'][11:16]+'：`'+e['approved_manifest']+'`' for e in events)+'\n'+end+'\n\n'
if start in text:text=re.sub(re.escape(start)+r'.*?'+re.escape(end)+r'\s*',lambda _:summary,text,count=1,flags=re.S)
else:text=summary+text
p.write_text(text,encoding='utf-8');print(json.dumps({'approved':len(approved_ids),'pending':current['bulk_pending_approval_count'],'latest':latest['approved_manifest'],'frozen_manifests_unchanged':True},ensure_ascii=False))
