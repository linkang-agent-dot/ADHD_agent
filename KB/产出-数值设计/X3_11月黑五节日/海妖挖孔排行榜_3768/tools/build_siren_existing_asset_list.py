"""Render the approved existing-asset hookup list; never generate or install media."""
from pathlib import Path
import base64
import html
import io
import json
import subprocess
from PIL import Image

ROOT = Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\普通紫色_高级橙色_20261030\已有成品接入_20261102')


def thumbnail(item, side):
    path = Path(item[side + '_file'])
    if item['slot'] != '头像':
        target = ROOT / '缩略图' / (item['slot'] + '_' + side + '.png')
        target.parent.mkdir(exist_ok=True)
        if not target.exists():
            info = json.loads(subprocess.check_output(
                ['ffprobe', '-v', 'error', '-show_format', '-of', 'json', str(path)], encoding='utf-8'))
            at = float(info['format']['duration']) / 2
            subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(at), '-i', str(path),
                            '-frames:v', '1', '-y', str(target)], check=True)
        path = target
    image = Image.open(path).convert('RGBA')
    image.thumbnail((220, 220), Image.Resampling.LANCZOS)
    output = io.BytesIO()
    image.save(output, format='WEBP', quality=90)
    return 'data:image/webp;base64,' + base64.b64encode(output.getvalue()).decode()


def main():
    data = json.loads((ROOT / '接入清单.json').read_text(encoding='utf-8'))
    rows = []
    for item in data['items']:
        if item['new_DK']:
            old_label = '一期紫夜迷航资源'
            new_label = item['source_note']
            left = f'<img src="{thumbnail(item, "old")}" alt="{item["slot"]}主线现用缩略图"><span>{old_label}</span>'
            right = f'<img src="{thumbnail(item, "new")}" alt="{item["slot"]}已有成品缩略图"><span>{html.escape(new_label)}</span>'
        else:
            left = '<span>空值，回退本体</span>'
            right = '<span>保持空值，与一期一致<br><small>不新增卡面／全身图</small></span>'
        rows.append(f'<tr><th>{item["slot"]}</th><td><div class="asset">{left}</div></td>'
                    f'<td class="arrow">→</td><td><div class="asset">{right}</div></td></tr>')
    document = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>深渊加冕已有成品接入清单</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f3ef;color:#242720;font:16px/1.5 "Microsoft YaHei",sans-serif}
main{max-width:1100px;margin:32px auto;padding:30px;background:white}h1{font-size:28px;margin:0 0 10px}
p{margin:8px 0 20px;color:#5b6056}.status{padding:12px 16px;background:#fff5db;border-left:4px solid #b28b35}
table{width:100%;border-collapse:collapse}thead{background:#ecede6}th,td{text-align:left;padding:12px;border-bottom:1px solid #dedfd7}
tbody th{width:120px;font-weight:500}.arrow{width:34px;padding:0;color:#947020;font-size:24px}
.asset{display:flex;align-items:center;gap:16px;min-height:108px}.asset img{width:108px;height:108px;object-fit:contain;background:#e9eae4}
small{color:#73786d}footer{margin-top:20px;font-size:14px;color:#666b61}@media(max-width:720px){main{margin:0;padding:16px}h1{font-size:24px}th,td{padding:8px}.asset{display:block;font-size:13px}.asset img{width:94px;height:94px;display:block;margin-bottom:6px}tbody th{width:68px}}
</style><main><h1>深渊加冕：已有成品接入清单</h1>
<p>这次接入此前已做好的资源。每行左侧是 df11 当前配置使用的内容，右侧是本次接上的已有成品。</p>
<p class="status">修正后的分支待实机确认；图片为资源缩略图。今天新生成的强化片与静态图均未采用。</p>
<table><thead><tr><th>槽位</th><th>df11 当前使用</th><th></th><th>本次接入的已有成品</th></tr></thead><tbody>'''
    document += ''.join(rows)
    document += '''</tbody></table><footer>海兽模型 SeaDragon3 沿用，不改。普通版、一期资源及 650／1200／2400 门槛保持。<br>
人形待机保留已确认的 v5；卡面与全身按一期空值回退规则保留。MR !4878 继续 WIP。</footer></main></html>'''
    target = ROOT / '深渊加冕_已有成品接入清单.html'
    target.write_text(document, encoding='utf-8')
    print(target, target.stat().st_size)


if __name__ == '__main__':
    main()
