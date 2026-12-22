r"""鉴赏家手册（X3 节日集卡册 BP）可交互网页原型 构建脚本 —— 把素材压缩后 base64 内嵌进单文件 HTML。
运行：python build_handbook.py   → 同目录 鉴赏家手册_原型_v1.html（单文件可转发）
素材：UI agent 包装件 ..\美术_包装v1\ ；藏品占位图 = 现役 X3 集卡 CardCollectionV2（节日新藏品待美术）；道具图标 = X3 ItemIcons。"""
import base64, io, os, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, '..', '美术_包装v1')
CC = r'C:\x3-project\client\Assets\Res\UI\Spirits\CardCollectionV2'
ICON = r'C:\x3-project\client\Assets\Res\UI\Spirits'

def b64(path, size=None, fmt='PNG', q=82):
    im = Image.open(path)
    im = im.convert('RGBA') if fmt == 'PNG' else im.convert('RGB')
    if size: im.thumbnail(size, Image.LANCZOS)
    buf = io.BytesIO()
    if fmt == 'PNG':
        im.save(buf, 'PNG', optimize=True); mime = 'png'
    else:
        im.save(buf, 'JPEG', quality=q); mime = 'jpeg'
    return f'data:image/{mime};base64,' + base64.b64encode(buf.getvalue()).decode()

IMG = {
    'bg': b64(os.path.join(ART, 'festival_fullscreen_bg_v2.png'), (1080, 1920), 'JPEG', 78),
    'page': b64(os.path.join(ART, 'festival_page_inner.png'), (512, 512), 'JPEG', 80),
    'cover': b64(os.path.join(ART, 'festival_cover_bg.png'), (376, 480)),
    'header': b64(os.path.join(ART, 'festival_header_panel.png'), (1041, 282)),
    'tabL': b64(os.path.join(ART, 'festival_tab_light.png'), (180, 200)),
    'tabD': b64(os.path.join(ART, 'festival_tab_dark.png'), (180, 200)),
    'grand': b64(os.path.join(ART, 'festival_grand_decoration.png'), (300, 300)),
    'chest': b64(os.path.join(ART, 'festival_chest_blackgold.png'), (160, 160)),
    'emblem': b64(os.path.join(ART, 'festival_emblem.png'), (220, 220)),
    'gem': b64(os.path.join(ICON, 'ItemIconsHigh', 'icon_global_gem.png'), (96, 96)),
    'wine': b64(os.path.join(ICON, 'ItemIconsHigh', 'icon_item_drawcard.png'), (96, 96)),
    'select': b64(os.path.join(ICON, 'ItemIcons', 'icon_item_growthbox_select.png'), (96, 96)),
    'pk1': b64(os.path.join(CC, 'pack_230003.png'), (96, 96)),
    'pk2': b64(os.path.join(CC, 'pack_230004.png'), (96, 96)),
    'pk3': b64(os.path.join(CC, 'pack_230005.png'), (96, 96)),
    'pick': b64(os.path.join(CC, 'self_select_card_pack_icon_transparent.png'), (96, 96)),
}
CH = [  # 章名, 主题图, 藏品占位套, 页面色调
    ('丰收晚宴', 'festival_theme_feast.png', 'baking', 'warm'),
    ('秋收集市', 'festival_theme_market.png', 'harvest', 'warm'),
    ('炉火团聚', 'festival_theme_hearth.png', 'tavern', 'warm'),
    ('黑金集市', 'festival_theme_bfmarket.png', 'antique', 'gold'),
    ('黑金珍藏', 'festival_theme_bftreasure.png', 'pirate_treasure', 'gold'),
    ('黑金之夜', 'festival_theme_bfnight.png', 'cocktail_bar', 'gold'),
]
chapters = []
for i, (name, theme, cc, tone) in enumerate(CH):
    chapters.append({'name': name, 'tone': tone,
                     'theme': b64(os.path.join(ART, theme), (240, 240)),
                     'items': [b64(os.path.join(CC, f'img_card_v2_{cc}_{k}.png'), (150, 150)) for k in range(1, 10)]})
tpl = open(os.path.join(HERE, 'handbook_template.html'), encoding='utf-8').read()
html = tpl.replace('/*__IMG__*/', 'const IMG=' + json.dumps(IMG) + ';').replace('/*__CH__*/', 'const CH_ART=' + json.dumps(chapters) + ';')
out = os.path.join(HERE, '鉴赏家手册_原型_v1.html')
open(out, 'w', encoding='utf-8').write(html)
print(out, round(len(html) / 1e6, 2), 'MB')
