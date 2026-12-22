"""Explicit actual-GIF ten-root acceptance selection; black alien/offset shadow remain excluded."""
import json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';scope=json.loads((D/'范围与进度.json').read_text(encoding='utf-8-sig'));ordinal={r['id']:r['ordinal'] for r in scope['records']};rows=[]
def add(sid,batch,note,warnings=None,**extra):rows.append(dict(id=sid,batch=batch,visual_note=note,contact_note=note,warnings=warnings or [],**extra))
add('29200992','006','主体完整可辨、原光效可见；原生宽景偏小。',['主体偏小·待重取景'])
add('29200993','own_sorting2_r4','驯鹿与圣诞主城完整，原光效/烟花可见；背景干净。')
add('29200994','own_sorting2_r4','圣诞戏法师与主城完整，原光效/烟花可见。')
add('29201063','own_nexgen4_r2','绿色主城与跃出效果完整可辨，背景干净；原空粒子材质槽保留。')
add('29201145','own_nexgen6_r3','冰蓝主城完整清楚、原光效可见，背景干净。')
add('29201147','own_nexgen6_r3','螯足形主体与蓝色底座可辨、完整；主体仍偏小。',['主体偏小·待重取景'])
add('29201188','own_nexgen6_r3','冰火堡垒与原光束/火焰完整可辨；原父子激活保留。',['主体偏小·待重取景'])
add('29201265','own_nexgen7_r1','审判雕像与原剑摆动完整可辨，背景干净。')
add('29201454','own_nexgen4_r2','近景金色主体完整清楚；另次6秒封面，原121秒详情保留。',['详情宽景主体偏小·待重取景'],cover_override_batch='own_r3_retry1564_cover1454')
add('29201516','006','紫色城堡与上方原动态实体完整可辨，宽景偏小。',['主体偏小·待重取景'])
rows.sort(key=lambda r:ordinal[r['id']]);p=D/'自验选择_当前91第三批10_1152.json';assert not p.exists();note={'reviewed_at':datetime.now().astimezone().isoformat(),'visual_review':'passed','accepted':rows,'rejected_visual_ids':{'29201387':'主体与分离黑影的原源布局/材质语义未核清，保持待核，不计。','29201564':'外星人主体黑色剪影，尚未核原Sprite/原片段颜色，保持待核，不计。'},'review_evidence':['E:/CompetitorRender/SSBack_01a1f32a_20261120/导出作业/20261120-032546-f8b16a/out/cover_decoded_contact.png','E:/CompetitorRender/SSBack_01a1f32a_20261120/导出作业/20261120-033647-87654d/out/cover_decoded_contact.png','E:/CompetitorRender/SSBack_01a1f32a_20261120/导出作业/20261120-034228-194a0c/out/cover_decoded_contact.png','E:/CompetitorRender/SSBack_01a1f32a_20261120/自验接触表/候补1516_0992_1265_1144.png','E:/CompetitorRender/SSBack_01a1f32a_20261120/导出作业/20261120-025142-1a203f/out/cover_decoded_contact.png'],'scope':'Current91; delegated20 excluded. Three R3 roots recovered complete before whole-job timeout, source failure preserved.1454 separate cover6s plus original121s full details, no six-second full-cycle claim.','ready_for_gallery':False};p.write_text(json.dumps(note,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'review':str(p),'ids':[r['id'] for r in rows]},ensure_ascii=False))
