from pathlib import Path
from PIL import Image
import hashlib,json,numpy as np
P=Path(__file__).parent
S=P.parent/'img_heros_card_skin_title_supreme_adina_v2-1.png'
T=P/'img_heros_card_skin_title_supreme_adina_v2-2.png'
im=Image.open(S).convert('RGBA')
info={'source':str(S),'sha256':hashlib.sha256(S.read_bytes()).hexdigest(),'size':list(im.size),'alpha_bbox':im.getchannel('A').getbbox(),'center_patch_xyxy':[83,28,115,44],'center_mean_rgb':np.asarray(im)[28:44,83:115,:3].mean(axis=(0,1)).tolist()}
(P/'input_measurements.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
inspection={'references':[str(P.parent/'README.md'),str(S),str(P.parent/'measurements_v2.json')],
 'targets':[str(T)],'nodes':[{'path':str(S),'parent_chain':['候选美术文件，尚未进入客户端','198x72 RGBA画布'],
 'layout_owner':'源PNG既有像素布局；本轮不改布局或绑定',
 'layout':{'size':list(im.size),'alpha_bbox':info['alpha_bbox'],'intended_runtime_slot':[160,64],'approved_text_bbox':[57,19,113,46],'approved_panel_bbox_runtime':[35,13,126,50]},
 'binding_review':'现役UIHeroTemplate Root/SkinMark和UIHeroSkinTemplate Mark共用160x64槽，源码不变；这里只做候选内面板改色。布局据本案已验测量及leader13:55确认，尚未落库/实机。'}]}
(P/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
m=json.loads((P/'gui-evidence.json').read_text(encoding='utf-8-sig'))
m['inspection']=str(P/'inspection.json')
m['build']={'status':'not_applicable','reason':'仅PNG候选改色，未修改代码/布局，无编译；实机待leader验收与共享Unity授权。'}
m['scope_note']='离线美术候选；本轮未落客户端，不以离线图冒称Unity实机验收。'
(P/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(info,ensure_ascii=False))
