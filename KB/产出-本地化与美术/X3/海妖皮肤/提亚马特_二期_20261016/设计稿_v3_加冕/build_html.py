# 提亚马特二期·深渊加冕 完整设计稿 HTML（单文件自包含）。用法: python build_html.py
import base64, io, os, glob, html
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); F=os.path.join(D,"..","..","提亚马特_紫黑海盗","FINAL")
def b64img(p, maxside=1400):
    im=Image.open(p).convert("RGB"); im.thumbnail((maxside,maxside)); buf=io.BytesIO(); im.save(buf,"JPEG",quality=86)
    return "data:image/jpeg;base64,"+base64.b64encode(buf.getvalue()).decode()
PIECES=[
 ("01 人形设计定稿","提亚马特紫黑海盗_海妖人形设计定稿_v2_贝壳抹胸.png","01_人形设计定稿_A_main_v3.png","深渊女王加冕：珊瑚金冠、琥珀明珠权杖、两件式金丝鳍纹胸甲＋低胯镶宝石胯带、黑底金边披风；红发加细金挑染。"),
 ("02 海兽设计定稿","提亚马特紫黑海盗_海兽设计定稿.png","02_beast_sheet","三形态布局同一期；黑鳞金鳍，头顶加金珊瑚冠状棘、颈部金丝甲片与珍珠串。"),
 ("03 人形待机首帧","提亚马特紫黑海盗_海妖待机首帧_v2_贝壳抹胸.png","03_human_idle_v2","深色水下王座厅前静立漂浮，主体约 80%；背景压暗降饱和，人物为画面最亮主体。"),
 ("04 海兽待机首帧","提亚马特紫黑海盗_海兽待机首帧_水下宫殿.png","04_beast_idle_v2","单身单尾（已修尾巴多一条）；深色王座厅，金色只留王座，海兽为最亮主体。"),
 ("05 剧情CG《加冕》","提亚马特紫黑海盗_剧情CG_失手.png","05_story_cg_v2","她坐在王座上俯视刚走进来的你，权杖横膝，台阶下一只空着的天鹅绒跪垫；背景压暗，重点在人物。"),
]
TEXT=[("皮肤名","提亚马特·紫夜迷航","<b>提亚马特·深渊女帝</b>（备选：沉金冠冕）"),
 ("获取描述 SourceDesc","月色落在紫潮之上，她以一袭夜色礼装赴约。","万顷黑潮俯首，她在沉没的王座上，为自己戴上金冠。"),
 ("永久道具名","提亚马特·紫夜迷航（永久）","提亚马特·深渊女帝（永久）"),("永久道具描述","使用后永久解锁提亚马特·紫夜迷航","使用后永久解锁提亚马特·深渊女帝"),
 ("7天道具名","提亚马特·紫夜迷航（7天）","提亚马特·深渊女帝（7天）"),("7天道具描述","使用后获得7天提亚马特·紫夜迷航体验","使用后获得7天提亚马特·深渊女帝体验"),
 ("获取途径","该皮肤暂未开放获取途径","黑五节活动获取")]
CG=[("旁白","沉没的王座厅里只亮着一束光。光的尽头，那个红发女人坐在王座上，像是已经在那里等了很久。"),
 ("提亚马特","来得正好。加冕礼，还缺一个见证人。"),
 ("旁白","台阶下摆着一只天鹅绒跪垫，空着。她的目光从垫子移到你身上，又慢慢移回来。"),
 ("提亚马特","……你在想，那个垫子是给谁准备的，对吧，老板？"),
 ("旁白","你没有动。权杖顶端的琥珀光暗了一下，又亮起来。"),
 ("— 对峙段 —",""),
 ("旁白","她起身，一步一步走下台阶，把金冠的影子投在你脚边。"),
 ("提亚马特","跪下，还是站着看完？……你只有一次机会，老板。")]
secs=[]
for title,ref,new,note in PIECES:
    cells=[f'<figure><img src="{b64img(os.path.join(F,ref))}"><figcaption>一期（对照）</figcaption></figure>']
    for p in sorted(glob.glob(os.path.join(D,new if new.endswith(".png") else new+"*.png"))):
        cells.append(f'<figure class="new"><img src="{b64img(p)}"><figcaption>{os.path.basename(p)[:-4]}</figcaption></figure>')
    secs.append(f'<section><h2>{title}</h2><p class="note">{html.escape(note)}</p><div class="row">{"".join(cells)}</div></section>')
gif=os.path.join(D,"06_march_compare_粒子版.gif")
if os.path.exists(gif): secs.append(f'<section><h2>06 海兽 · 大地图行军特效（Unity 引擎实拍）</h2><p class="note">左＝一期紫夜迷航　右＝二期：黑金贴图＋<b>金色光点拖尾</b>（颈/身/尾/尾尖四组，移动越快撒得越多）＋四芒星金粉＋金色涟漪＋金色气泡；一期的带状光（主光带/辉光带/半透明拖尾/飘带）全部关掉，水面光流调淡。拖尾长度以实机行军速度为准。</p><img style="width:100%;border-radius:6px" src="data:image/gif;base64,{base64.b64encode(open(gif,"rb").read()).decode()}"></section>')
rows="".join(f"<tr><td>{a}</td><td>{html.escape(b)}</td><td>{c}</td></tr>" for a,b,c in TEXT)
cg="".join(f'<p class="sep">{a}</p>' if not b else f'<p><span class="who">{a}</span>{html.escape(b)}</p>' for a,b in CG)
secs.append(f'<section><h2>07 包装文本</h2><table><tr><th>项</th><th>一期</th><th>二期 深渊加冕（草案）</th></tr>{rows}</table><h3>剧情CG《加冕》对白（结构对齐一期：相遇段 5 句＋对峙段 2 句）</h3><div class="cg">{cg}</div></section>')
page=f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>提亚马特深渊加冕</title><style>
:root{{--bg:#111;--fg:#eee;--mut:#aaa;--gold:#e8b44a;--card:#1c1a17}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif;padding:16px}}
header,section{{max-width:1400px;margin:0 auto 24px}} section{{background:var(--card);border-radius:10px;padding:14px 16px}}
h1,h2{{color:var(--gold);margin:.2em 0}} .note,.sub{{color:var(--mut)}} .row{{display:flex;gap:12px;flex-wrap:wrap}}
figure{{margin:0;flex:1 1 300px;min-width:0}} figure img{{width:100%;border-radius:6px;display:block}} figure.new img{{outline:2px solid var(--gold)}}
figcaption{{text-align:center;color:var(--mut);font-size:13px}} table{{width:100%;border-collapse:collapse}} td,th{{border-bottom:1px solid #333;padding:6px 8px;text-align:left;vertical-align:top}}
th{{color:var(--gold)}} td:last-child{{color:#ffe2a0}} .cg{{background:#151412;border-radius:8px;padding:8px 12px;outline:1px solid var(--gold)}} .who{{color:var(--gold);margin-right:8px;font-weight:bold}} .sep{{color:var(--mut);text-align:center}}
</style></head><body><header><h1>提亚马特 · 二期「深渊女帝」设计稿</h1><div class="sub">2026-10-16 · 路线＝A 深渊加冕（主图 A_main_v3 已确认）。每件与一期同位图并排对照。未落库。</div></header>{"".join(secs)}</body></html>'''
out=os.path.join(D,"提亚马特二期_深渊女帝_设计稿.html"); open(out,"w",encoding="utf-8").write(page); print(out, os.path.getsize(out)//1024,"KB")
