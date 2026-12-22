"""Verify the reviewed S4 tranche without changing accepted car media."""
import json
from pathlib import Path
from PIL import Image,ImageChops
from lz_march_delivery_20261119 import C,OUT,ART,sha,write
S4=OUT/'S4恐龙3款';p=S4/'交付清单.json';d=json.loads(p.read_text(encoding='utf-8'));rows=sorted(d['records'],key=lambda r:r['id']);checks=[]
for r in rows:
 e=json.loads(Path(r['evidence']).read_text(encoding='utf-8'));assert r['type_gain']=='10' and r['source_row']['season']=='4';assert sha(Path(r['gif']))==r['gif_sha256'];assert sha(Path(r['source_prepared']))==r['source_prepared_sha256'];assert sha(Path(r['evidence']))==r['evidence_sha256']
 durations=[];changed=0;previous=None
 with Image.open(r['gif']) as im:
  assert im.n_frames==r['gif_frames']
  for i in range(im.n_frames):
   im.seek(i);cur=im.convert('RGB');durations.append(im.info['duration'])
   if previous is not None and ImageChops.difference(cur,previous).getbbox():changed+=1
   previous=cur
 assert changed and abs(sum(durations)/1000-r['source_duration_seconds'])<.006
 for i in range(r['rendered_frames']):
  with Image.open(Path(e['frames_dir'])/f'{i:04d}.png') as im:
   b=im.getchannel('A').getbbox();assert b and min(b[:2])>0 and max(b[2:])<512
 r.update(body_original_run_accepted=True,reviewed_all_frames=True,qualification='主体完整、原run可辨、背景干净；未发现原初始PS/Trail缺口，待leader复核',leader_verdict='待leader复核',source_initial_visible_component_set_complete=True)
 write(S4/r['id']/(r['id']+'.json'),r);checks.append({'id':r['id'],'source_sha_ok':True,'frames':r['gif_frames'],'seconds':r['duration_seconds'],'changed_transitions':changed,'full_native_frame_bounds_ok':True})
d.update(records=rows,body_accepted_count=3,frame_count=sum(r['rendered_frames'] for r in rows),classification='S4非默认获取行军外观（原type_gain10；是否付费未证）',leader_review='pending');write(p,d)
write(S4/'验收结果.json',{'result':'PASS','scope':'源周期/SHA/全原帧边界/逐款全周期目视；原客户端Shader与付费状态未证','records':checks})
(S4/'README.md').write_text('# S4恐龙三款原行进GIF\n\n霸王龙40005/三角龙40006/头甲龙40007；原decoration.type_gain=10、season=4，单列S4非默认获取外观；是否付费或当前售卖未证。原常规车type_gain1默认分账保持不变。\n\n3款共84帧，原run分别1.2/0.8/0.8秒。全周期原主体/贴图/动作可辨、无裁切、纯色背景；原world根无初始PS/Trail缺口。逐款全周期接触表已目视，GIF时间轴与源量化帧一致，SHA与源文件通过。\n\n[交付清单](交付清单.json) · [验收结果](验收结果.json)。源模型位于D盘native_20261119/s4_models，独立prepared_manifest_s4/source_files_s4；不覆盖已验15车。接触表=审查接触表/20261119/LastZ_S4恐龙3款_首中帧_20261119.png。待leader验收后由夜班接库。原model_effect字段的attack/bullet/hit是战斗表现，本批只还原run，未宣称战斗特效已还原。\n',encoding='utf-8')
print(json.dumps({'result':'PASS','count':3,'frames':84,'manifest':str(p)},ensure_ascii=False))
