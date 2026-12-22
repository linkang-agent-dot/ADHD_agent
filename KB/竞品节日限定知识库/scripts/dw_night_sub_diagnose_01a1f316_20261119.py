import json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(r'D:\gamelab_cache\dw_night_01a1f316_20261119')
d=json.loads((D/'remaining_meshes_prepared.json').read_text(encoding='utf-8'))
root=next(r for r in d['roots'] if r['model']=='WorldTroopSkin_DiaoYuQianShuiTing')
for n in root['nodes']:
 for key in n['materials']:
  m=d['materials'][key];print(json.dumps({'node':n['name'],'key':key,'floats':m['data']['m_SavedProperties']['m_Floats'],'colors':m['data']['m_SavedProperties']['m_Colors'],'textures':m['textures'],'vertex_colors_sample':d['meshes'][n['mesh_key']]['colors'][:6]},ensure_ascii=False))
  sheet=Image.new('RGB',(256*len(m['textures']),290),(40,40,40));draw=ImageDraw.Draw(sheet)
  for i,(prop,t) in enumerate(m['textures'].items()):
   im=Image.open(t['path']).convert('RGBA');bg=Image.new('RGBA',im.size,(40,40,40,255));bg.alpha_composite(im);sheet.paste(bg.convert('RGB').resize((256,256)),(i*256,0));draw.text((i*256+5,260),prop,fill='white');print(prop,im.size,im.getextrema())
  sheet.save(D/'sub_original_textures.png')
