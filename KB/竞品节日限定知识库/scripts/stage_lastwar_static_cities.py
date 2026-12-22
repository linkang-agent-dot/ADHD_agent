"""Copy original isometric world-plane textures; no Blender required for 2D originals."""
import json,hashlib,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119/static_cities')
OUT=ART/'交付暂存/A主城_20261119/LastWar雪地主城_原静图';OUT.mkdir(exist_ok=True)
sheet=Image.new('RGB',(1400,1060),(35,43,54));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',24);rows=[]
for i,skin in enumerate(['17001','17002']):
    d=json.loads((BASE/skin/'source.json').read_text(encoding='utf-8'));r=d['record'];part=d['parts'][0]
    assert len(part['vertices'])==4 and len(part['triangles'])==2 and set(tuple(v) for v in part['uv'])=={(0,0),(0,1),(1,1),(1,0)}
    src=Path(part['texture']);target=OUT/(skin+'_'+r['name']+'_原世界静图.png');shutil.copyfile(src,target)
    im=Image.open(src).convert('RGBA');composite=Image.new('RGBA',im.size,(35,43,54,255));composite.alpha_composite(im);composite.convert('RGB').save(OUT/(skin+'_深底复核.png'))
    x=i*700;draw.text((x+18,15),skin+' '+r['name'],font=font,fill='white')
    for j,bg in enumerate([(35,43,54,255),(242,242,236,255)]):
        view=Image.new('RGBA',im.size,bg);view.alpha_composite(im);view.thumbnail((670,445),Image.Resampling.LANCZOS);sheet.paste(view.convert('RGB'),(x+15+(670-view.width)//2,65+j*490))
    row={'key':r['key'],'game':'Last War','id':skin,'name':r['name'],'has_dynamic':'否','dynamic_evidence':{'original_prefab':r,'original_material_shader':d['static_shader_proof'],
        'reason':'原精确world根只有Transform/MeshFilter/MeshRenderer；无MonoBehaviour/粒子/Animator/Timeline/Spine。绑定BuildingShadow原GLES4程序无时间采样，GPUSkin=0，动画纹理尺寸全0；原静态四顶点整UV预渲染贴图。'},
        'source_path':r['source']['path'],'source_sha256':r['source']['sha256'],'original_texture_path_id':part['texture_path_id'],
        'image':str(target),'image_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'original_texture_unchanged':target.read_bytes()==src.read_bytes(),
        'qualified':False,'review_status':'待本窗口深浅底目视复核，之后报leader','gap':'原纹理预览；不冒称原客户端实拍或完整运行光照。'}
    (OUT/(skin+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8');rows.append(row)
contact=ART/'审查接触表/20261119/A主城_01a1f32a/LastWar雪地_2款_深浅底.png';sheet.save(contact)
(OUT/'manifest.json').write_text(json.dumps({'records':rows,'contact_sheet':str(contact),'new_media':2,'published':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(OUT),'contact':str(contact),'count':len(rows),'Blender_started':False},ensure_ascii=False))
