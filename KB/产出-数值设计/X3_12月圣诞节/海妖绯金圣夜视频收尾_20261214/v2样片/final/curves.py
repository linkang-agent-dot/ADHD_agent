import subprocess,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei']; plt.rcParams['axes.unicode_minus']=False
def frames(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=128:128','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,128,128,3).astype(float)
for n in ['upgrade','activate','beast_1']:
    plt.figure(figsize=(12,4))
    res={}
    for lab,f in [('原片','src_%s.mp4'%n),('final','out/video_siren_xmas_asteria_crimson_%s.mp4'%n)]:
        F=frames(f); d=np.abs(np.diff(F,axis=0)).mean(axis=(1,2,3)); wrap=np.abs(F[0]-F[-1]).mean()
        res[lab]=(len(F),np.median(d),d,wrap)
        plt.plot(np.arange(1,len(F))/24,d,label=f'{lab} (中位{np.median(d):.1f}, 首尾{wrap:.1f})')
    n0,med0,_,w0=res['原片']; n1,med1,d1,w1=res['final']; a=d1[120:]
    lim=med0*1.3
    print(f'{n}: 时长 {n1/24:.2f}s({n1}帧) 首尾 原{w0:.1f}→{w1:.1f} | 原片中位{med0:.2f} 限{lim:.2f} | 5s后 max={a.max():.2f} mean={a.mean():.2f} std={a.std():.2f} | {"PASS" if (w1<=5 and a.max()<=lim) else "FAIL"}')
    plt.axhline(lim,color='r',ls=':',lw=.8,label=f'限值 原中位×1.3={lim:.1f}'); plt.axvline(5.04,color='gray',ls='--',lw=.8)
    plt.title(f'crimson_{n} 帧差曲线'); plt.xlabel('秒'); plt.ylabel('相邻帧平均像素差(128²)'); plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
    plt.savefig(f'out/帧差曲线_crimson_{n}.png',dpi=110); plt.close()
