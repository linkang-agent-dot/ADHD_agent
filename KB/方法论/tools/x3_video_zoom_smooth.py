# -*- coding: utf-8 -*-
# 用途：首尾帧双锁的生成段被尾帧「拉」出段尾急拉远/急推近（人往后漂）时，不重出、逐帧绕固定点数字放大，把景别改成平滑缓变。
# 用法: x3_video_zoom_smooth.py <段A.mp4> <后接段B.mp4> <段A输出> <段B输出>   （720x1280@24；只放大不缩小，不露黑；B 前 1s 平滑放回 1.0）
# 11-12 艾琳娜 v7c 实证：段尾 1.9s 拉远 25% → 改成约 14% 缓拉远，最大放大 1.16。ANCHOR=镜头拉远的不动点，先用 SIFT 量。
# 把「新段尾部急拉远 + tail 开头急推近」压成一条平滑缓拉远：逐帧量累计 scale，按目标曲线算数字放大倍率，绕固定点放大（只放大不缩小，不露黑）
import sys, subprocess, numpy as np, cv2, json
segA, tail, outA, outT = sys.argv[1:5]
ANCHOR = (180.0, 0.0)
W, H = 720, 1280
def frames(v):
    raw = subprocess.run(['ffmpeg','-v','error','-i',v,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    n = len(raw)//(W*H*3); return np.frombuffer(raw[:n*W*H*3],np.uint8).reshape(n,H,W,3)
sift = cv2.SIFT_create(); mask = np.zeros((H,W),np.uint8); mask[0:1000,0:500] = 255; bf = cv2.BFMatcher()
def cum(fr):
    kp = [sift.detectAndCompute(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),mask) for f in fr]; s=[1.0]
    for i in range(1,len(fr)):
        m = bf.knnMatch(kp[i-1][1],kp[i][1],k=2); g=[x for x,y in m if x.distance<0.7*y.distance]
        p=np.float32([kp[i-1][0][x.queryIdx].pt for x in g]); q=np.float32([kp[i][0][x.trainIdx].pt for x in g])
        M,_=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=2.0); s.append(s[-1]*np.hypot(M[0,0],M[1,0]))
    return np.array(s)
A = frames(segA); T = frames(tail)
sa = cum(A); NT = 15; st = cum(T[:NT]) * sa[-1]      # tail 第0帧=锁定尾帧，视为与新段末帧同框
fps = 24.0
ta = np.arange(len(A))/fps; tt = len(A)/fps + np.arange(NT)/fps
t_all = np.concatenate([ta, tt]); s_all = np.concatenate([sa, st])
# 目标：从 tA0 起线性(smoothstep)从 s(tA0) 过渡到 tail 末测点的 s，之后照原样
i0 = int(np.argmin(abs(ta - (len(A)/fps - 1.9))))      # 段尾前约1.9s开始
s0, s1, t0, t1 = s_all[i0], s_all[-1], t_all[i0], t_all[-1]
u = np.clip((t_all - t0)/(t1 - t0), 0, 1); u = u*u*(3-2*u)
target = np.where(t_all < t0, s_all, s0 + (s1 - s0)*u)
f = np.maximum(target/s_all, 1.0)
def warp(img, k):
    if k <= 1.0005: return img
    M = np.float32([[k,0,ANCHOR[0]*(1-k)],[0,k,ANCHOR[1]*(1-k)]])
    return cv2.warpAffine(img, M, (W,H), flags=cv2.INTER_LANCZOS4)
def write(fr, ks, out):
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','%dx%d'%(W,H),'-r','24','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for img,k in zip(fr,ks): p.stdin.write(warp(img,k).tobytes())
    p.stdin.close(); p.wait()
fA = f[:len(A)]; fT = np.ones(len(T)); RN=24; uu=np.arange(RN)/RN; uu=uu*uu*(3-2*uu); fT[:RN] = fA[-1] + (1.0 - fA[-1])*uu   # tail 不按测量补(测量混入她自己往前走)，只把放大倍率在 1s 内平滑放回 1.0
write(A, fA, outA); write(T, fT, outT)
rep = [{'t_local_seg': round(float(t),3), 'measured': round(float(s),3), 'target': round(float(g),3), 'zoom': round(float(k),3)} for t,s,g,k in zip(t_all,s_all,target,f)]
print(json.dumps(rep[i0-2::3], ensure_ascii=False))
print('max zoom', float(f.max()))
