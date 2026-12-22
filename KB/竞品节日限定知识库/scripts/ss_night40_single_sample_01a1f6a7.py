"""Report one existing native sample honestly; preserve all frozen inputs and approvals."""
import hashlib,json
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageSequence
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119';D=A/'SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.now().astimezone().isoformat();scope=read(D/'40根_11点13指令执行.json')
semantic=E/'来源证据/Night40_原判型与调用边界.json';audit=read(semantic);assert audit['count']==40 and audit['serialized_type_counts']=={'2147483647':22,'0':334} and audit['conditional_type_counts']=={'0':356}
record=D/'报审_原prefab状态_首10/逐款JSON/29200875.json';r=read(record);assert not r['ready_for_gallery'] and not r['full_Night_runtime_restored']
for kind in ['cover','detail','mp4','original_frames']:
 p=Path(r[kind]['path']);assert p.is_file() and p.stat().st_size==r[kind]['bytes']
assert sha(Path(r['cover']['path']))==r['cover']['sha256']
dest=D/'单根报审_29200875_原语义边界';assert not dest.exists();dest.mkdir()
sheet=Image.new('RGB',(1280,370),'#f3f4f5');draw=ImageDraw.Draw(sheet);frames=[];elapsed=0
with Image.open(r['cover']['path']) as gif:
 for fr in ImageSequence.Iterator(gif):frames.append((elapsed,fr.convert('RGB').copy()));elapsed+=fr.info.get('duration',0)
assert elapsed==6000
for col,at in enumerate([0,2000,4000,5990]):
 im=max((x for x in frames if x[0]<=at),key=lambda x:x[0])[1];im.thumbnail((310,330),Image.Resampling.LANCZOS);sheet.paste(im,(col*320+(320-im.width)//2,30+(330-im.height)//2));draw.text((col*320+8,5),'29200875 decoded GIF '+str(at/1000)+'s',fill='black')
sheet.save(dest/'实际GIF四时点.png')
proofpaths=[semantic,E/'来源证据/Night40_MapDayAndNight_原调用.txt',E/'来源证据/DayNight_IsDayTime.txt',E/'来源证据/DayNight_Enabled.txt',E/'来源证据/Night_IsRuntimeLoad_TypeInfo交叉引用.json',Path('E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据/MapTileAssetCity_PostLoaded_calls.json'),Path('E:/CompetitorRender/SSCity_01a1f316_20261120/来源证据/MapTileAssetCity_UpdateDayAndNight_calls.json')]
peerpath=A/'SS_后半_01a1f32a/Night40归属复核_1350.json';peer=read(peerpath);assert peer['release_valid'] and not peer['intersection_with_own_retained'] and set(peer['their40'])==set(scope['ids'])
report={'at':now,'id':'29200875','name':r['name'],'status':'restricted_native_sample_only; full original Night semantics not yet closed','source_record':str(record),'source_record_sha256':sha(record),'record':r,'decoded_contact':str(dest/'实际GIF四时点.png'),'decoded_contact_sha256':sha(dest/'实际GIF四时点.png'),'same_existing_media_no_new_capture_or_count':True,'native_executed':{'Night':40,'active':9,'Enable':27,'Refresh':27,'Unload':18,'AssetRequests':0},'known_not_executed_or_not_proved':['MapTileAssetCity.PostLoaded→UpdateDayAndNight→module-derived Show/Hide','IsRuntimeLoad assignment from actual world context; sample true is an explicit test parameter','Actual low-quality PerformanceModule decision','AssetManager request/callback when original Show newly activates source-inactive night sprites','ILFix branch matching the actual client version'],'original_source_semantic_evidence':[{'path':str(p),'sha256':sha(p)} for p in proofpaths],'original_assets_modified':False,'auto_play_or_force_activation_added':False,'new_native_jobs':0,'full_original_Night40_qualified_count':0,'ready_for_gallery':False,'batch_expansion_started':False,'LW_after_SS':True,'peer_confirmation_back':{'path':str(peerpath),'sha256':sha(peerpath),'intersection':0},'peer_confirmation_front':'requested; await explicit reply, not inferred from silence'}
(dest/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(dest/'README.md').write_text('''# 29200875 单根样本与原语义缺口

这是已有原资源原生样本的单根提审，未重录、未新增计数；不是完整Night恢复通过。可看[实际GIF四时点](实际GIF四时点.png)，完整封面/MP4/原PNG路径见[manifest](manifest.json)。原40个Night保留9个active，真实Enable/Refresh27、Unload18、贴图请求0。原Shader/材质/PS/启用状态未改，未加自动播放。

最新只读结论：全40共356 Night，334原type0、22原int.MaxValue。原IsTypeValid为unsigned type<6；CorrectElementType按inAnim→inSprite→inLight→ambient→bloom→Visibility优先级判断；本40在实际调用该方法时均归Visibility。这个条件结论不允许在OnEnable/Awake/Start中新增自动纠正，原Show/Hide才调用它。

已证明的原调用是MapTileAssetCity.PostLoaded→UpdateDayAndNight→MapDayAndNightUtils，includeInactive=true取全Night，DayAndNightModule.IsDayTime=true时Hide(false)，否则Show(false)。IsDayTime还依赖FeatureOpen(day_night_cycle)、调试静态旗标与PastSecond/Duration。本样本没有执行这条世界调用，且IsRuntimeLoad=true是显式实验参数，不是原世界赋值的证明；原Sprite动态加载与对应ILFix版本仍缺运行证据。因此首个满足完整原语义的样本尚未打通，不扩大批量，不把限制写成通过。

继续所需：闭合原世界IsRuntimeLoad/质量参数来源及原模块时钟/FeatureOpen上下文，取得实际被Show激活的原SpriteName到AssetManager加载/回调证据（或能逐分支证明未触发）；核对应版本ILFix。仅补一张图、强开原inactive、造空类或新增自动播放均不能补这条缺口。取源与反汇编证据精确路径/SHA已列manifest，无需重跑旧20或占手机空试。LW按最新11:13排在SS40后。
''',encoding='utf-8')
scope.update(at=now,semantic_audit=str(semantic),semantic_audit_sha256=sha(semantic),single_sample_manifest=str(dest/'manifest.json'),single_sample_sha256=sha(dest/'manifest.json'),single_sample_meets_full_original_semantics=False,full_original_Night40_qualified_count=0,batch_expansion_allowed=False,blocking='Original world/module/flag and actual Sprite loader paths are not closed; existing preview is restricted',peer_confirmation_back=report['peer_confirmation_back'])
(D/'40根_11点13指令执行.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
progress=D/'范围与进度.json';p=read(progress);p.update(latest_received_dispatch='11:13',current_priority='SS40 original NightElement semantics before LW',current_task_ids=scope['ids'],full_original_Night40_qualified_count=0,current_task_status='single restricted sample reported, original semantics gap remains',current_task_receipt=str(D/'40根_11点13指令执行.json'));progress.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8')
entry=D/'README.md';old=entry.read_text(encoding='utf-8-sig');entry.write_text('> 本轮已单列[29200875样本与原语义缺口](单根报审_29200875_原语义边界/README.md)：全40共356 Night判型已审，但原世界调用/加载仍未闭合，完整原语义样本尚未打通，未扩批；LW后排。\n\n'+old,encoding='utf-8')
print(json.dumps({'sample_manifest':str(dest/'manifest.json'),'sample_sha256':sha(dest/'manifest.json'),'full_original_semantics_passed':False,'source_counts':audit['serialized_type_counts'],'new_jobs':0,'back_peer_confirmed':True},ensure_ascii=False))
