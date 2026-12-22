"""Close exact new4: two visually checked native stills, two documented blockers."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
D=Path('D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121');R=Path(__file__).resolve().parent.parent;C=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7'
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now(ZoneInfo('Asia/Shanghai')).isoformat()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
O=D/'交付暂存/Night2_日间默认静图';F=D/'报审_Night2_日间原生静图';assert not F.exists(),'Existing frozen review must not be overwritten'
m=rd(O/'manifest.json');assert m['ids']==['29200832','29200690']
review='已查看本轮原生封面接触表：832四龟/屋顶底座与武器完整，690冰雪城堡塔尖/底座/左右投影完整；原色正常，无裁边/洋红。72帧RGB逐帧一致，按PNG默认态交，不造GIF，不声明夜效还原。'
for r in m['records']:
 r.update(self_visual_review='pass',self_visual_review_at=now,self_visual_review_note=review,self_qualified=True)
 write(O/r['id']/'manifest.json',r)
m.update(qualified_count=2,visual_review_pending=False,self_visual_review=review,self_visual_review_at=now,leader_approval='pending');write(O/'manifest.json',m)
shutil.copytree(O,F)
frozen=rd(F/'manifest.json')
for r in frozen['records']:
 for entry in r['files'].values():entry['path']=str(F/r['id']/Path(entry['path']).name);assert sha(Path(entry['path']))==entry['sha256']
 write(F/r['id']/'manifest.json',r)
frozen['contact_sheet']['path']=str(F/'contact_sheet.png');write(F/'manifest.json',frozen)
clip=rd(D/'1233_原Clip事件.json');sound=D/'原方法证据/PlaySoundHelper_原ARM64.txt';events=D/'原方法证据/原EventManager_原ARM64.txt';assert sound.is_file() and events.is_file()
blocked=[dict(id='29201233',label='施工中·PlaySoundHelper 原事件/音效方法未还原',reason='原活跃PlaySoundHelper的OnEnable需真正注册city_strong_hold_stop_sound；已追到EventManager.AddListener/ActionEvtList与Singleton创建支路，泛型创建调用及完整回调/音效链未闭合。原25.3s clip无事件不能据此删脚本或换空方法，未强行送不支持宿主。',evidence=[dict(path=str(p),sha256=sha(p)) for p in [sound,events,D/'1233_原Clip事件.json',D/'1233_原空槽初筛.json']],new_native_jobs=0,source_material_bug_not_asserted=True),dict(id='29200964',label='施工中·原资源启用阴影网格材质槽为空',reason='原wanshengjiegaojisishen_shadow及祖先启用，SkinnedMeshRenderer启用、Mesh810顶点/2082索引、主材质PPtr为null。继承两次失败，只离线核源，不补材质/删网格/再投原生；原客户端动态赋材质未闭合，不断言原游戏缺陷。',evidence=[dict(path=str(D/'964_离线核源/核源结论.json'),sha256=sha(D/'964_离线核源/核源结论.json'))],new_native_jobs=0,prior_known_failure_count=2,retry_allowed=False)]
state=rd(D/'状态.json');state.update(at=now,phase='本轮限时攻坚收口：2原生静图自验待批、2施工中',qualified_ids=m['ids'],approved_ids=[],construction_ids=[r['id'] for r in blocked],review_manifest=str(F/'manifest.json'),review_manifest_sha256=sha(F/'manifest.json'),contact_sheet=str(F/'contact_sheet.png'),new_native_job_count=1,new_encode_AWM_jobs=0)
for r in state['records']:
 r['finished_at']=now
 if r['id'] in m['ids']:r.update(status='原生PNG静图自验通过·待leader批准',qualified=True,ready_for_gallery=False,review_manifest=str(F/'manifest.json'))
 else:
  b=next(b for b in blocked if b['id']==r['id']);r.update(status=b['label'],qualified=False,ready_for_gallery=False,blocker=b['reason'],new_native_jobs=0)
  if r['id']=='29200964' and r['started_at'] is None:r['started_at']=datetime.fromtimestamp((D/'964_离线核源/核源结论.json').stat().st_mtime,ZoneInfo('Asia/Shanghai')).isoformat()
write(D/'状态.json',state)
mapping=dict(at=now,ids=[r['id'] for r in blocked],records=blocked,excluded_self_reviewed_pending_ids=m['ids'],old_technical15_reopened=False,ready_media=0,web_modified_by_this_session=False)
write(D/'施工中映射.json',mapping)
lines=['# 新增四根：2原生静图待批，2施工中','', '| ID | 本轮结论 | 证据/产物 |','|---|---|---|', '|29200832|原生日间默认PNG自验通过，夜效未还原；待leader批准|[封面](报审_Night2_日间原生静图/29200832/cover.png)|','|29200690|原生日间默认PNG自验通过，夜效未还原；待leader批准|[封面](报审_Night2_日间原生静图/29200690/cover.png)|', '|29201233|施工中·PlaySoundHelper 原事件/音效方法未还原|[原ARM64](原方法证据/PlaySoundHelper_原ARM64.txt)、[EventManager](原方法证据/原EventManager_原ARM64.txt)|', '|29200964|施工中·原资源启用阴影网格材质槽为空；继承2次失败，不再投原生|[离线原源核验](964_离线核源/核源结论.json)|','', '[冻结报审清单](报审_Night2_日间原生静图/manifest.json) · [接触表](报审_Night2_日间原生静图/contact_sheet.png) · [夜班施工中映射](施工中映射.json)','', 'Night2是原prefab真机原Shader默认态，每款6秒/72原帧逐帧RGB一致，故交PNG封面；原生观察MP4和原帧ZIP保留。原夜UV机制存在，has_dynamic=true不改；本次静态观察不代表夜间功能还原。静图不是前窗提取Sprite参考图。','', '原根/材质/Shader/组件字段/活跃状态不改；不强播、不补假。1个原生job处理Night2，编码本机；作业20261120-173928-545b57工具卸载Success、viewer_present_after=false，源input指纹verify匹配。', '', '1233已追22个helper方法、24个事件/单例方法的原ARM64；受限宿主中尚无可核的完整注册/回调链，保施工中，不拿无Clip事件替代语义证明。后续必须先闭合Singleton泛型创建及ActionEvtList调用再编自己的候选，不删原脚本。964只核原源，新增原生0。分款实际时间见状态.json，未宣称各款用满30分钟。', '', '旧技术15继续5已批+10施工中、原SS40/LW154不重启；788五款不在本四根范围。批准仍为0，网页未操作；待leader审核2静图，夜班按两施工中映射处理。', '', '本轮工具入口：scripts/ss_nightsound4_static_delivery_01a1f6a7.py（静态帧专用，任何像素变化即拒绝），scripts/ss_nightsound4_964_offline_01a1f6a7.py（只读原源）。冻结报审不得重跑覆盖；审批另写回执。']
(D/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');(D/'施工中清单_一页.md').write_text('\n'.join(['# 新增四根施工中清单','', '| ID | 显示标签 | 关键证据 |','|---|---|---|']+[f"|{b['id']}|{b['label']}|{b['evidence'][0]['path']}|" for b in blocked]+['','832/690已自验待批，排除施工中；旧技术15不重开。新4审批0、网页未改。'])+'\n',encoding='utf-8')
pointer=dict(at=now,root=str(D),ids=state['ids'],qualified_pending=m['ids'],construction=mapping['ids'],approved=[],review_manifest=str(F/'manifest.json'),review_manifest_sha256=sha(F/'manifest.json'),construction_mapping=str(D/'施工中映射.json'),construction_mapping_sha256=sha(D/'施工中映射.json'))
write(C/'后续NightSound4_当前指针.json',pointer)
p=C/'README.md';old=p.read_text(encoding='utf-8-sig');marker='<!-- NIGHTSOUND4_CLOSEOUT_CURRENT -->';assert marker not in old;p.write_text(marker+'\n# 新增4本轮结论：2原生静图待批、2施工中\n\n29200832/29200690主体完整，原生72帧观察静止，交PNG+6s观察MP4+原帧ZIP，标签「日间默认形态·夜间灯效未还原」；原Night UV机制has_dynamic=true保留，不造GIF。29201233原PlaySoundHelper事件/音效链未闭合、29200964启用阴影网格材质槽原空（保2失败/不再投原生）留施工中。审批0，不声称上线；[唯一入口]('+str(D/'README.md').replace('\\','/')+')、[当前机器指针](后续NightSound4_当前指针.json)。下方旧技术15/SS40历史不重开。\n\n'+old,encoding='utf-8')
shared=C.parent/'SS_01a1f316/分工_SS_20261120.md';old=shared.read_text(encoding='utf-8-sig');marker='<!-- NIGHTSOUND4_6A7_ROUND_RESULT -->';assert marker not in old;shared.write_text(marker+'\n新增NightSound4由6a7本轮处理：832/690原生日间默认PNG自验待批，1233原事件音效链未还原/964原启用阴影Mesh空材质施工中。964保两失败不重试；旧技术15不重开。精确证据与报审入口D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121/README.md。新增原生1job/2款，本机编码，尚无新批准。\n\n'+old,encoding='utf-8')
print(json.dumps(pointer,ensure_ascii=False))
