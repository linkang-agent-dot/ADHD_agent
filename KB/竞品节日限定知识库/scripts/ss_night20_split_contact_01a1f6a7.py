"""Readable actual-native / actual-decoded-GIF contact panels, no source image edits."""
import argparse
from pathlib import Path
from PIL import Image
ap=argparse.ArgumentParser();ap.add_argument('--label',choices=['9','6','5'],required=True);a=ap.parse_args();R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7'/('候选_尾5' if a.label=='5' else '候选_回收'+a.label)
for name,height in [('原生区间接触表.png',225),('封面GIF实际解码接触表.png',270)]:
 im=Image.open(D/name)
 for start in range(0,int(a.label),3):
  p=D/(Path(name).stem+f'_{start+1}-{min(int(a.label),start+3)}.png');im.crop((0,start*height,im.width,min(im.height,(start+3)*height))).save(p);print(p)
