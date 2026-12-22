from pathlib import Path
import json,sys
from PIL import Image,ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).parent
rows=json.loads((root.parent/'原生化排查_20261114/all-prefab-audit.json').read_text(encoding='utf-8-sig'))
for row in rows:
 if Path(row['path']).stem in ('UIActvGuildRegatta','UIActvGuildRegattaJoin','UIActvGuildRegattaFleetShop','UIActvGuildRegattaBoard','UIActvGuildRegattaRank'):
  for n in row['nodes']:
   if any(k in n['path'] for k in ('Bg','BG','Scene','Ticket','it100','it700','it102')):
    cs=[c for c in n['components'] if 'guid:' in c.get('m_Sprite','')]
    if cs:print(Path(row['path']).stem,n['path'],cs[0].get('current_sprite_path') or cs[0].get('sprite_path_hint'))
for row in rows:
 if Path(row['path']).stem in ('UIActvGuildRegatta','UIActvGuildRegattaJoin'):
  for n in row['nodes']:
   for c in n['components']:
    path=c.get('current_sprite_path') or c.get('sprite_path_hint') or ''
    if any(s in path for s in ('sea_plain','ticket_main','ticket_stub')):print('ART',n['path'],path,n['ap'],n['sd'])
pairs=json.loads((root/'image-provenance.json').read_text(encoding='utf-8'))
sheet=Image.new('RGB',(1080,1920),'#222222')
for i,key in enumerate(('V01','V05','V07','V09')):
 p=next(p for p in pairs if p['id']==key)
 im=Image.open(p['left']['image_path']).convert('RGB');im.thumbnail((540,960));sheet.paste(im,((i%2)*540,(i//2)*960))
sheet.save(root/'optimized-v1/source-details.jpg')
