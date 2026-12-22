import sys, glob, os, numpy as np, librosa, warnings
warnings.filterwarnings("ignore")
for p in sys.argv[1:]:
    y, sr = librosa.load(p, sr=22050, mono=True)
    f0, vf, _ = librosa.pyin(y, fmin=90, fmax=500, sr=sr)
    f = f0[vf & ~np.isnan(f0)]
    print(f"{os.path.basename(p):28s} medianF0={np.median(f):6.1f}Hz  p10-p90={np.percentile(f,10):.0f}-{np.percentile(f,90):.0f}  voiced={len(f)}")
