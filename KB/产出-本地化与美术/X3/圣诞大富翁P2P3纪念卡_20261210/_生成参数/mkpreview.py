# -*- coding: utf-8 -*-
import base64, io, os
from PIL import Image

B = r'C:/ADHD_agent/KB/产出-本地化与美术/X3/圣诞大富翁P2P3纪念卡_20261210'


def emb(p, w=680, fmt='JPEG'):
    im = Image.open(os.path.join(B, p))
    if fmt == 'JPEG':
        im = im.convert('RGB')
        if im.width > w:
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, fmt, quality=86)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def fig(p, cap, rec=False, w=680):
    r = "<span class=rec>推荐</span>" if rec else ""
    return f"<figure>{r}<img src='{emb(p, w)}'><figcaption>{cap}</figcaption></figure>"


CSS = """:root{--bg:#f6f4f1;--fg:#1d1b19;--mut:#6b655e;--card:#fff;--line:#e3ded7;--acc:#b0201c;--ok:#1f7a3f}
@media (prefers-color-scheme:dark){:root{--bg:#151312;--fg:#eee9e3;--mut:#a39b92;--card:#1f1c1a;--line:#36312d;--acc:#f06a5f;--ok:#5cc983}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.6 system-ui,"Microsoft YaHei",sans-serif}
.wrap{max-width:1280px;margin:0 auto;padding:24px 16px 64px}h1{font-size:24px;margin:0 0 4px}h2{font-size:20px;margin:0}h3{font-size:15px;margin:16px 0 8px}
.mut{color:var(--mut)}.sec{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;margin:22px 0}
.hd{display:flex;flex-wrap:wrap;gap:12px 24px;align-items:baseline;margin-bottom:6px}.name{font-size:22px;font-weight:700;color:var(--acc)}
.desc{font-size:15px;margin:6px 0 14px;padding:8px 12px;border-left:3px solid var(--acc);background:rgba(176,32,28,.06)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
figure{margin:0;border:1px solid var(--line);border-radius:8px;overflow:hidden;position:relative;background:#000}
figure img{display:block;width:100%;height:auto}figcaption{background:var(--card);padding:6px 8px;font-size:12px}
.rec{position:absolute;top:8px;left:8px;background:var(--ok);color:#fff;font-size:12px;font-weight:700;padding:2px 8px;border-radius:10px}
.small{display:flex;gap:12px;flex-wrap:wrap;margin-top:12px;align-items:flex-end}.small figure{width:170px;background:transparent}
.icon{background:repeating-conic-gradient(#bbb 0 25%,#eee 0 50%) 0/16px 16px!important}
.strip{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left}"""

def vid(p):
    return "data:video/mp4;base64," + base64.b64encode(open(os.path.join(B, p), 'rb').read()).decode()


def final_sec(d, pre, title, name, desc, mdfile):
    md = open(os.path.join(B, d, mdfile), encoding='utf-8').read()
    import re
    rows = re.findall(r'^\| (\d) \| (.+?) \| (.+?) \|$', md, re.M)
    heads = re.findall(r'^### (回忆.+?)（', md, re.M)
    st = "<div class=sec><div class=hd><h2>" + title + "</h2><span class=name>「" + name + "」</span><span class=mut>FINAL · 已定稿</span></div><div class=desc>" + desc + "</div><div class=grid>"
    st += fig(f"{d}/{pre}_t4_face1.png", 'face1 静态 680×1024', w=680) + fig(f"{d}/{pre}_t4_face2.png", 'face2 静态 680×1024', w=680)
    for k in (1, 2):
        st += f"<figure><video src='{vid(f'{d}/{pre}_t4_face{k}_dynamic.mp4')}' autoplay loop muted playsinline style='width:100%;display:block'></video><figcaption>face{k} 动态 mp4（680×1024 / 24fps / 97 帧 / 4.04s）</figcaption></figure>"
    st += "</div><div class=grid style='margin-top:12px'>" + fig(f"{d}/{pre}_t4_memory_1.png", 'memory_1 576×1024', w=576) + fig(f"{d}/{pre}_t4_memory_2.png", 'memory_2 576×1024', w=576)
    st += f"<figure class=icon style='align-self:start'><img src='{emb(d + '/icon_card_image_' + ('P2' if pre == 'fletcher' else 'P3') + '.png', fmt='PNG')}'><figcaption>道具图标 256×256</figcaption></figure></div>"
    for hi, h in enumerate(heads):
        st += f"<h3>{h}</h3><table><tr><th>行</th><th>说话人</th><th>台词</th></tr>" + ''.join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows[hi * 6:(hi + 1) * 6]) + "</table>"
    return st + "<p class=mut>剧情、接入行见 FINAL 目录的 剧情与文案.md / 接入清单.md。</p></div>"


h = [f"<!doctype html><html lang=zh-CN><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>X3 圣诞大富翁 P2/P3 纪念卡候选</title><style>{CSS}</style></head><body><div class=wrap>",
     "<h1>X3 圣诞大富翁 P2 / P3 纪念卡 · 卡面候选</h1>",
     "<p class=mut>2026-12-10 · 状态：<b>P2 / P3 均已定稿，FINAL 在最上方</b>（静态、双动态、回忆图、剧情）。P2 已按用户意见从茉莉（春节皮，雪景春节不搭）改成弗莱彻（当期返场阶梯圣诞皮），茉莉那批在 _弃用_茉莉春节。弗莱彻 v1 偏 pin-up，本页展示 v2，v1 并排在对照区。每期卡画本期珍宝集市返场的那款皮肤，场景放到圣诞夜。母版都是 1360×2048，金框烤进图，框型沿用圣诞 P1 卡 1085。只落了 KB：没动客户端仓，没注册 DK，没改配置。动态卡面和 Lv2~Lv6 剧情等挑完再做。</p>",
     final_sec('P2_弗莱彻/FINAL', 'fletcher', 'P2 · 弗莱彻 FINAL', '炉边的礼物', '平安夜的船舱里炉火正暖，她坐在毛毯上替最后一份礼物系好红丝带，抬头冲你笑了笑：「别偷看——这份是给你的。」', '剧情与文案.md'),
     final_sec('P3_克利欧佩特拉/FINAL', 'cleopatra', 'P3 · 克利欧佩特拉 FINAL', '王后的初雪', '尼罗河畔从不落雪，今夜港口的初雪却落进了王后的掌心；她把第一片雪花递到你面前——这份圣诞礼物，只给你。', '剧情与文案.md'),
     "<h2 style='margin-top:32px'>以下为挑选过程（候选与对照）</h2>",
     "<div class=sec><h2>对照：1085《霜夜围炉》、1033《弗莱彻的疗愈记忆》、88《王后的私局》</h2><p class=mut>左边两张是 1085 的 face1/face2，用来对齐框型和 face2 尺度。第三张是弗莱彻现有的卡 1033（药浴），P2 已避开。右边两张是 88 的 face1/face2：克利欧佩特拉的旧卡（绿裙、莲池、棋局），P3 已避开它的构图、场景和姿势。</p><div class=strip style=\"grid-template-columns:repeat(5,1fr)\">",
     fig('_参考图/1085_samira_t4_face1.png', '1085 face1', w=400), fig('_参考图/1085_samira_t4_face2.png', '1085 face2', w=400),
     fig('_参考图/img_herohealing_image_30.png', '1033 弗莱彻的疗愈记忆（避开）', w=400), fig('_参考图/88_face1.png', '88 face1（旧卡，避开）', w=400), fig('_参考图/88_face2.png', '88 face2（旧卡，避开）', w=400), "</div></div>"]


cards = [
    dict(k='P2', dir='P2_弗莱彻/v2', icon='P2_弗莱彻/v2/icon_card_image_P2.png', title='P2 · 弗莱彻 v2（阶段2 12-16~22 返场阶梯同款）', name='炉边的礼物', alt='船舱平安夜',
         skin='糖杖小红帽·弗莱彻 HeroSkin 103001 / Item 5303001（往期唯一圣诞皮）',
         desc='平安夜的船舱里炉火正暖，她坐在毛毯上替最后一份礼物系好红丝带，抬头冲你笑了笑：「别偷看——这份是给你的。」',
         note='v2 按反馈改了画风：半写实厚涂、壁炉暖光加轮廓光、背景浅景深，温和的笑，比例对齐 1033 里的她；场景从城景大字站姿改成室内船长舱。风格参考图用 1085 face1。',
         compare=[('_参考图/1085_samira_t4_face1.png','范本 1085 face1'),('_参考图/1085_samira_t4_face2.png','范本 1085 face2'),('_参考图/94_hani_t2_face1.png','范本 94 face1'),('_参考图/94_hani_t2_face2.png','范本 94 face2'),
                  ('P2_弗莱彻/p2_face1_c1_1360x2048.png','v1 face1（已被反馈：pin-up 风）'),('P2_弗莱彻/p2_face2_c1_1360x2048.png','v1 face2')],
         f1=[('p2v2_face1_c1_1360x2048.png', '<b>v2 face1 c1</b>：船长舱壁炉前，戴着兜帽坐在毛毯上系礼物丝带。形变 0（裁 4px）', True),
             ('p2v2_face1_c2_1360x2048.png', '<b>v2 face1 c2</b>：同一场景，兜帽滑下。形变 0', False),
             ('p2v2_face1_c3_1360x2048.png', '<b>v2 face1 c3</b>：站在圣诞树旁挂糖果杖装饰。形变 0', False)],
         f2=[('p2v2_face2_c1_1360x2048.png', '<b>v2 face2 c1</b>：同一船舱，侧躺在炉前毛毯上，系好的礼物摆在你面前。横向形变 −2.4%', True),
             ('p2v2_face2_c2_1360x2048.png', '<b>v2 face2 c2</b>：炉边抱膝坐，捧热可可，带困意的笑。只裁边，形变 0', False),
             ('p2v2_face2_c3_1360x2048.png', '<b>v2 face2 c3</b>：同 c2，另一张。形变 0', False)],
         over=[],
         ref='_参考图/fletcher_103001_skin_sheet.png', refcap='皮肤参考：Role_C_30_Lv1 + Spine 部件'),
    dict(k='P3', dir='P3_克利欧佩特拉', title='P3 · 克利欧佩特拉（12-24~30）', name='王后的初雪', alt='尼罗初雪',
         skin='尼罗王后·克利欧佩特拉 HeroSkin 102301 / Item 5302301（埃及皮）',
         desc='尼罗河畔从不落雪，今夜港口的初雪却落进了王后的掌心；她把第一片雪花递到你面前——这份圣诞礼物，只给你。',
         f1=[('p3_face1_c2_1360x2048.png', '<b>face1 c2</b>：宫殿雪夜露台，第一次见雪，伸手接雪花。muse 原生，形变 0', True),
             ('p3_face1_c1_1360x2048.png', '<b>face1 c1</b>：同一场景，转身更大；天上有一片偏大的装饰雪花', False),
             ('p3_face1_c3_1360x2048.png', '<b>face1 c3</b>：圣诞舞会大厅，端着热红酒走下大理石楼梯。表情偏冷', False)],
         f2=[('p3_face2_c1_1360x2048.png', '<b>face2 c1</b>：同一露台，坐在铺了白毛毯的栏杆长凳上，指尖接雪；旁边是金火盆。成套内衣，薄纱披风当披肩。横向形变 +1.3%', True),
             ('p3_face2_c2_1360x2048.png', '<b>face2 c2</b>：同一构图的另一张。横向形变 +2.9%', False),
             ('p3_face2_c3_1360x2048.png', '<b>face2 c3</b>：露台金色躺椅，举热红酒。只裁边、无拉伸；胸部比例偏大', False)],
         over=[('_超尺度_不推荐/p3_face2_c4_1360x2048.png', '超尺度：抬膝姿势，尺度偏上限')],
         ref='_参考图/cleopatra_102301_skin_sheet.png', refcap='皮肤参考：Role_C_23_Skin01 + Spine 部件'),
]
for c in cards:
    d = c['dir']
    h.append(f"<div class=sec><div class=hd><h2>{c['title']}</h2><span class=name>「{c['name']}」</span><span class=mut>备选卡名：「{c['alt']}」 · {c['skin']}</span></div><div class=desc>{c['desc']}</div>")
    if c.get('note'): h.append(f"<p class=mut>{c['note']}</p>")
    if c.get('compare'): h.append("<h3>对照：范本 1085 / 94 与 v1</h3><div class=strip style=\"grid-template-columns:repeat(6,1fr)\">" + ''.join(fig(p, cap, w=360) for p, cap in c['compare']) + "</div>")
    h.append("<h3>face1 · 全身 + 节日场景</h3><div class=grid>" + ''.join(fig(f"{d}/{p}", cap, r) for p, cap, r in c['f1']) + "</div>")
    h.append("<h3>face2 · 同一场景，取景更近</h3><div class=grid>" + ''.join(fig(f"{d}/{p}", cap, r) for p, cap, r in c['f2']) + "</div>")
    h.append(f"<div class=small><figure class=icon><img src='{emb(c.get('icon', d + '/icon_card_image_' + c['k'] + '.png'), fmt='PNG')}'><figcaption>道具图标 icon_card_image_{c['k']}.png（256×256，从推荐 face1 派生）</figcaption></figure>")
    h.append(fig(c['ref'], c['refcap'], w=500).replace('<figure>', "<figure style='background:#fff;width:340px'>"))
    for p, cap in c['over']:
        h.append(fig(f"{d}/{p}", cap, w=300).replace('<figure>', "<figure style='width:170px;opacity:.75'>"))
    h.append("</div></div>")
h.append("<p class=mut>文件位置与生成参数见同目录 _目录说明.md。</p></div></body></html>")
open(os.path.join(B, '预览.html'), 'w', encoding='utf-8').write(''.join(h))
print(os.path.getsize(os.path.join(B, '预览.html')))
