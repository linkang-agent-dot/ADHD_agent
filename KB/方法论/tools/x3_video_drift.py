# -*- coding: utf-8 -*-
# 用途：逐帧量人物（左侧 mask）相对前一帧的相似变换 scale/dx/dy，查「人漂移/缩放跳变/重复帧(scale=1.0000 且 inl 高)」。
# 用法: x3_video_drift.py <video> <t0> <t1> [mask_xmax=500]
# 逐帧量人物（左侧 mask 区域）相对前一帧的相似变换：scale / dx / dy
import sys, subprocess, numpy as np, cv2
v, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
xmax = int(sys.argv[4]) if len(sys.argv) > 4 else 500
W, H = 720, 1280
raw = subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-i',v,'-t',str(t1-t0),'-vf','format=gray','-f','rawvideo','-'],capture_output=True).stdout
n = len(raw)//(W*H); fr = np.frombuffer(raw[:n*W*H],np.uint8).reshape(n,H,W)
sift = cv2.SIFT_create(); mask = np.zeros((H,W),np.uint8); mask[0:1000,0:xmax]=255
kp=[sift.detectAndCompute(f,mask) for f in fr]; bf=cv2.BFMatcher()
def rel(a,b):
    m=bf.knnMatch(kp[a][1],kp[b][1],k=2); g=[x for x,y in m if x.distance<0.7*y.distance]
    if len(g)<8: return None
    p=np.float32([kp[a][0][x.queryIdx].pt for x in g]); q=np.float32([kp[b][0][x.trainIdx].pt for x in g])
    M,inl=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=2.0)
    s=np.hypot(M[0,0],M[1,0]); return s,M[0,2],M[1,2],int(inl.sum())
for i in range(1,n):
    r=rel(i-1,i); t=t0+i/24
    print('%.3f'%t, 'n/a' if r is None else 'scale=%.4f dx=%+.1f dy=%+.1f inl=%d'%r)
