"""Shared physical units, local paths and figure typography. No server or GPU needed."""
from pathlib import Path
from functools import lru_cache
import hashlib
import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("REPRO_ROOT", "E:/x3-artifacts/llm-3d-code-modeling"))
REF = ROOT / "refs"
OLD = ROOT / 'repro'
OUT = ROOT / 'round4' / 'repro'
CACHE = OUT / 'evidence'
WORK = OUT.parent / 'work'
# No import-time filesystem activity. Verification disables all disk JIT caches.
JIT_CACHE = os.environ.get('R4_COMPILE_CACHE') == '1'
if JIT_CACHE:
    os.environ['NUMBA_CACHE_DIR'] = str(WORK / 'numba')
SIDES = ("front", "left", "right", "back")
VIEWS = tuple(f"{zone}_{side}" for zone in ("head","body") for side in SIDES)
ANGLES = dict(front=0, left=90, right=-90, back=180)   # camera azimuth, degrees about +Y
# Nose landmarks from ref2, independent of model vertices. The portrait frame is ear-centered.
# Body portraits use an ankle-centered frame, 18 mm posterior to the head frame.
HEAD_Z_MM = ((1017-955)+(1414-1351))*.5/(794/1680) - ((940-783)+(1584-1427))*.5/(354/256.7)
CHN = dict(front="正面", left="角色左侧", right="角色右侧", back="背面")
# Canonical frame in mm. Projection uses pixel centers at integer coordinates.
def frame(key):
    head = key.startswith("head")
    side = key.split("_")[1] in ("left", "right")
    return (380, 360, 22, 2.0) if head else (668 if side else 1512, 1760, 40, .75)

def read_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def write_json(p, data, compact=False):
    Path(p).write_text(json.dumps(data, ensure_ascii=False, allow_nan=False,
                        indent=None if compact else 2, separators=(",",":") if compact else None)
                        + "\n", encoding="utf-8")

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def rgb(c):
    return ImageColor.getrgb(c) if isinstance(c, str) else c

INK = "#182839"
MUTED = "#506575"
TEAL = "#087B76"
DULL = "#C8D4DC"
BG = "#ECF0F5"
PAPER = "#FFFFFF"
RED = "#BA4245"
MASK_COLORS = ["#EBEFF3","#66D6AD","#BC4646","#394A80","#243141","#F7BA81"]
DIFF_COLORS = ["#F4F6F8","#8493A5","#E53F51","#00AECF"]

@lru_cache(None)
def font(sz, kind="m"):
    files = {
        "m":["msyh.ttc","Deng.ttf","DejaVuSans.ttf"],
        "b":["msyhbd.ttc","Dengb.ttf","DejaVuSans-Bold.ttf"],
        "n":["consolab.ttf","DejaVuSansMono-Bold.ttf"],
        "l":["segoeui.ttf","DejaVuSans.ttf"],
        "h":["seguisb.ttf","DejaVuSans-Bold.ttf"]}
    for name in files[kind]:
        try:
            return ImageFont.truetype(name,sz)
        except OSError:
            pass
    raise OSError("Install Microsoft YaHei or a CJK font for plate labels")

def label(im,x,y,s,size=22,color=INK,kind="m",anchor="lm"):
    ImageDraw.Draw(im).text((round(x),round(y)),str(s),font=font(size,kind),fill=color,anchor=anchor)

def line(im,coords,fill=DULL,width=2):
    ImageDraw.Draw(im).line(coords,fill=fill,width=width)

def plate(size,number,title,metric="",accent=TEAL):
    w,h=size
    im=Image.new("RGB",size,PAPER)
    line(im,(44,31,44,79),accent,8)
    label(im,70,55,number,44,INK,"n")
    label(im,158,53,title,36,INK,"b")
    label(im,w-44,55,metric,23,MUTED,"m","rm")
    line(im,(40,106,w-40,106))
    return im

def footer(im,left,right=""):
    w,h=im.size
    line(im,(40,h-76,w-40,h-76))
    label(im,42,h-40,left,20,MUTED)
    label(im,w-42,h-40,right,20,TEAL,"b","rm")

def place(im,pic,x,y,w,h,fit=True):
    if isinstance(pic,np.ndarray):
        pic=Image.fromarray(pic)
    if fit:
        r=min(w/pic.width,h/pic.height)
        tw,th=round(pic.width*r),round(pic.height*r)
        x+=(w-tw)/2
        y+=(h-th)/2
    else:
        tw,th=round(w),round(h)
    pic=pic.resize((int(tw),int(th)),Image.Resampling.LANCZOS)
    im.paste(pic,(round(x),round(y)))

def swatch(im,x,y,c,s,width=24):
    ImageDraw.Draw(im).rounded_rectangle((x,y-9,x+width,y+9),3,fill=c)
    label(im,x+width+10,y,s,19,MUTED,"b")

def mask_rgb(mask, colors=MASK_COLORS):
    return np.array([rgb(c) for c in colors],np.uint8)[mask]

def resize_pixels(a, shape):
    import cv2
    return cv2.resize(a, (shape[1],shape[0]),interpolation=cv2.INTER_NEAREST_EXACT)
