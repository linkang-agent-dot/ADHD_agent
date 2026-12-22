import cv2, numpy as np, sys, os, json, subprocess
from PIL import Image, ImageDraw
FP = r"C:/x3-project/client/Tools/VideoTools/ffmpeg/ffprobe.exe"
def frames(p):
    c = cv2.VideoCapture(p); fs = []
    while True:
        ok, f = c.read()
        if not ok: break
        fs.append(f)
    return fs, c.get(cv2.CAP_PROP_FPS)
def small(f): return cv2.cvtColor(cv2.resize(f, (256, 256), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
def sheet(fs, fps, n, cols, w, out, label=True):
    idx = [round(i*(len(fs)-1)/(n-1)) for i in range(n)]
    rows = (n+cols-1)//cols
    im = Image.new("RGB", (cols*w, rows*w), (0,0,0)); d = ImageDraw.Draw(im)
    for k, i in enumerate(idx):
        t = Image.fromarray(cv2.cvtColor(fs[i], cv2.COLOR_BGR2RGB)).resize((w, w))
        im.paste(t, ((k%cols)*w, (k//cols)*w))
        if label: d.rectangle([(k%cols)*w, (k//cols)*w, (k%cols)*w+70, (k//cols)*w+22], fill=(0,0,0)); d.text(((k%cols)*w+4, (k//cols)*w+4), f"{i/fps:.2f}s", fill=(255,255,0))
    im.save(out)
mode = sys.argv[1]
for p in sys.argv[2:]:
    fs, fps = frames(p)
    sm = [small(f) for f in fs]
    fl = float(np.abs(sm[0]-sm[-1]).mean())
    motion = float(np.mean([np.abs(sm[i]-sm[i-1]).mean() for i in range(1, len(sm))]))
    pr = subprocess.run([FP, "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate,bit_rate,nb_frames:format=duration,size,bit_rate", "-of", "compact", p], capture_output=True, text=True).stdout.replace("\n", " ; ")
    print(json.dumps(dict(file=os.path.basename(p), frames=len(fs), fps=fps, first_last_diff=round(fl, 2), mean_motion=round(motion, 2), probe=pr), ensure_ascii=False))
    base = os.path.splitext(p)[0]
    if mode == "review": sheet(fs, fps, 16, 8, 240, base + "_review.png")
    if mode == "deliver": sheet(fs, fps, 4, 4, 480, base + "_对比4帧.png")
