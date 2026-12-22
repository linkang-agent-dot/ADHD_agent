"""Read original mesh materials and shader programs for exact roots, with no runtime change."""
import json,sys,hashlib,re
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
from UnityPy.helpers import CompressionHelper
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');O=E/'脚本8';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));logical={r['catalog']['id']:r for r in read(O/'原逻辑依赖已解包.json')['records']};graphs=read(O/'十根原对象引用闭包.json')['records'];targets={'NexgenDragon/Exploration/Matcap Simple','NexgenDragon/GlobalPlanarShadow'};out=E/'原Shader诊断/MeshBlack_R5';assert not out.exists();out.mkdir(parents=True);reports=[]
for sid in ['29201564','29201387']:
 graph=next(r for r in graphs if r['id']==sid);env=UnityPy.Environment();env.load_files([logical[i]['path'] for i in graph['logical_bundle_ids']]);seen=set()
 for f in env.files.values():
  pass
 for obj in env.objects:
  if obj.type.name!='Shader':continue
  t=obj.read_typetree();name=t.get('m_ParsedForm',{}).get('m_Name')
  if name not in targets or name in seen:continue
  seen.add(name);base=out/(sid+'_'+name.rsplit('/',1)[-1]);base.mkdir();(base/'parsed.json').write_text(json.dumps(t['m_ParsedForm'],ensure_ascii=False,indent=2),encoding='utf-8');data=obj.read();blocks=[]
  for i,platform in enumerate(data.platforms):
   if platform!=9:continue
   offsets=data.offsets[i];sizes=data.compressedLengths[i];expanded=data.decompressedLengths[i]
   if isinstance(offsets,int):offsets=[offsets];sizes=[sizes];expanded=[expanded]
   for seg,(offset,size,expected) in enumerate(zip(offsets,sizes,expanded)):
    if not size:continue
    raw=CompressionHelper.decompress_lz4(bytes(data.compressedBlob)[offset:offset+size],expected)
    for n,m in enumerate(re.finditer(rb'[\x09\x0A\x0D\x20-\x7e]{100,}',raw)):
     if b'void main' not in m.group():continue
     p=base/f'seg{seg}_glsl{n}.glsl';p.write_bytes(m.group());blocks.append(str(p))
  reports.append({'id':sid,'shader':name,'cab':str(obj.assets_file.name),'path_id':str(obj.path_id),'programs':blocks,'parsed':str(base/'parsed.json')})
(out/'proof.json').write_text(json.dumps({'original_assets_changed':False,'records':reports},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'proof':str(out/'proof.json'),'records':[(r['id'],r['shader'],len(r['programs'])) for r in reports]},ensure_ascii=False))
