# 用法：python stylecmp.py <out.png> <视频或图>...（视频取 0.5s/中/末三帧；图取原图）；第一项建议放 K1 或 W1 末帧作基准
import sys,subprocess,os
from PIL import Image,ImageDraw,ImageFont
out=sys.argv[1]; f=ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc",20); ims=[]
for p in sys.argv[2:]:
    name=os.path.basename(p).split(".")[0]
    if p.endswith(".mp4"):
        d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
        for t in (0.5,d/2,d-0.15):
            tmp=out+".t.png"; subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",p,"-frames:v","1",tmp])
            im=Image.open(tmp).convert("RGB").resize((216,384)); ImageDraw.Draw(im).text((5,3),f"{name} {t:.1f}s",font=f,fill=(255,255,0)); ims.append(im)
    else:
        im=Image.open(p).convert("RGB").resize((216,384)); ImageDraw.Draw(im).text((5,3),name,font=f,fill=(255,255,0)); ims.append(im)
S=Image.new("RGB",(len(ims)*218,384))
for i,c in enumerate(ims): S.paste(c,(i*218,0))
S.save(out)
