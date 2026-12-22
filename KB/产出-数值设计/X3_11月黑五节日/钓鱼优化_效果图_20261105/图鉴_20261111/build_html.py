"""把 out/ 下的图鉴效果图打包成单文件 HTML（图片 base64 内嵌）。用法：python -X utf8 build_html.py"""
import base64
import io
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = r'C:\x3-project\AIDocs\fishing-game\resource-cleanup-20261020\runtime\screenshots\03-atlas-112422474651.png'


def b64(p):
    buf = io.BytesIO()
    Image.open(p).convert('RGB').save(buf, 'JPEG', quality=88)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def out(name):
    return os.path.join(HERE, 'out', name)


IMGS = [('现役实机（10-20，两渔场 / 旧 4 档里程碑）', REF), ('效果图 · 图鉴页（按现行配置）', out('atlas_01_图鉴页.png')),
        ('效果图 · 图鉴页（无批注）', out('atlas_01_图鉴页_无批注.png'))]
CSS = '''
:root{--bg:#f6f1e7;--fg:#3b2a1a;--card:#fffaf0;--line:#d9c9a8;--warn:#a8321e}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1d1813;--fg:#efe3cf;--card:#2a221a;--line:#4a3c2c;--warn:#ff8a70}}
:root[data-theme="dark"]{--bg:#1d1813;--fg:#efe3cf;--card:#2a221a;--line:#4a3c2c;--warn:#ff8a70}
body{margin:0;background:var(--bg);color:var(--fg);font-family:"Microsoft YaHei","PingFang SC",sans-serif;line-height:1.6}
main{max-width:1180px;margin:0 auto;padding:16px} h1{font-size:22px;margin:8px 0} h2{font-size:17px;margin:20px 0 8px}
.row{display:flex;gap:14px;flex-wrap:wrap} figure{margin:0;flex:1 1 300px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px}
figure img{width:100%;height:auto;display:block;border-radius:4px} figcaption{font-size:13px;margin-top:6px}
ul{padding-left:20px} .warn{color:var(--warn);font-weight:600} code{font-size:12px}
'''
BODY = '''
<h1>钓鱼 3749 · 图鉴页效果图（2026-11-11）</h1>
<p>底图是现役图鉴页实机截图，结构、底板、按钮、字号都不动，只替换按现行配置会变化的内容；新拼的部分在图上用黄框标「拼装 / 配置驱动」。</p>
<ul>
<li><b>渔场页签</b>只剩「幽蓝深渊」（本期只开 21760002，页签按配置生成）。</li>
<li><b>鱼格</b>：幽蓝深渊 32 种，按 DisplayOrder 排，图标为各鱼真实贴图。已钓到显示鱼；未钓到显示问号占位（现役 <code>Item/None</code>，这里是示意）。红点表示该鱼首钓奖励还没领。</li>
<li><b>收集进度</b> x/32；<b>里程碑 10 档</b>：集 2/4/6/8/12/16/20/22/24/28 种（!5327 e6fddceae19），共发万能传奇信物 30、纪念卡 6。条子可横向滑动，10 档全列见下方第二张图。</li>
<li><b>首次钓到返饵</b>：右页鱼图右上的礼包 = 该鱼首钓奖励，按品质返鱼饵：普通 3、稀有 5、史诗 10、传说 20，单场合计 196。</li>
<li class="warn">每档只有一个奖励格，只显示奖励组第 1 项；28 种档已把纪念卡排到第 1 位（69ba4b9ea94），条子上露「纪念卡×2」，信物×6 领奖时一起到账。16 / 24 种档本来只有纪念卡一项。</li>
</ul>
'''


def main():
    figs = ''.join(f'<figure><img src="{b64(p)}" alt="{c}"><figcaption>{c}</figcaption></figure>' for c, p in IMGS)
    html = (f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>钓鱼图鉴效果图</title><style>{CSS}</style></head><body><main>{BODY}<div class="row">{figs}</div>'
            f'<h2>里程碑 10 档全列</h2><figure><img src="{b64(out("atlas_02_里程碑10档全列.png"))}" alt="里程碑10档"></figure>'
            f'<h2>幽蓝深渊 32 种（品质 + 首钓返饵）</h2><figure><img src="{b64(out("atlas_03_幽蓝深渊32种.png"))}" alt="32种鱼"></figure>'
            '<p style="font-size:12px">生成：<code>build_atlas.py</code> → <code>build_html.py</code>。素材：实机截图 03-atlas、各鱼 Item.DKIcon 贴图、'
            '52003 信物图标 Img_Hero_Token_gold、纪念卡 180112 图标 icon_card_image_101（!5350）、品质底 DK_Bg_CM_Item4。</p></main></body></html>')
    p = os.path.join(HERE, '钓鱼3749_图鉴页效果图_20261111.html')
    io.open(p, 'w', encoding='utf-8').write(html)
    print(p, os.path.getsize(p) // 1024, 'KB')


if __name__ == '__main__':
    main()
