"""Freeze visually reviewed standalone16122 replacement; no approval or publication implied."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW新增待核16122_2348');R=Path(__file__).resolve().parent.parent;F=D/'报审_16122_V28';assert not F.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now().astimezone().isoformat()
proof=rd(D/'准备回执.json');old=rd(Path(proof['old_record']));m=rd(D/'本机编码/local_manifest.json');m.update(qualified=True,self_visual_review='pass',self_visual_review_at=now,self_visual_review_note='已看0/110/219同机位同索引对照及GIF实际解码0/1.5/3/4.5秒：车顶/车身从暗黑块恢复乳白顶和红车身受光，金色宝箱与特效基本保持；未见过曝、色补或裁边。原小主体提示保留，不宣称原客户端环境完全复现。',has_dynamic=old['has_dynamic'],visual_warning=old.get('visual_warning'),same_ID_media_replacement_only=True,leader_verdict='pending',ready_for_gallery=False,new_A_B_C=[0,0,0])
F.mkdir()
for k in ['cover','detail','mp4','original_frames','comparison','cover_decoded']:
 src=Path(m[k]['path']);assert sha(src)==m[k]['sha256'];dest=F/src.name;shutil.copy2(src,dest);assert sha(dest)==m[k]['sha256'];m[k]['path']=str(dest)
(F/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');frozen_sha=sha(F/'manifest.json')
receipt=dict(at=now,id='16122',outside_original_closed154=True,source_job=m['source_job'],source_apk_sha256=m['source_apk_sha256'],frozen_manifest=str(F/'manifest.json'),frozen_manifest_sha256=frozen_sha,comparison=str(F/'old_new.png'),cover_decoded=str(F/'cover_decoded.png'),self_visual_review='pass',leader_approval='pending',ready_for_gallery=False,old_reference_is_lossy_MP4=True,old_original_PNG_recovered=False,old_154_reopened=False,new_A_B_C=[0,0,0])
(D/'报审回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
readme='''# Taxi Lord16122：V28新媒体自验待批（原154外单列）

同机位同索引对照与实际GIF已自验：车顶/车身恢复受光，宝箱金色特效基本保持，无曝光/补色处理；主体偏小提示保留。旧侧明确为“有损MP4解码参照”，未恢复旧PNG，不宣称旧逐组件时钟齐备。

[冻结清单](报审_16122_V28/manifest.json) · [旧新接触表](报审_16122_V28/old_new.png) · [实际封面解码](报审_16122_V28/cover_decoded.png)

- 220原帧/18.333333333332秒，原45/0/0、FOV10与preflight0；149PS/3Animator/1Director和原Timeline Loop/Playing保持。新Director逐帧误差<0.000001秒，旧新索引/时间/hold220对匹配；旧源未提供逐组件状态，不补造其时钟。
- 真实主光1、LightData/OcclusionProbe齐，冻结V28管线/90旧原生bundle不改；全区间边缘0、错误洋红0。
- 原8–14秒封面GIF6000ms、1,404,219字节；全区间GIF/MP4/原PNG ZIP在冻结目录。不新增外观、同ID替换候选，旧线上媒体保留。
- 原生job20261120-175110-742202，input verify匹配，工具卸载Success/viewer_present_after=false；本机编码、0远程encode。

原154按21:13保持收口，不将16122反灌原池。此次媒体批准0、网页未改；leader审核后夜班才能替换，新版不继承旧版批准。准备回执保留为历史，不再沿其“等10款”旧规则；本次按已核00:37统一夜间>=1尾单授权。
'''
(D/'README.md').write_text(readme,encoding='utf-8')
state_file=R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/状态.json';state=rd(state_file);extra=state['LW_additional_user_named_followup'];extra.update(status='V28同机位新媒体自验通过·待leader批准',self_visual_review_at=now,new_native_jobs=1,native_job=m['source_job'],new_render_completed=True,local_lighting_affected_visually_confirmed=True,wrong_color_proven=True,wrong_color_proof_scope='原离线宿主受光缺口导致车顶/车身变暗；不宣称原客户端环境复现',review_manifest=str(F/'manifest.json'),review_manifest_sha256=frozen_sha,ready_for_gallery=False,leader_approval='pending');state_file.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
