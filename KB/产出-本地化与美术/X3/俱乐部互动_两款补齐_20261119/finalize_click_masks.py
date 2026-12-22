"""Own-skin click masks: apply the same fixed affine as the real idle, never copy another skin's zones."""
import json,cv2,hashlib,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;PAY=R/'payload/client/Assets/Res/UI/Spirits/Club/images/mask';PAY.mkdir(parents=True,exist_ok=True);O=R/'mask_final_qa';O.mkdir(exist_ok=True);manifest=[]
for r in json.loads((R/'production_manifest.json').read_text(encoding='utf-8')):
 if r['action']!='idle':continue
 sid=r['skin'];hero='1036' if sid=='103603' else '1017';M=np.array(r['fixed_affine'],np.float32);draft=Image.open(R/'mask_draft'/f'{sid}_mask_draft.png').convert('RGB');arr=cv2.resize(np.array(draft),(810,1080),interpolation=cv2.INTER_NEAREST);arr=cv2.warpAffine(arr,M,(810,1080),flags=cv2.INTER_NEAREST,borderValue=(0,0,0));cap=cv2.VideoCapture(r['path']);ok,bgr=cap.read();cap.release();assert ok;rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);A=rgb[:,810:,0];arr[A<=32]=0;full=cv2.resize(arr,(896,1200),interpolation=cv2.INTER_NEAREST);support=cv2.resize(A,(896,1200),interpolation=cv2.INTER_NEAREST);full[support<=32]=0;path=PAY/f'RoleF{hero}_{sid}_mask.png';Image.fromarray(full).save(path)
 labels=np.where(full[:,:,0]>32,64,np.where(full[:,:,2]>32,255,np.where(full[:,:,1]>32,128,0))).astype(np.uint8);counts={str(v):int((labels==v).sum()) for v in [0,64,128,255]};assert all(counts[str(v)]>100 for v in [64,128,255]);back=cv2.resize(full,(810,1080),interpolation=cv2.INTER_NEAREST);outside=int((np.any(full>0,axis=2)&(support<=32)).sum());assert outside==0
 # Same source RGB -> majority class -> R8 as CustomizeAssetPostprocessor.Texture.cs. No alpha-instead-of-zone confusion.
 th=512;tw=round(896*512/1200);imported=np.zeros((th,tw),np.uint8)
 for y in range(th):
  sy0=y*1200//th;sy1=max(sy0+1,(y+1)*1200//th)
  for x in range(tw):
   sx0=x*896//tw;sx1=max(sx0+1,(x+1)*896//tw);block=labels[sy0:sy1,sx0:sx1];h=int((block==64).sum());b=int((block==128).sum());hand=int((block==255).sum());imported[y,x]=0 if h+b+hand==0 else 255 if hand>=h and hand>=b else 64 if h>=b else 128
 points=[]
 for v in [64,128,255]:
  dist=cv2.distanceTransform((imported==v).astype(np.uint8),cv2.DIST_L2,3);y,x=np.unravel_index(dist.argmax(),dist.shape);assert imported[y,x]==v;points.append({'part_value':v,'source_pixel':[int(x),int(y)],'uv_unity_bottom_left':[round((x+.5)/tw,6),round(1-(y+.5)/th,6)],'sampled_value':int(imported[y,x])})
 Image.fromarray(imported).save(O/f'{sid}_simulated_import_R8.png');base=rgb[:,:810].astype(float);a=A.astype(float)/255;comp=np.clip(base*a[:,:,None]+np.array([185,154,120])*(1-a[:,:,None]),0,255).astype(np.uint8);overlay=comp.copy();sel=np.any(arr>0,axis=2);overlay[sel]=(comp[sel]*.58+arr[sel]*.42).astype(np.uint8);Image.fromarray(overlay).save(O/f'{sid}_mask_on_real_idle.png')
 old=Image.open(R/'reference_actions'/f'RoleF{hero}_{"103602" if sid=="103603" else "101704"}_mask.png').convert('RGB').resize((896,1200),Image.Resampling.NEAREST);old=np.array(old);diff=float(np.any(old!=full,axis=2).mean());assert diff>0.01
 manifest.append({'skin':sid,'path':str(path),'mode':'RGB semantic click mask; black=ignore red=head green=body blue=hand','size':[896,1200],'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'derived_from':'own official fullbody zones + actual own idle alpha + same fixed affine','idle_sha256':r['sha256'],'fixed_affine':M.tolist(),'zone_pixel_counts':counts,'outside_actual_idle_alpha_nonzero':outside,'diff_from_existing_other_skin_mask_fraction':diff,'r8_import_dimensions':[tw,th],'r8_sample_points':points,'validation':'all three zones survive majority downsample and runtime numeric ranges','overlay':str(O/f'{sid}_mask_on_real_idle.png')})
(R/'mask_final_validation.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([{k:v for k,v in x.items() if k in ['skin','outside_actual_idle_alpha_nonzero','diff_from_existing_other_skin_mask_fraction','r8_sample_points']} for x in manifest],ensure_ascii=False))

