# 生成「提亚马特二期·黑金」设计稿 v1 HTML（单文件自包含，图片 base64 内嵌）。用法: python build_html.py
import base64, io, os, html
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,"..","..","提亚马特_紫黑海盗","FINAL")
def b64img(p, maxside=1400):
    im=Image.open(p).convert("RGB"); im.thumbnail((maxside,maxside)); buf=io.BytesIO(); im.save(buf,"JPEG",quality=86)
    return "data:image/jpeg;base64,"+base64.b64encode(buf.getvalue()).decode()
def b64raw(p, mime): return f"data:{mime};base64,"+base64.b64encode(open(p,"rb").read()).decode()
PAIRS=[
 ("01 人形设计定稿","提亚马特紫黑海盗_海妖人形设计定稿_v2_贝壳抹胸.png",["01_human_sheet.png","01_human_sheet_alt1.png"],"沿用一期 v2 卸甲贝壳造型，服装款式不变只换色；海床换成沉没金库（金币、金杯、宝箱）。"),
 ("02 海兽设计定稿","提亚马特紫黑海盗_海兽设计定稿.png",["02_beast_sheet.png","02_beast_sheet_alt1.png"],"三形态布局与一期一致：黑鳞身＋金鳍膜＋金链金罗盘，琥珀金瞳，水尾改金光。"),
 ("03 人形待机首帧","提亚马特紫黑海盗_海妖待机首帧_v2_贝壳抹胸.png",["03_human_idle.png","03_human_idle_alt1.png"],"主体大小与一期一致（防视频超框）；海盗船甲板→沉没金库，紫灯→金灯。"),
 ("04 海兽待机首帧","提亚马特紫黑海盗_海兽待机首帧_水下宫殿.png",["04_beast_idle.png","04_beast_idle_alt1.png"],"水下宫殿保留，地面铺金币财宝，整体暖金光。"),
 ("05 剧情CG","提亚马特紫黑海盗_剧情CG_失手.png",["05_story_cg.png","05_story_cg_alt1.png"],"构图与叙事锚点（落地锁链）沿用一期《失手》，铁链→金链，地面散落金币。"),
]
TEXT=[
 ("皮肤名","提亚马特·紫夜迷航","<b>提亚马特·沉金女王</b>（备选：黑潮金冕／金库夜潮）"),
 ("获取描述 SourceDesc","月色落在紫潮之上，她以一袭夜色礼装赴约。","金光沉在黑潮之下，她守着一整座沉没的金库，等你来赎。"),
 ("永久道具名","提亚马特·紫夜迷航（永久）","提亚马特·沉金女王（永久）"),
 ("永久道具描述","使用后永久解锁提亚马特·紫夜迷航","使用后永久解锁提亚马特·沉金女王"),
 ("7天道具名","提亚马特·紫夜迷航（7天）","提亚马特·沉金女王（7天）"),
 ("7天道具描述","使用后获得7天提亚马特·紫夜迷航体验","使用后获得7天提亚马特·沉金女王体验"),
 ("获取途径","该皮肤暂未开放获取途径","黑五节活动获取"),
]
CG_OLD=[("旁白","甲板上那个新上船的女海盗，把酒桶盖上最后一枚金币扫进自己手心。她抬头看你的那一眼，让整条船的喧闹低了半度。"),
 ("提亚马特","看什么？没见过赢钱的人？"),
 ("旁白","她转身去够酒壶，露出的后背正对着月光。肩胛之间的皮肤下有一下搏动——位置不对。心跳该在的那一侧，反了。"),
 ("提亚马特","……老板，我背上有花吗？"),
 ("旁白","你摸向腰间的检疫探测仪。这条船上的人，总得有人是干净的。"),
 ("— 对峙段 —",""),
 ("旁白","探测仪的响声没停。她站在原地没有动，只是慢慢把手从船舷上收回来。"),
 ("提亚马特","……你确定，要看下去吗，老板？")]
CG_NEW=[("旁白","沉船底舱的金币堆上，一个红发女人正一枚一枚往回数。每数一枚，黑水里就亮一下。"),
 ("提亚马特","别动。这一堆，是今晚的。"),
 ("旁白","她伸手去拢那堆金币，腕上的金链拖过船板——链子另一头是空的，什么也没锁住。"),
 ("提亚马特","……老板，你在看我的链子，还是在看我的金子？"),
 ("旁白","你按住腰间的检疫探测仪。在这片海里，太亮的东西，往往最不干净。"),
 ("— 对峙段 —",""),
 ("旁白","探测仪亮了。她没有躲，只是把最后一枚金币，轻轻压进你的掌心。"),
 ("提亚马特","收下它，你就欠我一次了，老板。")]
def cg(lines): return "".join(f'<p class="sep">{a}</p>' if not b else f'<p><span class="who">{html.escape(a)}</span>{html.escape(b)}</p>' for a,b in lines)
secs=[]
for title,ref,outs,note in PAIRS:
    cells=[f'<figure><img src="{b64img(os.path.join(F,ref))}"><figcaption>一期（现网）</figcaption></figure>']
    for i,o in enumerate(outs):
        p=os.path.join(D,o)
        if os.path.exists(p): cells.append(f'<figure class="new"><img src="{b64img(p)}"><figcaption>二期 {"主" if i==0 else "备选"}</figcaption></figure>')
    secs.append(f'<section><h2>{title}</h2><p class="note">{html.escape(note)}</p><div class="row">{"".join(cells)}</div></section>')
gif=os.path.join(D,"06_march_compare.gif")
secs.append(f'<section><h2>06 大地图行军（Unity 引擎实拍 · 编辑器模拟）</h2><p class="note">二期海兽已换黑金贴图＋金光拖尾（尾段光带/流光/尾尖亮线/移动金粉）＋金色涟漪＋金色气泡；原飘带去掉、青色水流改暖金。实机行军速度未校，拖尾长度以实机为准。</p><div class="row"><figure class="wide"><img src="{b64raw(gif,"image/gif")}"></figure></div></section>')
rows="".join(f"<tr><td>{a}</td><td>{html.escape(b)}</td><td>{c}</td></tr>" for a,b,c in TEXT)
secs.append(f'<section><h2>07 包装文本</h2><table><tr><th>项</th><th>一期 紫夜迷航</th><th>二期 黑金（草案）</th></tr>{rows}</table>'
            f'<h3>剧情CG对白（结构对齐一期：相遇段 5 句＋对峙段 2 句）</h3><div class="cg"><div><h4>一期《失手》</h4>{cg(CG_OLD)}</div><div class="newcg"><h4>二期《沉金》草案</h4>{cg(CG_NEW)}</div></div></section>')
page=f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>提亚马特二期黑金设计稿</title><style>
:root{{--bg:#111;--fg:#eee;--mut:#aaa;--gold:#e8b44a;--card:#1c1a17}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif;padding:16px}}
header{{max-width:1400px;margin:0 auto 16px}} h1{{color:var(--gold);margin:.2em 0}} .sub{{color:var(--mut)}}
section{{max-width:1400px;margin:0 auto 28px;background:var(--card);border-radius:10px;padding:14px 16px}}
h2{{color:var(--gold);margin:.2em 0}} .note{{color:var(--mut);margin:.2em 0 10px}}
.row{{display:flex;gap:12px;flex-wrap:wrap}} figure{{margin:0;flex:1 1 300px;min-width:0}} figure.wide{{flex:1 1 100%}}
figure img{{width:100%;border-radius:6px;display:block}} figure.new img{{outline:2px solid var(--gold)}}
figcaption{{text-align:center;color:var(--mut);font-size:13px;margin-top:4px}}
table{{width:100%;border-collapse:collapse}} td,th{{border-bottom:1px solid #333;padding:6px 8px;text-align:left;vertical-align:top}} th{{color:var(--gold)}}
td:last-child{{color:#ffe2a0}} .cg{{display:flex;gap:16px;flex-wrap:wrap}} .cg>div{{flex:1 1 380px;background:#151412;border-radius:8px;padding:8px 12px}}
.newcg{{outline:1px solid var(--gold)}} .who{{color:var(--gold);margin-right:8px;font-weight:bold}} .sep{{color:var(--mut);text-align:center}}
</style></head><body><header><h1>提亚马特 · 二期黑金 设计稿 v1</h1><div class="sub">2026-10-16 · 全套参考一期「紫夜迷航」逐件对位出：同构图同身份，只换色系（紫黑→黑金）＋包装（沉没金库／黑五）。未落库，仅评审用。</div></header>
{"".join(secs)}</body></html>'''
out=os.path.join(D,"提亚马特二期_黑金设计稿_v1.html"); open(out,"w",encoding="utf-8").write(page); print(out, os.path.getsize(out)//1024,"KB")
