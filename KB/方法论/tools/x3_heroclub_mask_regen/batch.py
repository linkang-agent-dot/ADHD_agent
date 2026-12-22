import subprocess, os, sys, glob, numpy as np
from PIL import Image
sys.path.insert(0,".")
from gen import build
REPO=r"C:\x3-project"; REF="origin/master"
V="client/Assets/Res/Video/HeroClubVideo/"; M="client/Assets/Res/UI/Spirits/Club/images/mask/"
def lfs(path):
    ptr=subprocess.run(["git","-C",REPO,"show",f"{REF}:{path}"],capture_output=True).stdout
    return subprocess.run(["git","-C",REPO,"lfs","smudge"],input=ptr,capture_output=True).stdout
names=sys.argv[1:]  # 例: RoleF1020_102003 RoleF1013_101301
for n in sorted(names):
    d=f"batch/{n}"; os.makedirs(d,exist_ok=True)
    open(f"{d}/idle.mp4","wb").write(lfs(f"{V}{n}_idle_sbs.mp4"))
    open(f"{d}/old.png","wb").write(lfs(f"{M}{n}_mask.png"))
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{d}/idle.mp4","-vframes","1",f"{d}/f0.png"])
    img,c,K=build(f"{d}/f0.png",f"{d}/old.png")
    old=Image.open(f"{d}/old.png"); img=img.convert("RGB")
    if old.mode=="P": img=img.convert("P",palette=Image.ADAPTIVE,colors=4)
    elif old.mode=="RGBA": img=img.convert("RGBA")
    img.save(f"{d}/new.png",optimize=True)
    # 三联：原画 | 旧遮罩叠图 | 新遮罩叠图
    o_old=Image.blend(c,old.convert("RGB").resize(c.size,Image.NEAREST),0.45)
    o_new=Image.blend(c,img.convert("RGB").resize(c.size,Image.NEAREST),0.45)
    t=Image.new("RGB",(c.width*3,c.height)); [t.paste(x,(i*c.width,0)) for i,x in enumerate([c,o_old,o_new])]
    t.resize((c.width*3//3,c.height//3)).save(f"{d}/tri.png")
    cnt=dict((v,k) for k,v in img.convert("RGB").getcolors(10))
    print(n, old.mode, "head", cnt.get((255,0,0),0), "hand", cnt.get((0,0,255),0), "pose wrist conf", round(K[9][2],2), round(K[10][2],2), flush=True)
