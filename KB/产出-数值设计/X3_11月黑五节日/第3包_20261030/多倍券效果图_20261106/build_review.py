"""Rebuild the coupon visual review from the retained image candidates only."""
from pathlib import Path
import html
import json
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / '多倍券效果图_待补全_单文件.html'
INLINE = Path('C:/ADHD_agent/KB/方法论/tools/html_inline_assets.py')


def picture(path, label, icon=False):
    path = ROOT / path
    if not path.is_file():
        return '<p class="pending">此图正在生成。</p>'
    src = html.escape(path.relative_to(ROOT).as_posix(), quote=True)
    kind = ' class="icon"' if icon else ''
    return f'<img{kind} src="{src}" alt="{html.escape(label)}" loading="eager">'


def card(title, note, path, original=None, icon=False):
    body = f'<article><h3>{title}</h3><p>{note}</p>'
    body += picture(path, title, icon)
    if original:
        body += '<details><summary>展开原生实机底图对照</summary>'
        body += picture(original, '原生实机底图') + '</details>'
    return body + '</article>'


cards = [
    card('04A · 异国美酒礼包｜有券可用',
         '仅新增「可用双倍券」提示。货架仍显示基础数量 ×10，价格 $19.99 与现役按钮保留。',
         'candidates/04_礼包提示/04_异国美酒_可用双倍券.png',
         'refs/pack_11600_原生实机.webp'),
    card('04B · 地牢药水包｜有券可用',
         '沿用同款提示。基础数量、$2.99、剩余购买次数与现役关闭键保留。两包均为候选白名单，尚未落正式配置。',
         'candidates/04B_地牢礼包提示/04B_地牢药水包_可用双倍券.png',
         'refs/pack_4903007_原生实机.webp'),
    card('05A · 道具 tips｜查看双倍券说明',
         '复用米色 tips 与深棕字体。蓝金券面「×2」表示倍率，右下角「×1」表示道具数量。此处借阶段奖励场景演示 tips，不代表投放渠道已定。',
         'candidates/05_券道具说明/05_双倍券_道具图标与tips_候选2.png',
         'refs/原生道具tips_实机.png'),
    card('05B · 券图标｜独立查看',
         '与 tips 中的蓝金票券保持同一方向；此图仅供选定外观，尚未注册进游戏。',
         'candidates/05B_券图标/05B_礼包双倍券_图标候选.png', icon=True),
]

source = '''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>3740 多倍券 · 第0步效果图（待补全）</title>
<style>
:root{color-scheme:light;--ink:#302a22;--muted:#71685c;--line:#d9cebb;--paper:#f5f1e8}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 'Microsoft YaHei',sans-serif}
main{max-width:1120px;margin:auto;padding:36px 28px 60px}header{border-top:5px solid #866434;padding:22px 0 24px}
.eyebrow{font-size:14px;letter-spacing:2px;color:var(--muted)}h1{font-size:34px;line-height:1.3;margin:8px 0 16px}
h2{font-size:24px;margin:36px 0 18px}h3{font-size:20px;margin:0 0 12px}p{margin:0 0 18px}
.notice{border-left:4px solid #a87938;padding:14px 18px;background:#ede4d1}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;align-items:start}
article{min-width:0;background:#fffdf8;border:1px solid var(--line);padding:22px}article p{color:var(--muted)}
img{display:block;width:100%;height:auto;max-width:420px;margin:0 auto;object-fit:contain}
img.icon{max-width:256px;padding:16px;background:repeating-conic-gradient(#e8e4dc 0% 25%,#faf7ef 0% 50%) 0/24px 24px}
details{margin-top:18px;border-top:1px solid var(--line);padding-top:14px}summary{cursor:pointer;font-size:16px;color:#705027}
details img{margin-top:14px}.pending{color:#77501e;background:#f1e8d8;padding:16px}
.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;background:#fffdf8}th,td{text-align:left;padding:13px 16px;border-bottom:1px solid var(--line);vertical-align:top}th{background:#e9dfcd;white-space:nowrap}
footer{color:var(--muted);font-size:14px;margin-top:30px;border-top:1px solid var(--line);padding-top:18px}
@media(max-width:680px){main{padding:20px 14px 36px}h1{font-size:28px}.grid{grid-template-columns:1fr;gap:18px}article{padding:16px}th,td{padding:10px 12px}}
</style></head><body><main><header>
<div class="eyebrow">3740 / 礼包多倍券 / 第 0 步</div>
<h1>效果图 · 当前可评审部分</h1>
<p>先看礼包用券提示，以及券图标和道具说明。所有整屏图均在现役实机底图上编辑，原生底图可展开对照。</p>
<div class="notice">当前未补齐选券三种状态和到账展示。共享 Unity 等用户回来后再协调取图；客户端界面代码尚未改动。</div>
</header><section><h2>已出图的界面与道具</h2><div class="grid">'''
source += '\n'.join(cards)
source += '''</div></section><section><h2>待补齐的状态</h2>
<p>以下是约定行为，尚无效果图；不代表已经实现或验证。</p>
<div class="table-wrap"><table><thead><tr><th>界面 / 状态</th><th>图中需要看清的内容</th><th>当前状态</th></tr></thead><tbody>
<tr><td>01 · 选券确认窗 / 有券</td><td>券数量、倍率、适用奖励；使用券后继续原购买流程。</td><td>待原生确认窗底图</td></tr>
<tr><td>02 · 选券确认窗 / 本次不用</td><td>保留券，继续原购买流程；沿用现役按钮。</td><td>待原生确认窗底图</td></tr>
<tr><td>03 · 选券确认窗 / 取消</td><td>用现役关闭方式返回礼包，不创建这次订单。</td><td>待原生确认窗底图</td></tr>
<tr><td>06 · 用券到账展示</td><td>区分基础与券加成；适用道具合计为双倍，基础钻石与 VIP 不翻倍。</td><td>待原生到账窗底图</td></tr>
</tbody></table></div></section>
<footer>状态：设计候选，等待用户确认。AI 编辑会重绘部分细节；当前不代表客户端实机效果、正式券 ID、投放或白名单已经生效。所有图片均内嵌，可单独转发本文件。</footer>
</main></body></html>'''
(ROOT/'review.source').write_text(source, encoding='utf-8')
subprocess.run([sys.executable,str(INLINE),str(ROOT/'review.source'),'-o',str(OUTPUT)],check=True)
print(str(OUTPUT))
