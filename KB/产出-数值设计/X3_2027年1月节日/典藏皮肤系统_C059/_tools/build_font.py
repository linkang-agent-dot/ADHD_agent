import os
from fontTools.subset import main as subset_main

case_dir = r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\典藏皮肤系统_C059'
demo_dir = os.path.join(case_dir, 'demo')
src_ttf = r'C:\x3-project\client\Assets\Res\TextMesh Pro\Fonts\AlibabaPuHuiTi-3-55-Regular.ttf'
out_woff = os.path.join(demo_dir, 'assets', 'x3ui', 'puhui.woff')
out_woff2 = os.path.join(demo_dir, 'assets', 'x3ui', 'puhui.woff2')

chars = set("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz%/×·✦✓｜：，。！？（）()[]+-")
for fn in ('index.html', 'app.js', 'style.css'):
    txt = open(os.path.join(demo_dir, fn), encoding='utf-8').read()
    chars.update(txt)

text_str = ''.join(sorted(c for c in chars if ord(c) >= 32))
txt_file = os.path.join(case_dir, '_tools', '_chars.txt')
open(txt_file, 'w', encoding='utf-8').write(text_str)

subset_main([src_ttf, f'--text-file={txt_file}', '--flavor=woff', f'--output-file={out_woff}'])
try:
    subset_main([src_ttf, f'--text-file={txt_file}', '--flavor=woff2', f'--output-file={out_woff2}'])
    print('woff2:', os.path.getsize(out_woff2))
except Exception as e:
    print('woff2 skipped:', e)
print('woff:', os.path.getsize(out_woff), 'unique chars:', len(text_str))
