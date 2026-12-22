# -*- coding: utf-8 -*-
"""把多语 ogg 放进 HeroClubQte/{skin}/voice/{lang}/，.meta 照 voice/cn 同类文件生成新 GUID。
用法：python place_voice4.py <WT> <skin> <game_voice 源目录(含 en/ru/de/fr 子目录)>"""
import io, os, re, shutil, sys, uuid
WT, SKIN, SRC = sys.argv[1:4]
V = os.path.join(WT, r'client\Assets\Res\Audio\HeroClubQte', SKIN, 'voice')
tpl_dir = io.open(os.path.join(V, 'cn.meta'), encoding='utf-8', newline='').read()
tpl_ogg = io.open(os.path.join(V, 'cn', 'line_01.ogg.meta'), encoding='utf-8', newline='').read()
def meta(t, dst):
    assert not os.path.exists(dst), dst
    io.open(dst, 'w', encoding='utf-8', newline='').write(re.sub(r'guid: [0-9a-f]{32}', 'guid: ' + uuid.uuid4().hex, t, count=1))
cn = sorted(f for f in os.listdir(os.path.join(V, 'cn')) if f.endswith('.ogg'))
for lang in ('en', 'ru', 'de', 'fr'):
    s = os.path.join(SRC, lang); d = os.path.join(V, lang)
    files = sorted(f for f in os.listdir(s) if f.endswith('.ogg'))
    assert files == cn, (lang, files, cn)
    os.makedirs(d); meta(tpl_dir, d + '.meta')
    for f in files:
        shutil.copy2(os.path.join(s, f), os.path.join(d, f)); meta(tpl_ogg, os.path.join(d, f + '.meta'))
    print(lang, files)
