# 生成万圣大富翁 4 期全套审图页（读 client worktree 已落库资源 + 配置 tsv）
import base64,io,os,html,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from t import Tab
CL='C:/x3p-wt-hwvoy-cl/client/Assets/'
def b(p,mime='image/png'): return f'data:{mime};base64,'+base64.b64encode(open(p,'rb').read()).decode()
M=Tab('MemorialCard__MemorialCard'); D=Tab('Dialogue__Dialogue'); dj=D.cols.index('DialogueTxt'); rj=D.cols.index('RoleName')
def dlg(i):
    out=[]
    while i and i!='0':
        r=D.get(i); out.append((r[rj] if len(r)>rj else '', r[dj])); i=r[1]
    return out
P=[(1,'10-16~10-20',93,'Nightrose','nightrose','nightrose'),(2,'10-21~10-25',94,'Hani','hani','hani'),(3,'10-26~10-30',95,'Luna','luna','luna'),(4,'10-31~11-05',96,'Adina','adina','adina')]
V=CL+'Res/UI/Spirits/ActvVoyage/'
isl=''.join(f'<figure class=s><img src="{b(V+f"img_Activity_voyage_halloween_island_{k}.png")}"><figcaption>{n}</figcaption></figure>' for k,n in [('start','起始岛'),('lucky','幸运岛'),('treasure','宝藏岛'),('diamond','钻石岛'),('mystery','神秘岛')])
isl+=f'<figure class=s><img src="{b(V+"img_Activity_icon_Monopoly_halloween.png")}"><figcaption>入口图标</figcaption></figure>'
sec=''
for k,win,cid,fo,pre,bgk in P:
    r=M.show(M.get(str(cid))); U=CL+f'Resources/MemorialCardUpgrade/{fo}/'
    vid=''
    for n in (1,2):
        vp=CL+f'Res/Video/Memory/{pre}_t2_face{n}_dynamic.mp4'
        vid+=f'<figure><video src="{b(vp,"video/mp4")}" autoplay loop muted playsinline></video><figcaption>动态 face{n}（Lv{4+n}）</figcaption></figure>' if os.path.exists(vp) else f'<figure class=pend><div>动态 face{n}<br>制作中</div></figure>'
    mem=''
    for n,(t,d) in enumerate([(r.get('Memory1Title'),r.get('Memory1Dialogue')),(r.get('Memory2Title'),r.get('Memory2Dialogue'))],1):
        ls=''.join(f'<li><b>{html.escape(w or "旁白/你")}</b>：{html.escape(x)}</li>' for w,x in dlg(d))
        mem+=f'<div class=mem><img src="{b(U+f"{pre}_t2_memory_{n}.png")}"><div><h4>剧情{n}「{html.escape(t)}」（Lv{2 if n==1 else 4}）</h4><ol>{ls}</ol></div></div>'
    sec+=f'''<section><h2>P{k} · {win} · 卡{cid}「{html.escape(r["Name"])}」<span>{html.escape(r["备注"].split(" <")[0])}</span></h2><p class=d>{html.escape(r["Desc"])}</p>
<div class=g><figure><img src="{b(V+f"img_Activity_voyage_halloween_bg_{bgk}.png")}"><figcaption>棋盘背景</figcaption></figure>
<figure><img src="{b(U+f"{pre}_t2_face1.png")}"><figcaption>一阶 face1（Lv1）</figcaption></figure><figure><img src="{b(U+f"{pre}_t2_face2.png")}"><figcaption>二阶 face2（Lv3）</figcaption></figure>{vid}
<figure class=s><img src="{b(CL+f"Res/UI/Spirits/ItemIcons/icon_card_image_{cid}.png")}"><figcaption>道具图标</figcaption></figure></div>{mem}</section>'''
page=f'''<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>万圣大富翁全套审图</title>
<style>body{{margin:0;padding:16px;background:#15121b;color:#eee;font-family:system-ui,"Microsoft YaHei"}}h1{{font-size:20px}}section{{background:#211c2a;border-radius:10px;padding:14px;margin:14px 0}}
h2{{font-size:17px;margin:0 0 4px}}h2 span{{font-size:13px;color:#f5a623;margin-left:8px}}.d{{color:#aaa;margin:0 0 10px}}.g{{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-start}}
figure{{margin:0}}figure img,figure video{{width:230px;border-radius:6px;display:block}}.s img{{width:110px;background:#333}}figcaption{{font-size:12px;color:#aaa;margin-top:4px}}
.pend div{{width:230px;height:346px;border:1px dashed #666;border-radius:6px;display:flex;align-items:center;justify-content:center;color:#888;text-align:center}}
.mem{{display:flex;gap:14px;margin-top:12px;flex-wrap:wrap}}.mem img{{width:200px;border-radius:6px}}.mem h4{{margin:0 0 6px}}.mem ol{{margin:0;padding-left:18px;color:#ddd;font-size:14px;max-width:560px}}</style>
<h1>X3 万圣大富翁 4 期 · 全套审图（已落库 FINAL）</h1><p class=d>每期：棋盘背景 + 纪念卡（一阶/二阶/动态/图标）+ 两段剧情图与对白。解锁：Lv2 剧情1 / Lv3 二阶 / Lv4 剧情2 / Lv5-6 动态。</p>
<section><h2>4 期共用：岛屿件 + 入口图标</h2><div class=g>{isl}</div></section>{sec}</html>'''
out='C:/ADHD_agent/KB/产出-数值设计/X3_万圣大富翁4期/万圣大富翁4期_全套审图.html'
io.open(out,'w',encoding='utf-8').write(page); print(len(page)//1024,'KB')
