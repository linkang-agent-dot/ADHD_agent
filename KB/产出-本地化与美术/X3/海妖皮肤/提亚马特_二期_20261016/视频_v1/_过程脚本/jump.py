import cv2, numpy as np, sys, os
from PIL import Image
for p in sys.argv[2:]:
    c = cv2.VideoCapture(p); fs = []
    while True:
        ok, f = c.read()
        if not ok: break
        fs.append(f)
    sm = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (256,256)).astype(np.float32) for f in fs]
    d = np.array([np.abs(sm[i]-sm[i-1]).mean() for i in range(1, len(sm))])
    top = np.argsort(d)[::-1][:5]
    print(os.path.basename(p), "median %.2f" % np.median(d), "top jumps:", [(int(i+1), round(float(d[i]),2)) for i in top])
    if sys.argv[1] != "-":
        # crop region x0,y0,x1,y1 in fraction
        x0,y0,x1,y1 = map(float, sys.argv[1].split(","))
        H, Wd = fs[0].shape[:2]
        idx = [round(i*(len(fs)-1)/7) for i in range(8)]
        tiles = [cv2.resize(fs[i][int(y0*H):int(y1*H), int(x0*Wd):int(x1*Wd)], (300, int(300*(y1-y0)/(x1-x0)))) for i in idx]
        Image.fromarray(cv2.cvtColor(np.hstack(tiles), cv2.COLOR_BGR2RGB)).save(os.path.splitext(p)[0] + "_crop.png")
