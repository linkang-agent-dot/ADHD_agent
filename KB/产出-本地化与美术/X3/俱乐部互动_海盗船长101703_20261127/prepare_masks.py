from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;O=R/'mask_draft';O.mkdir(exist_ok=True)
shapes={'101703':{'body':[(420,370),(662,370),(672,700),(418,700)],'head':(452,192,612,355),'hands':[[(318,248),(382,248),(388,428),(318,428)],[(758,492),(888,492),(888,562),(758,562)]]}}  # 101703 锚点坐标(1080x1440)：头=脸+帽、身=肩到腰、手=左持杯手+右伸出手
report=[]
for sid,q in shapes.items():
 rgba=Image.open(R/'references'/f'{sid}_idle_anchor_rgba.png');a=np.array(rgba)[:,:,3];mask=Image.new('RGB',rgba.size);d=ImageDraw.Draw(mask);d.polygon(q['body'],fill=(0,255,0))
 for h in q['hands']:d.polygon(h,fill=(0,0,255))
 d.ellipse(q['head'],fill=(255,0,0));m=np.array(mask);m[a<32]=0;mask=Image.fromarray(m);mask.save(O/f'{sid}_mask_draft.png')
 bg=Image.new('RGBA',rgba.size,'#d9d3c6');bg.alpha_composite(rgba);layer=np.zeros((*a.shape,4),np.uint8);occupied=np.any(m>0,axis=2);layer[:,:,:3]=m;layer[:,:,3]=occupied.astype(np.uint8)*110;bg.alpha_composite(Image.fromarray(layer));bg.convert('RGB').save(O/f'{sid}_mask_overlay.jpg',quality=90)
 label=np.where(m[:,:,0]>0,64,np.where(m[:,:,2]>0,255,np.where(m[:,:,1]>0,128,0))).astype(np.uint8)
 report.append({'skin':sid,'source':'own official fullbody deterministic anchor','draft_only':True,'format':'RGB source zones red=head green=body blue=hand black=ignore; Unity imports R8 64/128/255/0','pixels':{str(v):int((label==v).sum()) for v in [0,64,128,255]},'outside_own_alpha_nonzero':int(((label>0)&(a<32)).sum()),'original_pixels_changed':False,'final_gate':'待idle样片和动作布局获批后按最终视频首帧复核热区，当前不落仓'})
(R/'mask_draft_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
