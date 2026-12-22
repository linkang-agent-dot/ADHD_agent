"""生成本案静态画风对比单文件；原图全量内嵌，浏览器仅等比缩放，不裁切。"""
from pathlib import Path
import base64, hashlib, html, json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
ART = ROOT.parent
OUT = ROOT/'海妖纪念卡_新旧画风对比.html'
refs = [
    ('人形 v2', '人物与游戏CG画风基准', Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\设计稿_v3_加冕\03_human_idle_v2.png')),
    ('第一面 v5', '用户已定《窗边小憩》', ART/'第一面_v5_窗边小憩/FINAL/tiamat_coronation_face1_window_MASTER.png'),
]
pairs = [
    ('私密卡面', '摘冠之后：近景倚榻、金冠置膝、腰腹保持覆盖。', ART/'深渊加冕_v2/face2/tiamat_coronation_face2.png', ROOT/'FINAL/face2_MASTER.png'),
    ('剧情图一', '缠住的发梢：金冠勾住头发，换成独立侧近景。', ART/'深渊加冕_v2/memory1/tiamat_coronation_memory1.png', ROOT/'FINAL/memory1_MASTER.png'),
    ('剧情图二', '借你一会儿：摘冠后将金冠递给玩家，换成正面近景。', ART/'深渊加冕_v2/memory2/tiamat_coronation_memory2.png', ROOT/'FINAL/memory2_MASTER.png'),
]
manifest = []

def pic(title, detail, path, kind=''):
    assert path.is_file(), path
    raw = path.read_bytes()
    manifest.append({'title': title, 'path': str(path), 'sha256': hashlib.sha256(raw).hexdigest()})
    return f'''<figure class="{kind}"><figcaption><strong>{html.escape(title)}</strong><span>{html.escape(detail)}</span></figcaption>
    <div class="art"><img alt="{html.escape(title)}" src="data:image/png;base64,{base64.b64encode(raw).decode()}" /></div></figure>'''

sections = ['<section class="reference"><div class="section-title"><span>画风参照</span><p>脸部特征、红发黑金材质与蓝绿水光以这两张为准。</p></div><div class="pair">'+''.join(pic(*r) for r in refs)+'</div></section>']
for i,(title,desc,old,new) in enumerate(pairs,1):
    sections.append(f'<section id="compare{i}"><div class="section-title"><span>{title}</span><p>{desc}</p></div><div class="pair">'+pic('旧稿', '深渊加冕 v2 · 保留对照', old)+pic('新稿', '窗边系列 · 本轮画风验收通过', new, 'accepted')+'</div></section>')

document = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>金冠之下 新旧画风对比</title>
<style>
:root{color-scheme:dark;--bg:#101b21;--panel:#14252d;--line:#3c4b50;--ink:#edf0e8;--muted:#adc2c6;--gold:#d6b274}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--ink);font-family:"Microsoft YaHei UI","Microsoft YaHei",sans-serif}main{max-width:1120px;margin:auto;padding:44px 34px 36px}header{padding-bottom:27px;border-bottom:1px solid var(--gold)}.eyebrow{color:var(--gold);font-size:13px;letter-spacing:3px}h1{font-family:"SimSun",serif;font-weight:500;font-size:34px;margin:13px 0 15px}header p{max-width:780px;margin:0;color:var(--muted);font-size:15px;line-height:1.9}nav{display:flex;gap:23px;margin-top:18px}a{color:var(--gold);font-size:14px;text-underline-offset:5px}section{padding-top:28px;margin-bottom:16px}.section-title{display:flex;align-items:baseline;gap:20px;margin-bottom:16px}.section-title span{font-size:21px}.section-title p{font-size:13px;line-height:1.7;color:var(--muted);margin:0}.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}figure{margin:0;background:var(--panel);border:1px solid var(--line);padding:15px}figcaption{display:flex;justify-content:space-between;gap:12px;align-items:baseline;min-height:36px}figcaption strong{font-weight:500;font-size:16px}figcaption span{color:var(--muted);font-size:12px}.accepted{border-color:#b3925f}.accepted strong{color:#f5d49f}.art{height:610px;display:flex;align-items:center;justify-content:center;background:#0a1419}img{display:block;width:100%;height:100%;object-fit:contain;object-position:center}.reference .art{height:410px}footer{border-top:1px solid var(--line);padding-top:20px;margin-top:30px;color:var(--muted);font-size:12px;line-height:1.9}@media(max-width:720px){main{padding:24px 12px}h1{font-size:26px}.pair{gap:8px}figure{padding:7px}figcaption{display:block;min-height:61px}figcaption span{display:block;line-height:1.6;margin-top:6px}.art{height:56vw}.reference .art{height:48vw}.section-title{display:block}.section-title p{margin-top:8px}}
</style></head><body><main><header><div class="eyebrow">提亚马特纪念卡</div><h1>金冠之下 · 新旧画风对比</h1><p>本轮采用右侧窗边新稿。已对照人形 v2 和已定第一面，从脸部、材质、配色与水下光色验收通过；私密面与剧情图各自保留不同姿势。所有图片完整展示，左右使用相同尺寸的展示区域，等比缩放。</p><nav><a href="#compare1">私密卡面</a><a href="#compare2">剧情图一</a><a href="#compare3">剧情图二</a></nav></header>
''' + ''.join(sections) + '''<footer>这页用于静态画风对比。图片母版保持原样，左侧旧稿保留作对照；动态和游戏内播放分别验收。新剧情《缠住的发梢》《借你一会儿》各 6 个节点，配置与 16 语言已同步源分支。</footer></main></body></html>'''
OUT.write_text(document,encoding='utf-8')
report={'created_at_utc':datetime.now(timezone.utc).isoformat(),'html':str(OUT),'html_sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),'bytes':OUT.stat().st_size,'images':manifest,'method':'All 8 original PNGs embedded; paired equal CSS frame with object-fit contain; no source image edits, crops or external dependencies.'}
(ROOT/'浏览器画风对比_资源校验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(str(OUT)); print(f'{OUT.stat().st_size/1024/1024:.1f} MiB; 8 embedded originals')
