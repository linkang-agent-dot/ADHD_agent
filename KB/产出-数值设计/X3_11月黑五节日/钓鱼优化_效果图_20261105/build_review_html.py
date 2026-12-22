"""钓鱼优化效果图对比页：单文件 HTML，图片全部 base64 内嵌。"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '钓鱼优化_布局效果图_v1_20261105.html')


def b64(path, max_w=None, q=84):
    im = Image.open(path).convert('RGB')
    if max_w and im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=q)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


STATES = [('idle', '常态'), ('bite', '等待 / 咬钩'), ('catch', '出鱼 → 入篓 → 弹卡'), ('storm', '高级档 · 大雨')]
VERS = {
    'A': ('A 版 · 两侧贴边小图标',
          '今日目标、渔村市集收成左侧贴边小卡（点开展开原面板）；右侧只留 成就礼包 / 精品鱼竿特卖；鱼篓在左下；'
          '开始钓鱼收成底部一条（大按钮居中，鱼饵/海螺/工具小芯片贴两边）。'),
    'B': ('B 版 · 左抽屉 + 右单列',
          '今日目标 + 渔村市集合成左侧抽屉，默认收起只露把手；右侧单列 成就礼包 / 精品鱼竿特卖 / 鱼篓；'
          '开始钓鱼面板整体缩到 82% 贴底；收线转轮缩 90%。'),
}
COV = {('A', 'idle'): 90, ('A', 'bite'): 75, ('A', 'catch'): 85, ('A', 'storm'): 75,
       ('B', 'idle'): 85, ('B', 'bite'): 81, ('B', 'catch'): 80, ('B', 'storm'): 81}


def main():
    o = os.path.join(HERE, 'out')
    pd = os.path.join(HERE, '盘点')
    now = b64(os.path.join(HERE, 'ref', 'st_idle.png'), 360)
    cards = []
    for v, (title, desc) in VERS.items():
        cells = []
        for st, name in STATES:
            a = b64(os.path.join(o, f'{v}_{st}.png'), 540)
            c = b64(os.path.join(o, f'{v}_{st}_无批注.png'), 540)
            cells.append(f'''<figure class="cell"><img class="shot" src="{a}" data-a="{a}" data-c="{c}" alt="{title} {name}">
<figcaption><b>{name}</b><span>水面露出约 {COV[(v, st)]}%</span></figcaption></figure>''')
        cards.append(f'''<section class="ver"><h2>{title}</h2><p class="desc">{desc}</p>
<div class="grid">{''.join(cells)}</div></section>''')
    html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>钓鱼布局效果图</title>
<style>
:root{{--bg:#14161c;--fg:#e9e6df;--mut:#a5a19a;--card:#1d2029;--acc:#f0c35a;--line:#2e3240}}
@media (prefers-color-scheme: light){{:root:not([data-theme="dark"]){{--bg:#f5f2ec;--fg:#1d1b18;--mut:#5d5850;--card:#fff;--acc:#a8721a;--line:#e1dbd0}}}}
:root[data-theme="dark"]{{--bg:#14161c;--fg:#e9e6df;--mut:#a5a19a;--card:#1d2029;--acc:#f0c35a;--line:#2e3240}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 -apple-system,"Microsoft YaHei",sans-serif}}
main{{max-width:1240px;margin:0 auto;padding:20px 16px 60px}}
h1{{font-size:22px;margin:4px 0 6px}} h2{{font-size:18px;margin:0 0 4px;color:var(--acc)}}
.lead{{color:var(--mut);margin:0 0 14px}}
.bar{{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:10px 0 18px}}
button{{background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:8px;padding:6px 12px;cursor:pointer}}
button.on{{border-color:var(--acc);color:var(--acc)}}
.ver{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:0 0 18px}}
.desc{{color:var(--mut);margin:0 0 10px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}
@media (max-width:900px){{.grid{{grid-template-columns:repeat(2,1fr)}}}}
.cell{{margin:0}} .cell img{{width:100%;border-radius:8px;display:block;cursor:zoom-in}}
figcaption{{display:flex;justify-content:space-between;font-size:13px;color:var(--mut);padding:4px 2px}}
figcaption b{{color:var(--fg)}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} @media (max-width:900px){{.two{{grid-template-columns:1fr}}}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:0 0 18px}}
.box img{{width:100%;border-radius:8px}}
table{{border-collapse:collapse;width:100%;font-size:14px}} td,th{{border-bottom:1px solid var(--line);padding:6px;text-align:left;vertical-align:top}}
.now{{display:flex;gap:14px;align-items:flex-start}} .now img{{width:180px;border-radius:8px}}
#zoom{{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;z-index:9}}
#zoom img{{max-height:96vh;max-width:96vw}}
</style></head><body><main>
<h1>X3 钓鱼大师 · 布局优化效果图（2 版 × 4 状态）</h1>
<p class="lead">按讨论记录第 1/3/5/8 条：去掉兑换·图鉴·排行榜入口；按钮贴两边、中间水面占屏 ≥50%；鱼先进篓再弹小卡（新纪录做标签）；高级档大雨氛围。
全部用现役组件（实机帧裁件）拼装，底图 = 现役视频海报；只出图，未改工程。红框是批注，不是游戏 UI。</p>
<div class="bar"><button id="tA" class="on">显示批注</button><button id="tC">隐藏批注</button>
<span class="lead" style="margin:0">点任意图放大</span></div>
<section class="box now"><img src="{now}" alt="现状"><div><h2>现状（11-05 实机）</h2>
<p class="desc">右上 图鉴/排行榜/成就礼包/精品鱼竿特卖 四个按钮，左上今日目标 + 渔村市集两块大面板，底部大开始钓鱼面板，页签里还有鱼币兑换；
钓起后在画面中间直接弹「创造新记录」+ 大卡，鱼没有进篓过程。水面露出约 65%（各版同一口径：海平线以下、扣除顶栏和底部页签后，没被 UI 盖住的面积占比）。</p></div></section>
{''.join(cards)}
<section class="box"><h2>水面效果美术（附）</h2>
<table><tr><th>效果</th><th>来源</th><th>结论</th></tr>
<tr><td>落水涟漪 / 咬钩波纹 / 收线水花 / 出鱼水花</td><td>P2 原版 4 个水面特效（Shuibowen 待机水波纹 / Waterln 吊起水花 / Tiganshuihua 提竿水花 / Jiangchi 僵持水花），10-13 已搬进 X3、10-20 被当未引用资源删掉</td><td>git 历史找回接回（另单在做）；效果图里的水波纹是远航赛波纹圈示意</td></tr>
<tr><td>高级档 水面激烈</td><td>新画 A3 暴雨碎浪白沫层（1024×512 透明、横向无缝）</td><td>见下图中间；水面层盖在角色视频上面，接入时角色/码头处要挖空</td></tr>
<tr><td>高级档 大雨</td><td>KVK 现役雨粒子 Fx_Kvk_Rain（要出 UI 层版本，已记待办）</td><td>效果图用 AI 氛围整图示意</td></tr>
<tr><td>常态整片海面流动（A1）</td><td>P2 只有局部水波</td><td>可选，先看 P2 特效实机再定</td></tr></table>
<p></p><img src="{b64(os.path.join(pd, 'A3试叠_普通档vs碎浪层vsAI氛围.jpg'), 1200)}" alt="A3 试叠">
<div class="two" style="margin-top:12px"><figure class="cell"><img src="{b64(os.path.join(pd, 'P2原版水波贴图.jpg'), 600)}" alt="P2 原版水波贴图"><figcaption><b>P2 原版水波贴图（白色特效遮罩，无画风）</b></figcaption></figure>
<figure class="cell"><img src="{b64(os.path.join(pd, '复用试叠_左现状_右远航赛流动层+波纹圈.jpg'), 600)}" alt="远航赛试叠"><figcaption><b>远航赛流动层试叠：浅海焦散网格不适配夜海，只用波纹圈</b></figcaption></figure></div>
</section>
<section class="box"><h2>待用户挑 / 待定</h2><ul>
<li>A / B 选哪版（也可混搭：如 A 的贴边小卡 + B 的抽屉）。</li>
<li>入篓动画时长；跳过动画=直接弹卡（已按讨论记录画）。</li>
<li>高级档门槛品质、进度条加难参数（讨论记录第 8 条待定）。</li>
<li>被移出的 兑换 / 图鉴 / 排行榜 挂在哪个页签（讨论记录第 1 条待定），效果图未画该页签。</li></ul></section>
</main><div id="zoom"><img alt=""></div>
<script>
const shots=[...document.querySelectorAll('img.shot')];
function mode(m){{shots.forEach(i=>i.src=i.dataset[m]);document.getElementById('tA').classList.toggle('on',m==='a');document.getElementById('tC').classList.toggle('on',m==='c');}}
document.getElementById('tA').onclick=()=>mode('a');document.getElementById('tC').onclick=()=>mode('c');
const z=document.getElementById('zoom');document.querySelectorAll('main img').forEach(i=>i.onclick=()=>{{z.firstElementChild.src=i.src;z.style.display='flex'}});z.onclick=()=>z.style.display='none';
</script></body></html>'''
    open(OUT, 'w', encoding='utf-8').write(html)
    print(OUT, round(os.path.getsize(OUT) / 1e6, 2), 'MB')


if __name__ == '__main__':
    main()
