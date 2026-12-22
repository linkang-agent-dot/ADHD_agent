# Audit demo/index.html (forbidden words, term consistency, x3ui unused files) and rebuild puhui.woff subset
import pathlib, re, subprocess, sys

CASE_DIR = pathlib.Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008')
DEMO_DIR = CASE_DIR / 'demo'
HTML_PATH = DEMO_DIR / 'index.html'
X3UI_DIR = DEMO_DIR / 'assets' / 'x3ui'

raw = HTML_PATH.read_text(encoding='utf-8')

pngs = sorted(p.name for p in X3UI_DIR.glob('*.png'))
unused = [p for p in pngs if p not in raw]
print(f'x3ui PNG count: {len(pngs)}, unused: {unused}')

# Forbidden words across entire file
for w in ['通过', '终版', '全闭环', '0 缺陷', '0缺陷', '验证', '实测', '定稿', '独立盲测', '无阻塞差异']:
    if w in raw:
        print('FORBIDDEN HIT in raw:', w)

# Mixed terminology / planner notes inside game DOM + JS (exclude planner drawer quoting user原话)
before_aside = raw.split('<aside class="review-pane"')[0]
after_aside = raw.split('</aside>')[1]
game_and_js = before_aside + after_aside
for w in ['再抽', '红心月球', '红心 · 月球', '红心·月球', '红心 ×10', '棒球服皮肤', '不设每日免费棒', '保底次数暂定', '纯付费小额']:
    if w in game_and_js:
        print('TERM MIX HIT in game/JS:', w)

# Long digit ID check in visible DOM (exclude script/style)
vis = re.sub(r'<style[\s\S]*?</style>', '', raw)
vis = re.sub(r'<script[\s\S]*?</script>', '', vis)
vis_txt = re.sub(r'<[^>]+>', ' ', vis)
long_ids = re.findall(r'(?<![\d,.])\d{5,}(?![\d,.])', vis_txt)
print('Long 5+ digit IDs in visible DOM:', long_ids)
print('Placeholder {0} hits:', '{0}' in vis_txt)

# Rebuild puhui.woff subset
chars = set(re.findall(r'[^\x00-\x1f\s]', raw))
extra = set('0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ$%.,:;!?+-×·/()（）[]【】—…<>~')
all_chars = ''.join(sorted(chars | extra))
chars_file = CASE_DIR / '_tools' / 'chars.txt'
chars_file.write_text(all_chars, encoding='utf-8')
print(f'Total unique chars for font subset: {len(all_chars)}')

ttf = CASE_DIR / '_tools' / 'AlibabaPuHuiTi-3-55-Regular.ttf'
woff = X3UI_DIR / 'puhui.woff'
r = subprocess.run(
    [sys.executable, '-m', 'fontTools.subset', str(ttf), f'--text-file={chars_file}', '--flavor=woff', f'--output-file={woff}'],
    capture_output=True, text=True
)
print('pyftsubset rc:', r.returncode, r.stderr.strip(), 'woff size:', woff.stat().st_size if woff.exists() else 0)
sys.exit(0 if (not unused and r.returncode == 0) else 1)
