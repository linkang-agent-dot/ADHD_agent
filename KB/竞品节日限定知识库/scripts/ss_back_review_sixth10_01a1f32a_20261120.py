"""Record review of existing actual GIFs; staged future covers are not claimed."""
import json
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');rows=[]
def add(sid,batch,note,contact,warnings=None,proof=None):
 r=dict(id=sid,batch=batch,visual_note=note,contact_note=contact,warnings=warnings or [])
 if proof:r['source_sprite_audit']=str(proof)
 rows.append(r)
add('29201135','own_zero1135_tight6','实际新GIF四时点已看：完整演出主体及城体基座可辨、火焰与原动作可见。封面取原97–168帧，保留全部前景，尺度提高3.6786倍；完整41.7秒详情沿用本次原帧，仍小且封面原像素偏低，保留提示。','原紧6秒·详情主体偏小',['详情主体偏小·待重取景','封面原帧分辨率偏低'])
add('29201279','own_zero5a_r10','实际GIF已看：雪坡底座、红门、上方飞车及原光效完整。白色底座已与原Sprite雪坡核对，无凭名称改色或补材质。原30秒区间保留，主体偏小但可辨。','原雪坡已核·主体偏小',['主体偏小·待重取景'],E/'原Sprite颜色诊断/29201279/原生输入直接审计_162841/原Sprite与颜色_证据.json')
add('29201283','own_zero5a_r10','实际GIF已看：红紫水晶城堡、基座、变换及光效可认。原Sprite本身红/紫、原renderer/material tint白、引用clip无色曲线；未根据冰晶名称推断蓝色。','原红紫Sprite已核',proof=E/'原Sprite颜色诊断/29201283/原生输入直接审计_161831/原Sprite与颜色_证据.json')
add('29201335','own_zero5a_r10','实际GIF已看：城堡/基座、吸血鬼与化蝠动作、烟雾及蓝光完整，背景干净。R10全区间重取景可辨，未改原动作、材质或默认状态。','城堡化蝠·主体可辨')
add('29201338','own_zero5b_r10_r52_retry','实际GIF已看：紫色石堡与上方龙/石像完整，原紫光、烟流变化可见，固定机位无越边，背景干净。','紫堡与龙完整')
add('29201517','own_zero5b_r10_r52_retry','实际GIF已看：下方红色城体与上方紫色飞行/能量体都在画面内，原光束与爆点可见。保留分离布局，城体偏小但可认。','原分离布局·城体偏小',['主体偏小·待重取景'])
add('29201038','own_event4_r11','实际原封面四时点已看：金色天宫/龙城主体及原金光完整、可辨，主体偏小。原receiver/Mecanim默认构造及Update/LateUpdate实际运行，无GameSkill或手动Play；新紧窗仅备输入未执行，不宣称已替换。','原事件默认·主体偏小',['主体偏小·待重取景'])
add('29201247','own_event4_r11','实际原封面四时点已看：青绿城体与骷髅/幽魂造型及原飞散特效完整、可辨，偏小。只恢复原事件组件无技能默认分支；未来紧窗未交付。','原事件默认·主体偏小',['主体偏小·待重取景'])
add('29201455','own_event4_r11','实际原封面四时点已看：橙色王庭主体与原火光/烟雾完整、可辨，偏小。原60秒录制完成，首次tar取回300秒超时，原失败回收目录720帧已核全并编码；原receipt captured=false保留，不伪造整根传输成功。','原全帧回收·主体偏小',['主体偏小·待重取景'])
add('29201658','own_event4_r11','实际原封面四时点已看：紫色王庭与原青色闪光相位完整；多数相位城体可认、偏小。原默认事件分支，未注入技能、改速或造动作；紧窗仍未执行。','原事件默认·主体偏小',['主体偏小·待重取景'])
assert len(rows)==len({r['id'] for r in rows})==10
p=D/'第六批10_实际GIF自验.json';assert not p.exists();p.write_text(json.dumps(dict(reviewed_at=datetime.now().astimezone().isoformat(),visual_review='passed',accepted=rows,leader_approval='pending',ready_for_gallery=False,scope='Existing actual decoded GIFs only. Small subjects are identifiable and explicitly warned; leader may request retakes. Future event tight-cover input is not submitted because disk guard failed and is not part of this review.'),ensure_ascii=False,indent=2),encoding='utf-8');print(p)
