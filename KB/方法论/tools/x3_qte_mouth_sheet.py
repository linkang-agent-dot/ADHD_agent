"""嘴部拼图：按 0.1s 抽帧裁嘴部，拼成带时间标签的大图，查空嘴开合/口型叠影/说完嘴还动（用户 11-10「最主要是嘴型在重复」）。
用法：python x3_qte_mouth_sheet.py <mp4> <out.png> x y w h [t0 t1]   （坐标为原视频像素；近景要按脸的位置调）
"""
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
src,out,x,y,w,h=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7])
t0=float(sys.argv[7]) if len(sys.argv)>7 else 0; t1=float(sys.argv[8]) if len(sys.argv)>8 else 999
raw=subprocess.run(["ffmpeg","-v","error","-i",src,"-vf",f"trim={t0}:{t1},setpts=PTS-STARTPTS,fps=10,crop={w}:{h}:{x}:{y},scale={w*2}:{h*2}","-an","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
W,H=w*2,h*2;n=len(raw)//(W*H*3);F=np.frombuffer(raw[:n*W*H*3],np.uint8).reshape(n,H,W,3)
cols=10;rows=(n+cols-1)//cols
sh=Image.new("RGB",(cols*W,rows*H),(0,0,0));d=ImageDraw.Draw(sh);f=ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc",16)
for i in range(n):
    sh.paste(Image.fromarray(F[i]),((i%cols)*W,(i//cols)*H))
    d.text(((i%cols)*W+3,(i//cols)*H+1),f"{t0+i/10:.1f}",font=f,fill=(255,255,0))
sh.save(out);print(out,n)
