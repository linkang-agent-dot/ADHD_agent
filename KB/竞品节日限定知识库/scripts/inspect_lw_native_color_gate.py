"""Diagnose exact-magenta versus zero-motion gate from owned original native frames."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image
ap=argparse.ArgumentParser();ap.add_argument('--native-dir',required=True,type=Path);ap.add_argument('--ids',required=True,nargs='+');a=ap.parse_args();rows=[]
for sid in a.ids:
    files=sorted((a.native_dir/sid/'cycle/frames').glob('*.png'));assert files
    first=np.asarray(Image.open(files[0]).convert('RGB'));worst=None;motion=0
    for p in files:
        rgb=np.asarray(Image.open(p).convert('RGB'));magenta=int(np.all(rgb==[255,0,255],axis=2).sum());motion=max(motion,int(np.any(rgb!=first,axis=2).sum()))
        if worst is None or magenta>worst['exact_magenta_pixels']:worst={'path':str(p),'exact_magenta_pixels':magenta}
    rows.append({'id':sid,'frames':len(files),'max_motion_pixels':motion,'max_magenta_frame':worst,'scope':'Pixel evidence only; exact magenta does not by itself prove an engine error rather than original color.'})
target=a.native_dir/'color_gate_review.json';target.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
