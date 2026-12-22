# 绿幕视频 → 左右并排透明视频（左=预乘颜色，右=透明度灰度），算法同 _tools/key_unmix.py
# 用法: mksbs.py in.mp4 out.mp4 W H Ytop [start end]   （只保留第 Ytop 行以下）
import sys,subprocess,numpy as np
a=sys.argv;src,dst,W,H=a[1],a[2],int(a[3]),int(a[4]);Y0=int(a[5]);ss=a[6] if len(a)>6 else None;to=a[7] if len(a)>7 else None
cmd=['ffmpeg','-v','error']+(['-ss',ss,'-to',to] if ss else [])+['-i',src,'-vf',f'scale={W}:{H}:flags=lanczos,crop={W}:{H-Y0}:0:{Y0}','-f','rawvideo','-pix_fmt','rgb24','-']
Hf=H;H=H-Y0
rd=subprocess.Popen(cmd,stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W*2}x{H}','-r','24','-i','-','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',dst],stdin=subprocess.PIPE)
G=None;n=0
while True:
  buf=rd.stdout.read(W*H*3)
  if len(buf)<W*H*3:break
  x=np.frombuffer(buf,np.uint8).reshape(H,W,3).astype(np.float32)/255
  if G is None:
    pts=np.concatenate([x[:,:12].reshape(-1,3),x[:,-12:].reshape(-1,3)])
    E0=pts[:,1]-np.maximum(pts[:,0],pts[:,2]);G=np.median(pts[E0>0.5],axis=0);Eb=G[1]-max(G[0],G[2])
  E=x[...,1]-np.maximum(x[...,0],x[...,2])
  al=1-np.clip((E-0.03)/(Eb*0.92-0.03),0,1);al=np.where(al<0.04,0,al)
  F=np.clip((x-(1-al[...,None])*G)/np.maximum(al[...,None],1e-3),0,1)
  F[...,1]=np.minimum(F[...,1],np.maximum(F[...,0],F[...,2])+0.02)
  P=F*al[...,None]
  out=np.concatenate([P,np.repeat(al[...,None],3,2)],1)
  wr.stdin.write((out*255+.5).clip(0,255).astype(np.uint8).tobytes());n+=1
wr.stdin.close();wr.wait();print(dst,n,'frames')
