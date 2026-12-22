import subprocess,numpy as np,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei']; plt.rcParams['axes.unicode_minus']=False
def frames(f):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','scale=128:128','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,128,128,3).astype(float)
out={}
plt.figure(figsize=(12,4.5))
for name,f in [('原片','src.mp4'),('v1(已推)','v1.mp4'),('A 慢收','A.mp4'),('B 整片循环','B.mp4')]:
    F=frames(f); d=np.abs(np.diff(F,axis=0)).mean(axis=(1,2,3)); wrap=np.abs(F[0]-F[-1]).mean()
    t=np.arange(1,len(F))/24
    med=np.median(d); after=d[int(5.0*24):] if len(F)>121 else d[:0]
    out[name]=dict(n=len(F),dur=len(F)/24,median=round(med,2),max=round(d.max(),1),wrap=round(wrap,1),
        after5_max=round(after.max(),1) if len(after) else None, after5_p90=round(np.percentile(after,90),1) if len(after) else None)
    plt.plot(t,d,label=f'{name} (中位{med:.1f}, 首尾{wrap:.1f})',lw=1.2)
plt.axvline(5.04,color='gray',ls='--',lw=0.8); plt.xlabel('秒'); plt.ylabel('相邻帧平均像素差(128²)'); plt.title('crimson_upgrade 帧差曲线'); plt.legend(); plt.grid(alpha=.3); plt.tight_layout()
plt.savefig('帧差曲线_原片_v1_A_B.png',dpi=110)
for k,v in out.items(): print(k,v)
