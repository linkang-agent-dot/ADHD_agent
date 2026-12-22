"""Find actual maximum-edge frames for manual core-versus-particle review."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image
ap=argparse.ArgumentParser();ap.add_argument('--native-dir',type=Path,required=True);ap.add_argument('--ids',nargs='+',required=True);args=ap.parse_args()
rows=[]
for sid in args.ids:
    calibration=args.native_dir/sid/'cycle/native_background_calibration.json'
    if calibration.exists():
        proof=json.loads(calibration.read_text(encoding='utf-8'));assert proof['uniform_pixels']==64 and proof['camera_mask_restored'] and not proof['source_pixels_recolored'];rgb=proof['rgb']
    else:rgb=[85,97,111]
    bg=np.array(rgb,dtype=np.uint8)
    folder=args.native_dir/sid/'cycle/frames';best=None
    for path in sorted(folder.glob('*.png')):
        a=np.asarray(Image.open(path).convert('RGB'));edge=np.concatenate([a[0],a[-1],a[:,0],a[:,-1]]);mask=np.any(edge!=bg,axis=1);count=int(mask.sum())
        if best is None or count>best['edge_pixels']:best={'id':sid,'path':str(path),'edge_pixels':count,'edge_rgb_sample':edge[mask][:12].tolist()}
    assert best is not None;best.update(background_rgb=rgb,background_calibration=str(calibration) if calibration.exists() else None);rows.append(best)
target=args.native_dir/'edge_review.json';target.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
