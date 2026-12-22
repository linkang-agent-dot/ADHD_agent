"""gamelab 全库 UI 切图关键词扫描 + 批量下载 + 拼预览图。
用法: python gamelab_ui_keyword_scan.py <输出目录> kw1 kw2 ... [--download 正则]
  需环境变量 GAMELAB_APP_KEY；地址默认 http://172.20.90.135:30412（可用 GAMELAB_URL 覆盖）。
  输出 hits.txt（游戏/关键词/命中数/前25名）；带 --download 时把名字匹配正则的切图下到 <输出目录>/img 并拼 sheet.jpg（需 Pillow）。
来历: 12-10 累充按天路线案，59 款游戏 × 22 关键词一次扫出 10 款相关切图（见竞品参考库卡片 累充改成按天打卡的路线怎么设计_20261210）。
注意: 只能拿到切图，拿不到整屏界面；kinshot 根目录另有约 3000 张带中文标签的实机截图（走 entries 接口）。
"""
import json,os,re,sys,urllib.request,urllib.parse,concurrent.futures as cf
GL=os.environ.get("GAMELAB_URL","http://172.20.90.135:30412"); K=os.environ["GAMELAB_APP_KEY"]
def req(p,params=None,raw=False):
    u=GL+p+("?"+urllib.parse.urlencode(params) if params else "")
    b=urllib.request.urlopen(urllib.request.Request(u,headers={"Authorization":"Bearer "+K}),timeout=90).read()
    return b if raw else json.loads(b)
def main():
    out=sys.argv[1]; args=sys.argv[2:]; pat=None
    if "--download" in args: i=args.index("--download"); pat=args[i+1]; args=args[:i]+args[i+2:]
    os.makedirs(out,exist_ok=True)
    projs=[p["dir"] for p in req("/api/projects")["items"] if (p.get("art_counts") or {}).get("ui",0)>50]
    def run(j):
        g,k=j
        try: d=req(f"/api/projects/{g}/assets/ui",{"q":k}); return g,k,d.get("total",0),[(it["id"],it["name"]) for it in d.get("items",[])]
        except Exception as e: return g,k,-1,[]
    res=list(cf.ThreadPoolExecutor(8).map(run,[(g,k) for g in projs for k in args]))
    with open(os.path.join(out,"hits.txt"),"w",encoding="utf-8") as f:
        for g,k,t,its in res:
            if t: f.write(f"## {g} {k} {t}: "+", ".join(n for _,n in its[:25])+"\n")
    if not pat: return
    os.makedirs(os.path.join(out,"img"),exist_ok=True); seen=set(); files=[]
    for g,k,t,its in res:
        for i,n in its:
            if (g,i) in seen or not re.search(pat,n): continue
            seen.add((g,i)); b=req(f"/api/projects/{g}/assets/ui/download",{"id":i},raw=True)
            p=os.path.join(out,"img",g+"__"+re.sub(r'[#\/:*?"<>|]',"_",n)+(".png" if b[:4]==b"\x89PNG" else ".jpg")); open(p,"wb").write(b); files.append(p)
    try:
        from PIL import Image,ImageDraw
        fs=[f for f in files if os.path.getsize(f)>40000]; W,H,cols=360,420,6; rows=max(1,(len(fs)+cols-1)//cols)
        sh=Image.new("RGB",(W*cols,H*rows),(60,60,60)); d=ImageDraw.Draw(sh)
        for n,f in enumerate(fs):
            im=Image.open(f).convert("RGBA"); bg=Image.new("RGBA",im.size,(60,60,60,255)); bg.alpha_composite(im); im=bg.convert("RGB"); im.thumbnail((W-6,H-30))
            x,y=(n%cols)*W,(n//cols)*H; sh.paste(im,(x+3,y+28)); d.text((x+4,y+5),f"{n+1:02d} "+os.path.basename(f)[:40],fill="yellow")
        sh.save(os.path.join(out,"sheet.jpg"),quality=82)
    except ImportError: print("no Pillow: 跳过拼图（本机用 /c/Python314/python.exe 不带 -I）")
if __name__=="__main__": main()
