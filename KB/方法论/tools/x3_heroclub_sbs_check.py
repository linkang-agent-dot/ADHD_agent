"""女仆俱乐部 SBS 落库前自检：逐支报 边缘漏底(应=0) / 人物覆盖率首中尾 / 首尾帧差(循环接缝,<1 合格)。
用法: python x3_heroclub_sbs_check.py <SBS_落库目录>   (10-23 私密皮补件时固化)
"""
import sys,glob,os,subprocess,numpy as np
def frames(f):
    raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,1080,1620,3)
for f in sorted(glob.glob(sys.argv[1]+"/*_sbs.mp4")):
    v=frames(f); a=v[:,:,810:,0].astype(int); c=v[:,:,:810].astype(int)
    border=np.concatenate([a[:,:,:60].reshape(len(a),-1),a[:,:,-60:].reshape(len(a),-1),a[:,:40,:].reshape(len(a),-1)],1)
    bad=(border>25).mean(1).max()
    cov=(a>128).mean((1,2))
    holes=0
    d=np.abs(v[0].astype(int)-v[-1].astype(int)).mean()
    print(os.path.basename(f).replace("RoleF",""), f"border_leak_max={bad:.4f} cover first/mid/last={cov[0]:.3f}/{cov[75]:.3f}/{cov[-1]:.3f} first_last_diff={d:.2f}")
