# 提亚马特二期·金色主题 路线选型 HTML（单文件自包含）。用法: python build_routes_html.py
import base64, io, os, glob, html
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,"..","..","提亚马特_紫黑海盗","FINAL")
def b64img(p, maxside=1300):
    im=Image.open(p).convert("RGB"); im.thumbnail((maxside,maxside)); buf=io.BytesIO(); im.save(buf,"JPEG",quality=86)
    return "data:image/jpeg;base64,"+base64.b64encode(buf.getvalue()).decode()
R=[
 ("A_coronation","A · 深渊加冕","她是深海女王，正在沉没的黄金王座厅里加冕。",
  [("皮肤名","提亚马特·深渊女帝（备选：沉金冠冕）"),("获取描述","万顷黑潮俯首，她在沉没的王座上，为自己戴上金冠。"),
   ("服装/道具","金丝鳍纹礼甲、珊瑚金冠、琥珀明珠权杖、黑底金边披风"),("场景","沉没的黄金王座厅：金马赛克墙、立柱、水面光柱"),
   ("海兽配套","海兽头顶加金冠纹样、披金甲；拖尾＝金色光带＋金粉（已做）"),
   ("剧情钩子","《加冕》：加冕礼缺一个见证人——她选了你。「跪下，还是站着看？老板，你只有一次机会。」"),
   ("黑五结合度","中：走「尊贵限定」，适合顶档礼包")]),
 ("B_auctioneer","B · 黑市拍卖师","海底黑市的拍卖师，这一夜，压轴拍品是你。",
  [("皮肤名","提亚马特·黑潮拍卖行（备选：午夜落槌）"),("获取描述","槌声落下之前，深海里的一切都有价——包括你。"),
   ("服装/道具","黑天鹅绒燕尾外套＋高领长裙、长手套、金怀表链、金拍卖槌"),("场景","海底拍卖厅：金灯笼、天鹅绒幕布、举牌的暗影竞拍者、金展台"),
   ("海兽配套","海兽颈挂金链价签牌；拖尾＝金色光带＋金币粒子（可回到金币路线）"),
   ("剧情钩子","《落槌》：你以为来竞拍，结果拍品名单最后一行写着你的名字。「起拍价……就从你的一句真话开始吧，老板。」"),
   ("黑五结合度","最高：黑色星期五＝抢购/竞价，与限时礼包、抢购活动天然呼应")]),
]
secs=[]
ref=os.path.join(F,"提亚马特紫黑海盗_海妖人形设计定稿_v2_贝壳抹胸.png")
secs.append(f'<section><h2>对照：一期 紫夜迷航（海盗·锁链·俘虏）</h2><div class="row"><figure class="ref"><img src="{b64img(ref,700)}"><figcaption>一期现行定稿</figcaption></figure><div class="txt"><p>上一版 v1 被否原因：沿用一期海盗/锁链/贝壳衣/俘虏剧情，只换色＝太雷同。</p><p>本轮：<b>只保留提亚马特本人</b>（红发、尖耳、鱼尾），服装、道具、场景、故事全部换路线。</p></div></div></section>')
for k,title,tag,rows in R:
    imgs=sorted(glob.glob(os.path.join(D,"..","设计稿_v3_加冕","A_main_v3*.png"))) if k=="A_coronation" else []
    imgs+=sorted(glob.glob(os.path.join(D,f"route_{k}*.png")))
    figs="".join(f'<figure><img src="{b64img(p)}"><figcaption>{os.path.basename(p).replace(".png","")}</figcaption></figure>' for i,p in enumerate(imgs)) or '<p class="mut">（图生成中）</p>'
    tr="".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td></tr>" for a,b in rows)
    secs.append(f'<section><h2>{title}</h2><p class="tag">{html.escape(tag)}</p><div class="row"><div class="imgs">{figs}</div><table>{tr}</table></div></section>')
gif=os.path.join(D,"..","设计稿_v1","06_march_compare.gif")
if os.path.exists(gif): secs.append(f'<section><h2>海兽 · 大地图行军特效（Unity 引擎实拍）</h2><p class="tag">左＝一期紫夜迷航（现网）　右＝二期黑金：黑金贴图＋尾段金光拖尾（宽光带/流光丝/尾尖亮线/移动才冒的金粉）＋金色涟漪＋金色气泡；原飘带去掉、青色水流改暖金、紫色贴图残留已修。</p><p class="mut">编辑器内行军模拟（假设速度 5/s），拖尾长度以实机行军速度为准。加冕路线的海兽「金冠纹样／金甲」属模型改动，按「不做模型」决定未做。</p><img style="width:100%;border-radius:6px" src="data:image/gif;base64,{base64.b64encode(open(gif,"rb").read()).decode()}"></section>')
page=f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>提亚马特二期金色路线</title><style>
:root{{--bg:#111;--fg:#eee;--mut:#aaa;--gold:#e8b44a;--card:#1c1a17}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif;padding:16px}}
header,section{{max-width:1400px;margin:0 auto 24px}} section{{background:var(--card);border-radius:10px;padding:14px 16px}}
h1,h2{{color:var(--gold);margin:.2em 0}} .tag{{color:#ffe2a0;margin:.2em 0 10px;font-size:16px}} .mut,.sub{{color:var(--mut)}}
.row{{display:flex;gap:16px;flex-wrap:wrap;align-items:flex-start}} .imgs{{display:flex;gap:10px;flex:1 1 560px;min-width:0}}
figure{{margin:0;flex:1 1 260px;min-width:0}} figure.ref{{flex:0 1 320px}} figure img{{width:100%;border-radius:6px;display:block}}
figcaption{{text-align:center;color:var(--mut);font-size:13px}} table{{flex:1 1 420px;border-collapse:collapse}}
td{{border-bottom:1px solid #333;padding:6px 8px;vertical-align:top}} td:first-child{{color:var(--gold);white-space:nowrap}} .txt{{flex:1 1 400px}}
</style></head><body><header><h1>提亚马特 · 二期 金色主题 路线选型</h1><div class="sub">2026-10-16 · 两条包装路线（C 财富女神已否）各出人形概念图＋包装文本。选定一条后，再补全海兽/待机首帧/剧情CG/视频。未落库。</div></header>{"".join(secs)}</body></html>'''
out=os.path.join(D,"提亚马特二期_金色路线选型.html"); open(out,"w",encoding="utf-8").write(page); print(out, os.path.getsize(out)//1024,"KB")
