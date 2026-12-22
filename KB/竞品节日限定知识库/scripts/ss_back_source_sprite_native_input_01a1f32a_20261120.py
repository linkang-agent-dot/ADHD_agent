"""Read original Sprite images/tints/materials and color curves directly from an immutable native input."""
import argparse,json,sys,hashlib,re,faulthandler
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageStat,ImageDraw,ImageFont
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True);ap.add_argument('--id',required=True);a=ap.parse_args()
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');assert a.input.resolve().is_relative_to((E/'原生输入').resolve())
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
out=E/'原Sprite颜色诊断'/a.id/('原生输入直接审计_'+datetime.now().strftime('%H%M%S'));out.mkdir(parents=True)
trace=(out/'phase-stack.log').open('w',encoding='utf-8');faulthandler.dump_traceback_later(30,repeat=True,file=trace)
cfg=read(a.input/'requests'/(a.id+'-cycle.json'));root_entry=next(b for b in cfg['bundles'] if b['name']==cfg['rootBundle']);env=UnityPy.load(str(a.input/'original-bundles'/root_entry['file']));af=next(o.assets_file for o in env.objects);objects=af.objects
ab=next(o for o in objects.values() if o.type.name=='AssetBundle').read_typetree();root_pid=next(v['asset']['m_PathID'] for k,v in ab['m_Container'] if k==cfg['rootPath']);root=objects[root_pid]
print('ROOT_CONTAINER_OK '+str(root_pid),flush=True)
for i,b in enumerate(cfg['bundles']):
 if b['file']!=root_entry['file']:env.load_file(str(a.input/'original-bundles'/b['file']))
 print('LOAD '+str(i+1)+'/'+str(len(cfg['bundles']))+' '+b['file'],flush=True)
trs={i:o.read_typetree() for i,o in objects.items() if o.type.name=='Transform'};rt=next(i for i,t in trs.items() if t['m_GameObject']['m_PathID']==root.path_id);paths={}
def walk(pid,parent):
 t=trs[pid];gid=t['m_GameObject']['m_PathID'];name=objects[gid].read_typetree()['m_Name'];p=parent+'/'+name if parent else name;paths[gid]=p
 for c in t['m_Children']:assert c['m_FileID']==0;walk(c['m_PathID'],p)
walk(rt,'')
def resolve(obj,ref):
 if not ref['m_PathID']:return None
 f=obj.assets_file
 if ref['m_FileID']:f=env.get_cab(f.externals[ref['m_FileID']-1].path)
 assert f is not None;return f.objects[ref['m_PathID']]
records=[];materials={}
for obj in objects.values():
 if obj.type.name!='SpriteRenderer':continue
 t=obj.read_typetree();gid=t['m_GameObject']['m_PathID']
 if gid not in paths:continue
 sprite=resolve(obj,t['m_Sprite']);r=dict(renderer_path_id=str(obj.path_id),path=paths[gid],original_renderer_color=t['m_Color'],original_enabled=t['m_Enabled'],original_sprite_ref=t['m_Sprite'])
 if sprite:
  print('SPRITE '+str(obj.path_id)+' '+paths[gid],flush=True)
  data=sprite.read();im=data.image.convert('RGBA');name=data.m_Name;p=out/(str(obj.path_id)+'_'+re.sub(r'[^\w.\-]','_',name)[:100]+'.png');im.save(p);mask=im.getchannel('A').point(lambda x:255 if x>32 else 0);mean=ImageStat.Stat(im.convert('RGB'),mask).mean if mask.getbbox() else None
  r.update(sprite_name=name,original_image=str(p),image_sha256=sha(p),image_dimensions=list(im.size),opaque_rgb_mean=mean)
 for ref in t['m_Materials']:
  mat=resolve(obj,ref)
  if mat:
   k=str(mat.assets_file.name)+':'+str(mat.path_id)
   if k not in materials:
    mt=mat.read_typetree();shader=resolve(mat,mt['m_Shader']);materials[k]=dict(name=mt['m_Name'],tree=mt,shader_name=shader.read_typetree().get('m_ParsedForm',{}).get('m_Name') if shader else None)
 records.append(r)
identity=read(a.input/'input.json');graph=next(r for r in read(Path(identity['original_PPtr_closure']))['records'] if r['id']==a.id);clips=[]
for c in graph['original_clips']:
 obj=env.get_cab(c['cab']).objects[int(c['path_id'])];t=obj.read_typetree();curves=[v for v in t.get('m_FloatCurves',[]) if any(k in v.get('attribute','').lower() for k in ('color','tint','alpha'))]
 clips.append(dict(name=t['m_Name'],source_cab=c['cab'],path_id=c['path_id'],color_float_curves=curves,events=t.get('m_Events',[])))
proof=dict(id=a.id,native_input=str(a.input),input_sha256=sha(a.input/'input.json'),request_sha256=sha(a.input/'requests'/(a.id+'-cycle.json')),records=records,materials=materials,clips=clips,original_assets_changed=False,qualified_count_changed=False);(out/'原Sprite与颜色_证据.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
sheet=Image.new('RGB',(1000,((len(records)+3)//4)*245),'#eeeeee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',13)
for i,r in enumerate(records):
 x=(i%4)*250;y=(i//4)*245;draw.text((x+4,y+3),r.get('sprite_name','<null>')[:27],font=font,fill='black')
 if r.get('original_image'):
  with Image.open(r['original_image']) as image:im=image.copy();im.thumbnail((240,210));sheet.paste(im,(x+(250-im.width)//2,y+27),im)
p=out/'原Sprite接触表.png';sheet.save(p)
faulthandler.cancel_dump_traceback_later();trace.close()
print(json.dumps(dict(proof=str(out/'原Sprite与颜色_证据.json'),contact=str(p),sprites=[dict(path=r['path'],sprite=r.get('sprite_name'),tint=r['original_renderer_color'],rgb=r.get('opaque_rgb_mean')) for r in records],material_colors=[dict(name=m['name'],shader=m['shader_name'],colors=m['tree'].get('m_SavedProperties',{}).get('m_Colors')) for m in materials.values()],clip_color_curve_counts=[dict(name=c['name'],count=len(c['color_float_curves'])) for c in clips]),ensure_ascii=False)[:10000])
