"""Validate visible content bounds after geometry-based framing; never drive another crop."""
import json,hashlib
from pathlib import Path
from PIL import Image,ImageChops
p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\blender')
for folder in [p/'WorldTroopSkin_Dva02',p/'WorldTroopSkin_Jingche']:
 boxes=[];evidence=json.loads((folder/'playback_evidence.json').read_text(encoding='utf-8'))
 for f in [folder/'frames'/f'{i:04}.png' for i in range(1,evidence['frames']+1)]:
  im=Image.open(f).convert('RGB');bg=Image.new('RGB',im.size,im.getpixel((0,0)));diff=ImageChops.difference(im,bg);mask=diff.convert('L').point(lambda v:255 if v>18 else 0);box=mask.getbbox()
  if box:boxes.append(box)
 box=[min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)]
 report={'role':'validation only; not an input to camera framing','bbox':box,'canvas':[512,512],'source_frames':evidence['frames'],'source_files_sha256':evidence['source_files_sha256'],'content_inside_canvas':min(box[0],box[1],512-box[2],512-box[3])>=16}
 assert report['content_inside_canvas'],(folder.name,box)
 (folder/'pivot_fixed_visible_framing.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(folder.name,box)
