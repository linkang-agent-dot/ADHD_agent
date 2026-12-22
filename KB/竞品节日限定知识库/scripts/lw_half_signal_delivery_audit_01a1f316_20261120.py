"""Verify the newly recovered16199 preview and its exact source/native empty-signal evidence."""
import json,hashlib,zipfile,io
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageSequence
import numpy as np
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';B=A/'新增16199_高光6秒_R8'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
batch=read(B/'manifest.json');assert len(batch['records'])==1;row=batch['records'][0];assert row['id']=='16199' and not row['ready_for_gallery'] and row.get('leader_body_verdict','pending')=='pending'
proof=read(A/'源审计/16199_SignalReceiver原绑定.json');receiver=proof['receivers'][0];assert receiver['script']['m_AssemblyName']=='Unity.Timeline.dll' and receiver['serialized']['m_Events']=={'m_Signals':[],'m_Events':[]}
gate=row['original_native_empty_signal_receiver'];assert gate['expected_count']==gate['bound_count']==1 and gate['registered_signals_empty'] and gate['original_component_preserved']
for k in ['cover','details','original_frames','original_render_frames_mp4']:
 media=row[k];assert hashlib.sha256(Path(media['path']).read_bytes()).hexdigest()==media['sha256']
crop=row['cover_crop_union_selected_interval'];lost=0
with zipfile.ZipFile(row['original_frames']['path']) as z:
 ts=[json.loads(s) for s in z.read('frames.jsonl').decode('utf-8').splitlines()];fps=row['cover']['source_fps'];start=round(row['cover_excerpt_start_seconds']*fps)
 for t in ts[start:start+6*fps]:
  with Image.open(io.BytesIO(z.read('frames/'+t['file']))) as im:m=np.any(np.asarray(im.convert('RGB'))!=[85,97,111],axis=2)
  lost+=int(m.sum()-m[crop[1]:crop[3],crop[0]:crop[2]].sum())
assert lost==0
duration=edges=0
with Image.open(row['cover']['path']) as gif:
 for f in ImageSequence.Iterator(gif):
  duration+=f.info.get('duration',0);a=np.asarray(f.convert('RGB'));assert tuple(a[0,0])==(85,97,111);m=np.any(a!=[85,97,111],axis=2);edges=max(edges,int(m[0].sum()+m[-1].sum()+m[:,0].sum()+m[:,-1].sum()))
assert duration==6000 and edges==0 and row['cover']['bytes']<=3*2**20
receipt=read(A/'原生暂存/native_empty_signal_r8/out/receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after']
row.update(self_visual_notes='原主体/原Timeline高光可辨，主体相对较小，待leader确认；未获放行',display_warnings=['主体相对偏小·待leader确认'],native_component_evidence=str(A/'源审计/16199_SignalReceiver原绑定.json'),native_guard_build_evidence=str(A/'源审计/R8_原生Signal门禁构建.json'))
write(B/'逐款JSON/16199.json',row);batch.update(ids=['16199'],review_batch_frozen=True,leader_verdict='pending',ready_for_gallery=False);write(B/'manifest.json',batch)
report={'at':datetime.now().astimezone().isoformat(),'result':'PASS for source/native capture and cover self-review; leader pending','ids':['16199'],'source_job':row['source_job'],'native_timeline_seconds':row['timeline_source_duration_seconds'],'native_frames':len(ts),'cover_source_interval_seconds':[10,16],'cover_bytes':row['cover']['bytes'],'actual_cover_ms':duration,'cropped_original_foreground_pixels':lost,'decoded_cover_edge_pixels':edges,'source_counts':row['source_counts'],'original_empty_signal_receiver_bound':gate,'own_tool_uninstalled':True,'ready_for_gallery':False,'new_A_B_C':[1,0,0]}
write(B/'交付自验.json',report)
(B/'README.md').write_text('''# 新增突破候选：16199

精确ID：[16199]，新自验A1，尚待leader，ready=false；主体相对偏小但原Timeline变化可辨，供确认。

原SignalReceiver来自完整原Unity.Timeline.dll（SHA不变），源信号/反应两列表均空。预检仅对该原生空事件情形放开；R8原生计数1、原程序集、Count/注册信号为空均验过，没有删除组件或重写事件。旧R7先因宿主自身白名单拒绝，失败输入/回执保留；新R8使用既有2022.3隐藏独立batch，RAM11.7GiB、其他batch0、D5.36GiB，NDK偏好已还原，不装新版本。

33个新增依赖由AWM用1.65s取齐，大小/CRC/SHA及源指纹通过。新原生完整Timeline17.833秒214帧，原138PS/6Animator/1Director/143LOD对象完整、全帧0触边/粉色；原SignalReceiver绑定1且缺失数仍只含手工重放SceneLOD。

封面选原速10~16秒高光，6秒、2,002,977B（<3MiB），仅裁所选全部原前景并集外纯背景，删原前景0像素。全长原GIF/原生MP4/PNG ZIP仍按manifest详情指针保留；旧版与原件不改。实际GIF见../新增16199_R8高光_实际GIF.png；源/构建/原生证据见交付自验.json与源审计。

这是独立新增单款，不加入已冻结的后续60六批，也不加入已批94；报审按本目录固定ID及SHA。设备已卸工具归还，网页未改。只证明原资源中性宿主预览，不扩成原客户端全环境等价。
''',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
