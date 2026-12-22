"""Build an offline evidence review from Markdown, original frames and prefab positions.

Images are embedded unchanged. The source-coordinate diagram is explicitly diagnostic.
Use --verify to render the final HTML with headless Chromium and check image loading.
"""
import argparse
import base64
import html
import json
import mimetypes
import re
import shutil
import sys
from pathlib import Path


def layout(cache):
    source = json.loads((cache / 'asylum_prefab_nodes.json').read_text(encoding='utf-8'))
    nodes = {n['path']: n for n in source['nodes']}

    def point(path):
        parts = path.split('/')
        x = y = 0.0
        for i in range(1, len(parts)+1):
            t = nodes['/'.join(parts[:i])]['transform']
            # These selected ancestors use identity scale/rotation in this prefab.
            if i < len(parts):
                assert all(abs(t['m_LocalScale'][k]-1) < 0.001 for k in ['x', 'y', 'z'])
            assert abs(t['m_LocalRotation']['w']-1) < 0.001
            x += t['m_LocalPosition']['x']
            y += t['m_LocalPosition']['y']
        return x+353, -y

    base = 'LuckyDrawActivitySub/TopAnchor/top/'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="706" height="1280" viewBox="0 0 706 1280">',
           '<rect width="706" height="1280" fill="#f5f7fa"/>',
           '<g fill="#24364a" stroke="#526b80" font-family="Microsoft YaHei, sans-serif" font-size="21" text-anchor="middle">',
           '<text x="353" y="34" stroke="none" font-size="23">原 prefab 坐标示意 · 非实机截图</text>',
           '<text x="353" y="63" stroke="none" font-size="17">标记中心来自源节点；中文为说明，非原文案</text>']

    def mark(path, label, w=None, h=None):
        x, y = point(path)
        if w:
            scale = nodes[path]['transform']['m_LocalScale']
            w, h = w*scale['x'], h*scale['y']
            out.append(f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w}" height="{h}" rx="5" fill="white"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#526b80"/>')
        out.append(f'<text x="{x:.1f}" y="{y+7:.1f}" stroke="none">{html.escape(label)}</text>')

    mark(base+'m_text_title', '活动标题')
    x, y = point(base+'m_text_time')
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="start" stroke="none" font-size="18">倒计时</text>')
    mark(base+'m_btn_preReward', '预览', 72, 72)
    mark(base+'m_btn_free', '免费箱', 120, 120)
    for i in range(1, 8):
        path = base+f'eggs/s_eggCell{i}'
        x, y = point(path)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="48" fill="white" stroke-dasharray="5 4"/>')
        out.append(f'<text x="{x:.1f}" y="{y+7:.1f}" stroke="none">蛋{i}</text>')
    mark(base+'m_txt_remainDesc', '剩余次数 / 状态')
    mark(base+'m_btn_draw', '敲蛋 / 取消选择', 320, 82)
    x, y = point(base+'skip')
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="start" stroke="none" font-size="18">跳过开蛋动画选项</text>')
    x, y = point(base+'m_Tags/m_day_list')
    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4"/><text x="{x+14:.1f}" y="{y+7:.1f}" text-anchor="start" stroke="none">日期列表起点 → 切换对应礼包</text>')
    mark('LuckyDrawActivitySub/Container/m_info/m_Reward', '礼包内容横向列表')
    mark('LuckyDrawActivitySub/Container/m_info/m_buttons/m_btn_buy', '价格 / 购买', 284, 102)
    out.extend(['<text x="353" y="1250" stroke="none" font-size="17">蛋的虚线圆仅标中心；运行时锚点适配与动画未还原</text>', '</g></svg>'])
    (cache / 'asylum_layout.svg').write_text('\n'.join(out), encoding='utf-8')


def main():
    p = argparse.ArgumentParser(__doc__)
    p.add_argument('doc', type=Path)
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--verify', action='store_true')
    p.add_argument('--title', default='P&S / Last Asylum · 真实流程与UI')
    p.add_argument('--focus', action='append', help='Heading text to capture; repeat as needed')
    args = p.parse_args()
    if (args.cache / 'asylum_prefab_nodes.json').is_file():
        layout(args.cache)
    import markdown
    body = markdown.markdown(args.doc.read_text(encoding='utf-8'), extensions=['tables', 'fenced_code', 'toc'])
    embedded = []

    def embed(match):
        path = Path(html.unescape(match.group(1)))
        if not path.is_absolute():
            path = args.doc.parent / path
        assert path.is_file(), path
        mime = mimetypes.guess_type(str(path))[0] or 'application/octet-stream'
        embedded.append({'path': str(path), 'bytes': path.stat().st_size,
                         'kind': 'video' if mime.startswith('video/') else 'image'})
        return 'src="data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')+'"'

    body = re.sub(r'src="([^"]+)"', embed, body)
    title = args.title
    css = '''
    video{display:block;width:100%;max-width:480px;height:auto;margin:22px auto 32px;background:#101820}
    :root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#f4f3ef;color:#202b36;font:17px/1.8 "Microsoft YaHei",sans-serif}
    main{max-width:1180px;margin:0 auto;background:white;padding:45px 55px 80px}h1{font-size:32px;line-height:1.35}h2{margin-top:56px;border-top:2px solid #dae1e4;padding-top:24px;font-size:25px}h3{margin-top:35px;font-size:21px}p,li{max-width:1050px}strong{color:#1a394c}a{color:#176b84;text-underline-offset:3px}table{border-collapse:collapse;width:100%;font-size:15px;margin:24px 0}th,td{border:1px solid #d9e0e3;padding:11px 13px;text-align:left;vertical-align:top}th{background:#edf4f5}code{font-size:.88em;overflow-wrap:anywhere}img{display:block;max-width:min(100%,480px);height:auto;margin:22px auto 32px;border:1px solid #e0e4e7}li{margin-bottom:10px}nav{padding:12px 0;border-bottom:1px solid #cbd9df;display:flex;gap:24px;flex-wrap:wrap}small{color:#52616d}footer{margin-top:50px;color:#52616d;font-size:14px}@media(max-width:700px){main{padding:22px 17px}body{font-size:16px}h1{font-size:25px}table{display:block;overflow-x:auto}td,th{min-width:120px}}
    '''
    page = '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>'+css+'</style><main><small>竞品节日限定知识库 / 2026-11-17 / 原始证据审阅</small>'+body+'<footer>原视频截图与源布局分开标注。所有图片已内嵌；本文件可离线查看。</footer></main></html>'
    out = args.doc.with_suffix('.html')
    out.write_text(page, encoding='utf-8')
    result = {'html': str(out), 'bytes': out.stat().st_size,
              'embedded_images': [e for e in embedded if e['kind'] == 'image'],
              'embedded_videos': [e for e in embedded if e['kind'] == 'video']}
    if args.verify:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            tab = browser.new_page(viewport={'width': 1440, 'height': 1100}, device_scale_factor=1)
            errors = []
            tab.on('pageerror', lambda e: errors.append(str(e)))
            tab.goto(out.as_uri(), wait_until='load')
            images = tab.locator('img').evaluate_all('(imgs)=>imgs.map(i=>({ok:i.complete&&i.naturalWidth>0,w:i.naturalWidth,h:i.naturalHeight,alt:i.alt}))')
            assert len(images) == len(result['embedded_images']) and all(i['ok'] for i in images), images
            videos = []
            if result['embedded_videos']:
                tab.wait_for_function('Array.from(document.querySelectorAll("video")).every(v=>v.readyState>=1&&v.duration>0)')
                videos = tab.locator('video').evaluate_all('(vs)=>vs.map(v=>({duration:v.duration,width:v.videoWidth,height:v.videoHeight}))')
                assert len(videos) == len(result['embedded_videos'])
                seek = tab.locator('video').first.evaluate('(v)=>new Promise(resolve=>{v.addEventListener("seeked",()=>resolve({time:v.currentTime,ready:v.readyState}),{once:true});v.currentTime=20;})')
                assert seek['ready'] >= 2
                tab.locator('video').first.screenshot(path=str(args.cache / 'review_video_frame_verified.png'))
                videos[0]['seek_check'] = seek
            assert not errors, errors
            assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth')
            tab.screenshot(path=str(args.cache / 'review_top_verified.png'))
            focuses = [(k, f'review_focus_{i+1}_verified.png') for i,k in enumerate(args.focus)] if args.focus else [('新版七天界面', 'review_pns_verified.png'), ('原界面布局', 'review_asylum_verified.png')]
            for keyword, filename in focuses:
                heading = tab.locator('h2,h3').filter(has_text=keyword).first
                heading.scroll_into_view_if_needed()
                tab.evaluate('window.scrollBy(0,-100)')
                tab.screenshot(path=str(args.cache / filename))
            result['verification'] = {'images': images, 'videos': videos, 'page_errors': errors, 'horizontal_overflow': False,
                                      'rendered_path': str(out), 'screenshots': ['review_top_verified.png']+[f for _,f in focuses]}
            isolated = args.cache / 'offline_isolation' / out.name
            isolated.parent.mkdir(exist_ok=True)
            shutil.copyfile(out, isolated)
            tab.goto(isolated.as_uri(), wait_until='load')
            isolated_images = tab.locator('img').evaluate_all('(imgs)=>imgs.map(i=>({ok:i.complete&&i.naturalWidth>0,inline:i.src.startsWith("data:")}))')
            assert len(isolated_images) == len(images) and all(i['ok'] and i['inline'] for i in isolated_images)
            assert not errors, errors
            tab.screenshot(path=str(args.cache / 'review_isolated_verified.png'))
            result['verification']['isolated_copy'] = {'path':str(isolated),'images':isolated_images,'screenshot':'review_isolated_verified.png'}
            browser.close()
    (args.cache / 'review_build_validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
