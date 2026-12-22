# 私密皮肤展示预览页生成：SBS → 深色底合成 → base64 内嵌单文件 HTML
import sys,cv2,numpy as np,subprocess,base64,os
D=os.path.dirname(os.path.abspath(__file__)); FF=r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"
items=[("夜玫瑰私密/nightrose_private_showcase_sbs_v1","夜玫瑰私密 · 献花","闻玫瑰 → 胸前递出停留 → 收回；8 秒"),
 ("阿迪娜私密/adina_private_showcase_sbs_v3_big","阿迪娜 A · 加大版原速","8 秒；你说偏快"),
 ("阿迪娜私密/adina_private_showcase_sbs_v6_slow","阿迪娜 B · 原片放慢 0.7 倍","插帧放慢，约 11 秒；马尾甩动处略糊"),
 ("阿迪娜私密/adina_private_showcase_sbs_v5_12s","阿迪娜 C · 12 秒加动作","多一段叉腰摆胯"),
 ("阿迪娜私密/adina_private_showcase_sbs_v7_slow_12s","阿迪娜 D · 12 秒慢节奏重生成","同三段动作，整体放慢")]
cards=[]
yy=np.linspace(0,1,1080)[:,None,None]
bg=(np.array([46,31,42],np.float32)*(1-yy)+np.array([20,14,24],np.float32)*yy)*np.ones((1,608,1))
for path,title,desc in items:
    src=f"{D}/{path}.mp4"
    if not os.path.exists(src): continue
    out=f"{D}/_预览/{os.path.basename(path)}.mp4"
    c=cv2.VideoCapture(src)
    p=subprocess.Popen([FF,"-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","608x1080","-r","30","-i","-","-c:v","libx264","-crf","24","-pix_fmt","yuv420p","-vf","scale=400:710","-an",out],stdin=subprocess.PIPE)
    while True:
        ok,sb=c.read()
        if not ok: break
        L=sb[:,:608].astype(np.float32); A=sb[:,608:,0:1].astype(np.float32)/255
        p.stdin.write((L+bg*(1-A)).clip(0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    b64=base64.b64encode(open(out,"rb").read()).decode()
    cards.append(f'<figure><video src="data:video/mp4;base64,{b64}" autoplay loop muted playsinline></video><figcaption><b>{title}</b><span>{desc}</span><code>{os.path.basename(path)}.mp4</code></figcaption></figure>')
html=f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>私密皮肤展示预览</title>
<style>:root{{--bg:#16121a;--card:#221b28;--fg:#eee6f0;--mute:#a99bb0;--acc:#e0a050}}body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif;padding:24px 16px}}
h1{{font-size:20px;margin:0 0 4px}}p.s{{color:var(--mute);margin:0 0 20px}}.g{{display:flex;flex-wrap:wrap;gap:16px}}figure{{margin:0;background:var(--card);border-radius:10px;padding:10px;max-width:100%}}
video{{width:260px;max-width:100%;height:auto;display:block;border-radius:6px}}figcaption{{display:flex;flex-direction:column;gap:2px;padding-top:8px;max-width:260px}}figcaption span{{color:var(--mute);font-size:13px}}code{{color:var(--acc);font-size:12px;word-break:break-all}}</style></head><body>
<h1>万圣私密皮肤 · 展示视频预览</h1><p class="s">游戏规格（1216×1080 SBS / 30fps / 黑底预乘），叠深色背景模拟游戏内透明效果。阿迪娜挑一版。</p>
<div class="g">{"".join(cards)}</div></body></html>'''
open(f"{D}/私密皮肤展示预览.html","w",encoding="utf-8").write(html); print(len(cards),"cards",len(html)//1024,"KB")
