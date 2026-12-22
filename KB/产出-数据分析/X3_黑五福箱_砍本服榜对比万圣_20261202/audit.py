# python -X utf8 audit.py → 渲染审计：①关键数字从 ground_truth.json 现算后必须出现在 HTML ②无外链/本机路径图片
#   ③复制到隔离目录 headless 渲染截图（报告渲染.png）④图表数 vs 结论框数
import json, re, shutil, tempfile, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R = Path(__file__).parent
G = json.loads((R / 'ground_truth.json').read_text(encoding='utf-8'))
html = (R / '福箱砍本服榜对比.html').read_text(encoding='utf-8')
B, H = G['bf'], G['hw']
m = lambda x, d=0: f"${x:,.{d}f}"
anchors = [m(B['overall']['arpc'], 2), m(H['overall']['arpc'], 2), f"{B['overall']['payrate']:.1f}%", f"{H['overall']['payrate']:.1f}%",
           m(B['overall']['arppu'], 2), m(H['overall']['arppu'], 2), m(B['head_spend']['top3']), m(H['head_spend']['top3']),
           m(B['head_spend']['top20']), m(H['head_spend']['top20']), m(B['legend_skin']['mean']), m(H['legend_skin']['mean']),
           f"{G['did_head_body']['did_logpts']:+.1f}", f"{G['did'][0]['did_logpts']:+.1f}", f"{G['did'][2]['did_logpts']:+.1f}",
           str(B['overall']['payers']), str(H['overall']['payers']), m(B['overall']['box_rev']), m(H['overall']['box_rev'])]
V = G['v2']
anchors += [f"{V['did_head_ex_top3']['did_logpts']:+.1f}", f"{V['did_head_ex_top3']['head_ex3_chg']:+.1f}%", m(V['paired'][0]['game_hw']), m(V['paired'][0]['game_bf']),
            m(V['head']['hw']['rest_arpu'], 2), m(V['head']['bf']['rest_arpu'], 2), m(V['head_paired']['drop_hw_game']), m(V['head_paired']['drop_bf_game']),
            f"{V['waist_behavior']['hw']['reach_all']['50']:,}", f"{V['waist_behavior']['bf']['reach_all']['50']:,}"]
miss = [a for a in anchors if a not in html]
imgs = re.findall(r'<img[^>]+src="([^"]+)"', html)
bad_img = [s for s in imgs if not s.startswith('data:')]
ext = re.findall(r'(?:src|href)="(https?://[^"]+)"', html)
charts = html.count('<svg'); vcs = html.count('class="vc"'); bigs = html.count('class="bigcon')
res = dict(anchors=len(anchors), missing=miss, img_total=len(imgs), img_not_inline=bad_img, external_refs=ext, svg_charts=charts, vc=vcs, bigcon=bigs)
with tempfile.TemporaryDirectory() as td:
    f = Path(td) / 'isolated.html'; shutil.copy(R / '福箱砍本服榜对比.html', f)
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', headless=True)
            pg = b.new_page(viewport={'width': 1100, 'height': 900})
            pg.goto(f.as_uri()); pg.wait_for_timeout(500)
            res['isolated_render_h1'] = pg.inner_text('h1')
            res['scroll_overflow_x'] = pg.evaluate('document.documentElement.scrollWidth>document.documentElement.clientWidth')
            pg.screenshot(path=str(R / '报告渲染.png'), full_page=True)
            pg.set_viewport_size({'width': 390, 'height': 800}); pg.wait_for_timeout(200)
            res['mobile_overflow_x'] = pg.evaluate('document.documentElement.scrollWidth>document.documentElement.clientWidth')
            b.close()
    except Exception as e:
        res['render_error'] = str(e)
res['passed'] = not miss and not bad_img and not ext and 'render_error' not in res
(R / 'audit_result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(res, ensure_ascii=False, indent=1))
