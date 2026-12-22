# 用法: python spec_cmp.py out.png a.wav [b.wav ...]  每条两行：线性0-12k + 对数50-2k
import sys,numpy as np,soundfile as sf,librosa,librosa.display,matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
out,fs=sys.argv[1],sys.argv[2:]
fig,ax=plt.subplots(2*len(fs),1,figsize=(18,4.2*len(fs)),sharex=True)
for k,p in enumerate(fs):
    y,sr=sf.read(p); y=y.mean(1) if y.ndim>1 else y
    D=librosa.amplitude_to_db(np.abs(librosa.stft(y,n_fft=4096,hop_length=128)),ref=1.0)
    for j,(sc,lim) in enumerate([("linear",(0,12000)),("log",(50,2000))]):
        a=ax[2*k+j]; librosa.display.specshow(D,sr=sr,hop_length=128,x_axis="time",y_axis=sc,ax=a,vmin=-60,vmax=30); a.set_ylim(*lim)
        a.set_title(f"{p.replace(chr(92),'/').split('/')[-1]}  {sc}",fontsize=9); a.set_xticks(np.arange(0,6.6,.25)); a.grid(axis='x',alpha=.3)
plt.tight_layout(); plt.savefig(out,dpi=60)
