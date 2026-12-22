"""Record actual mixed4 GIF review; covers are separate takes and old full details stay authoritative."""
import json
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';p=D/'第七批新增4_实际GIF自验.json';assert not p.exists()
rows=[]
for sid,batch,note,warning in [
 ('29201595','own_fx1595_cover3_r11_oxf','夏日岛屿城体、树木、基座和原金色扫光完整可辨，背景干净。原45.3667秒完整区间，保原FX未初始化管理器自动LOD分支，不宣称地图画质等价。',[]),
 ('29201363','own_zero1363_palettefixed','近景实际GIF四时点已看：白紫塔体、基座及原环绕旋风完整可辨。背景调色板修复与原灰底一致。封面为另次6秒原速近景，详情保原60秒宽景，详情主体偏小。',['详情主体偏小·待重取景']),
 ('29201368','own_zero5b_r10_r52_retry','近景实际GIF四时点已看：火焰塔、红岩基座、顶部火焰和侧面环绕光完整可辨。封面为另次6秒原速近景，详情保原36.1333秒宽景，详情主体偏小。',['详情主体偏小·待重取景']),
 ('29201378','own_zero5b_r10_r52_retry','近景实际GIF四时点已看：金色岩石堡垒、基座、飘散光点和扫光完整可辨。封面为另次6秒原速近景，详情保原60秒宽景，详情主体偏小。',['详情主体偏小·待重取景'])]:
 r=dict(id=sid,batch=batch,visual_note=note,contact_note='原完整区间' if sid=='29201595' else '另次近封面·详情偏小',warnings=warning)
 if sid!='29201595':r['cover_override_batch']='own_fx1595_cover3_r11_oxf'
 rows.append(r)
p.write_text(json.dumps(dict(reviewed_at=datetime.now().astimezone().isoformat(),visual_review='passed',accepted=rows,leader_approval='pending',ready_for_gallery=False),ensure_ascii=False,indent=2),encoding='utf-8');print(p)
