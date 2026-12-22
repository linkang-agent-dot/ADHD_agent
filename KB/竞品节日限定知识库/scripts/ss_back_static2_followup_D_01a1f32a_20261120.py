"""Preserve original Sprite references and explain why time-driven inactive Shader alone does not close a visible-motion verdict."""
from pathlib import Path
from datetime import datetime
import json,sys,hashlib
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
from PIL import Image,ImageDraw,ImageFont
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/静态候选2原源');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/官方DLC_0554/logical/G')
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=D/'原节点材质与Shader.json';audit=rd(source);rows=[];sheet=Image.new('RGB',(960,560),'#eeeeee');font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
np=U/'202105.unity3d';env=UnityPy.load(str(np));no=next(o for o in env.objects if o.path_id==-7344666625159289287);nt=no.read();image=nt.image.convert('RGBA');extrema=image.getextrema();assert extrema==((0,0),(0,0),(0,0),(255,255))
noise=dict(source_bundle=str(np),source_bundle_sha256=sha(np),path_id=str(no.path_id),name=nt.m_Name,texture_format=no.read_typetree()['m_TextureFormat'],decoded_dimensions=image.size,decoded_RGBA_extrema=extrema,decoded_RGBA_sha256=hashlib.sha256(image.tobytes()).hexdigest(),original_image_bytes_sha256=hashlib.sha256(nt.get_image_data()).hexdigest(),decoded_alpha_constant=255,scope='UnityPy decoded original texture; not independently established as complete original GPU sampling or runtime material binding')
glsl=D/'CityBuildingLight原编译/platform9_segment0_glsl1.glsl';text=glsl.read_text(encoding='utf-8');assert '_Time.y + (-_NightBeginTime)' in text and 'texture(_Noise, u_xlat1.xx).w' in text
for i,r in enumerate(audit['records']):
 body=next(a for a in r['renderers'] if a['active']);night=next(a for a in r['renderers'] if not a['active']);assert night['sprite'] is None and len(r['scripts'])==1 and r['scripts'][0]['active'] is False
 sprite=body['sprite'];p=Path(sprite['bundle']);assert sha(p)==audit['used_original_bundles_sha256'][str(p)];se=UnityPy.load(str(p));o=next(o for o in se.objects if o.path_id==int(sprite['path_id']));original=o.read().image.convert('RGBA');out=D/(r['id']+'_原Sprite参考_未合格.png');original.save(out)
 with Image.open(out) as saved:assert saved.convert('RGBA').tobytes()==original.tobytes()
 show=original.copy();show.thumbnail((450,480));sheet.paste(show,(i*480+(480-show.width)//2,45+(480-show.height)//2),show);ImageDraw.Draw(sheet).text((i*480+10,10),r['id']+' '+r['name']+' | 原Sprite参考',font=font,fill='black')
 saved=dict(path=str(out),sha256=sha(out),dimensions=original.size,original_RGBA_pixels_sha256=hashlib.sha256(original.tobytes()).hexdigest(),source_original_sprite=sprite,source_original_bundle_sha256=sha(p),no_repainting=True,no_resampling_of_delivered_reference=True)
 rows.append(dict(id=r['id'],name=r['name'],has_dynamic=None,dynamic_verdict='未确定',evidence='原根10节点、2 SpriteRenderer、0 PS/Animator/Animation；主体启用且原SpriteUber无时间采样；夜间节点原禁用、Sprite为空。原CityBuildingLight有Time驱动Noise采样，但原材质Noise解码alpha恒255；可见动态与夜间运行时绑定未证，不能仅凭Shader带Time判有动态，也不能穷尽后直接判静态。',source_original_prefab=r['root_source'],source_original_prefab_sha256=r['root_source_sha256'],native_default_shape_asserted=False,night_node_original_active=False,night_sprite_original_null=True,night_script=r['scripts'][0],shader_time_glsl=str(glsl),shader_time_glsl_sha256=sha(glsl),noise_original=noise,original_sprite_reference=saved,qualified=False,ready_for_gallery=False,new_A_B_C=[0,0,0],next_step='追原世界夜间切换实际SpriteName加载/原噪声材质绑定；不强开原节点，不改材质，不计静态成品。'))
contact=D/'两原Sprite参考_动态未定.png';sheet.save(contact);report=dict(at=datetime.now().astimezone().isoformat(),source_audit=str(source),source_audit_sha256=sha(source),records=rows,reference_contact=str(contact),reference_contact_sha256=sha(contact),media_qualified=0,new_A_B_C=[0,0,0],AWM_jobs=0,source_original_resources_changed=False)
(D/'原动态未定补证.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(dict(evidence=str(D/'原动态未定补证.json'),reference_contact=str(contact),qualified=0),ensure_ascii=False))
