"""Color-only variants of existing native atomic modules; no scene/fish tint."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageOps
ROOT=Path(__file__).parent
def load_palette():return json.loads((ROOT/'quality-palette.json').read_text(encoding='utf-8'))
def colorize(im,q):
    c=load_palette()[str(q)]
    luminance=ImageOps.grayscale(im)
    toned=ImageOps.colorize(luminance,c['dark'],c['label']).convert('RGBA')
    toned.putalpha(im.getchannel('A'));return toned
def tint_frame(frame,q):
    if q==3:return frame.copy()  # Native gold already represents epic fish.
    # Retain the approved parchment centre and all carved ornament geometry.
    mask=Image.new('L',frame.size,255);ImageDraw.Draw(mask).rectangle((48,55,272,377),fill=0)
    return Image.composite(colorize(frame,q),frame,mask)
