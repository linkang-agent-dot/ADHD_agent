# -*- coding: utf-8 -*-
"""说话段：按台词裁剪 + 嘴部 0.1s 拼图 + 与上一段 seam。用法：python qc_talk.py <段名> <台词键> <上一段mp4> <拼图输出png>"""
import sys,os,subprocess,json
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__))
name,key,prev,out=sys.argv[1:5]
info=json.load(open(os.path.join(HERE,"驱动","台词清单.json"),encoding="utf-8"))
raw=os.path.join(HERE,"段",f"{name}_raw.mp4"); dst=os.path.join(HERE,"段",f"{name}.mp4"); cut=info[key]["cut"]; n=round(cut*24)
subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-frames:v",str(n),"-t",f"{n/24:.4f}","-c:v","libx264","-pix_fmt","yuv420p","-r","24","-c:a","aac","-b:a","128k",dst],check=True)
ims=[]
for k in range(int(cut/0.1)):
    tmp=os.path.join(os.environ["TEMP"],"m.png"); subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{k*0.1:.2f}","-i",dst,"-frames:v","1",tmp])
    im=Image.open(tmp).convert("RGB"); W,H=im.size; ims.append(im.crop((int(W*0.25),int(H*0.05),int(W*0.85),int(H*0.42))).resize((120,110)))
cols=10; S=Image.new("RGB",(cols*122,((len(ims)+cols-1)//cols)*112),(30,30,30))
for i,im in enumerate(ims): S.paste(im,((i%cols)*122,(i//cols)*112))
S.save(out)
r=subprocess.run([sys.executable,r"C:\ADHD_agent\KB\方法论\tools\x3_qte_seam_check.py","seam",prev,dst],capture_output=True,text=True,encoding="utf-8",errors="replace",env=dict(os.environ,PYTHONIOENCODING="utf-8"))
print(len(ims),"mouth frames |",r.stdout.strip().splitlines()[-1][:40])
