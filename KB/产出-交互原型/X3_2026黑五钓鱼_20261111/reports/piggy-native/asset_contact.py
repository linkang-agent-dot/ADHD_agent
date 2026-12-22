from pathlib import Path
from PIL import Image,ImageDraw
import json,subprocess,re,hashlib
R=Path(__file__).parent;mapping=json.loads((R/'guid-map.json').read_text(encoding='utf-8'));rows=[];tiles=[];fontroot=Path('C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf')
for g,path in mapping.items():
 p=Path(path)
 if p.suffix.lower()!='.png':continue
 im=Image.open(p).convert('RGBA');rel=p.relative_to('C:/x3-project').as_posix();raw=subprocess.check_output(['git','-C','C:/x3-project','show','f6c7136e730eebc837eb6152f41d4e798a064cd2:'+rel]);sha=hashlib.sha256(p.read_bytes()).hexdigest();pointer=raw.startswith(b'version https://git-lfs');expected=re.search(rb'oid sha256:(\w+)',raw).group(1).decode() if pointer else hashlib.sha256(raw).hexdigest();rows.append({'guid':g,'path':path,'size':list(im.size),'sha256':sha,'frozen_match':sha==expected});tile=Image.new('RGB',(210,210),'#26313e');copy=im.copy();copy.thumbnail((190,155));tile.paste(copy,((210-copy.width)//2,12),copy);d=ImageDraw.Draw(tile);d.text((6,172),str(len(rows))+' '+p.name[:27],fill='white');d.text((6,190),str(im.size),fill='white');tiles.append(tile)
c=Image.new('RGB',(210*5,210*((len(tiles)+4)//5)),'#15202b')
for i,t in enumerate(tiles):c.paste(t,((i%5)*210,(i//5)*210))
c.save(R/'native-sprites-contact.jpg',quality=92);(R/'native-sprites.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print('Native sprite sources',len(rows),'frozen matches',sum(x['frozen_match'] for x in rows))
