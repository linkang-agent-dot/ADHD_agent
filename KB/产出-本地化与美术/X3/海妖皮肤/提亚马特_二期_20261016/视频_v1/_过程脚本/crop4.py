import cv2, numpy as np, sys, os
from PIL import Image
p, box, ts, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
c = cv2.VideoCapture(p); fs = []
while True:
    ok, f = c.read()
    if not ok: break
    fs.append(f)
x0,y0,x1,y1 = map(float, box.split(",")); H, Wd = fs[0].shape[:2]
tiles = []
for t in ts.split(","):
    i = min(len(fs)-1, int(float(t)*24))
    tiles.append(cv2.resize(fs[i][int(y0*H):int(y1*H), int(x0*Wd):int(x1*Wd)], (480, int(480*(y1-y0)*H/((x1-x0)*Wd)))))
Image.fromarray(cv2.cvtColor(np.hstack(tiles), cv2.COLOR_BGR2RGB)).save(out)
