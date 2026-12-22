"""Read GIF logical background and every decoded corner; no output image edits."""
import argparse,json
from collections import Counter
from pathlib import Path
from PIL import Image,ImageSequence
ap=argparse.ArgumentParser();ap.add_argument('gif',type=Path);a=ap.parse_args()
with Image.open(a.gif) as im:
 info=im.info.copy();pal=im.getpalette();bg=info.get('background');records=[]
 for i,f in enumerate(ImageSequence.Iterator(im)):
  rgb=f.convert('RGB');records.append(dict(frame=i,corner=rgb.getpixel((0,0)),duration=f.info.get('duration',0),disposal=getattr(f,'disposal_method',None)))
 print(json.dumps(dict(file=str(a.gif),size=im.size,info=info,logical_background_RGB=pal[bg*3:bg*3+3] if pal and bg is not None else None,palette255=pal[765:768] if pal else None,corner_counts={str(k):v for k,v in Counter(tuple(r['corner']) for r in records).items()},first_mismatches=[r for r in records if tuple(r['corner'])!=(85,97,111)][:8]),default=str))
