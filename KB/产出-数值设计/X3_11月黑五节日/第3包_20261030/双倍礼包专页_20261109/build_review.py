"""Publish whole-screen visual candidates as a self-contained offline review."""
from pathlib import Path
import base64
import html
import json
import mimetypes

ROOT=Path(__file__).resolve().parent
selection=json.loads((ROOT/'review_selection.json').read_text(encoding='utf-8'))
decisions=json.loads((ROOT/'decisions.json').read_text(encoding='utf-8'))
g=json.loads(Path(r'C:\ADHD_agent\KB\产出-数据分析\X3_多倍券_SKU购买力对照_20261109\ground_truth.json').read_text(encoding='utf-8'))
items={x['id']:x for x in g['catalog']}
e=html.escape
def picture(p,alt):
    p=Path(p)
    assert p.is_file(),p
    mime=mimetypes.guess_type(p.name)[0]
    return f'<img src="data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}" alt="{e(alt)}">'
parts=['''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>双倍礼包专区与原入口引导｜效果图待确认</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f1e8;color:#302a22;font:16px/1.7 "Microsoft YaHei",sans-serif}main{max-width:1220px;margin:auto;padding:34px 26px 60px}header{border-top:5px solid #866434;padding:20px 0}h1{font-size:32px;line-height:1.35;margin:8px 0 16px}h2{font-size:24px;margin:30px 0 14px}h3{font-size:20px;margin:0 0 10px}p{margin:8px 0 16px}a{color:#78501e}.muted{color:#786c5d;font-size:14px}.notice{border-left:4px solid #a87938;background:#ece3d1;padding:14px 18px;margin:16px 0}.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:start}article{min-width:0;background:#fffdf8;border:1px solid #d9cebb;padding:20px}article img{display:block;width:100%;max-width:460px;height:auto;margin:12px auto;object-fit:contain}article p{font-size:14px;color:#71685c}.wide{grid-column:1/-1}.wide img{max-width:520px}details{border-top:1px solid #d9cebb;margin-top:18px;padding-top:12px}summary{cursor:pointer;color:#78501e}.sources{display:grid;grid-template-columns:1fr 1fr;gap:20px}.sources img{display:block;width:100%;height:auto;max-width:400px;margin:auto}.tablebox{overflow:auto;background:#fffdf8;border:1px solid #d9cebb}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:11px 13px;border-bottom:1px solid #e1d7c5;vertical-align:top;text-align:left}th{background:#e9dfcd;white-space:nowrap}.path{padding:16px 20px;background:#fffdf8;border:1px solid #d9cebb}footer{font-size:13px;color:#786c5d;border-top:1px solid #d9cebb;padding-top:18px;margin-top:30px}@media(max-width:700px){main{padding:22px 14px 40px}h1{font-size:26px}.grid,.sources{grid-template-columns:1fr}.wide{grid-column:auto}article{padding:14px}}
</style></head><body><main><header><div class="muted">3740 多倍券 · 第0步 · 2026-11-09用户最新方案</div><h1>双倍礼包专区 + 原入口购买引导</h1><p>19个SKU已确认，合并为10类礼包。下面三张图覆盖<strong>两个新增界面</strong>：专区首屏与下滑是同一个页面，另一个是原购买入口的引导弹窗。</p><div class="notice">先领券；仅持有当前礼包可用券时引导。多档礼包按R级预展示，并提供“切换档位”。图为视觉候选，游戏界面代码与业务配置尚未修改，等本轮效果图确认后再实现。</div></header>
<section><h2>已经确认的路径</h2><div class="path"><b>领券 → 查看双倍礼包专区 → 切换需要的档位 → 用券购买</b><p>原界面点击购买 → 有当前礼包可用券 → “双倍购买 / 原价购买”</p><p>双倍购买：到专区定位刚才点击的SKU和价位，随后在专区购买。原价购买：沿原流程支付，不使用券。关闭弹窗：取消，不支付。</p></div><p class="muted">从原礼包进入时，原SKU优先于R级推荐，避免跳过去又变成其他价位。R级只影响默认展示，不增加购买门槛；活动、等级、券价位、限购和链档解锁条件仍按原规则。</p></section>
<section id="visuals"><h2>效果图候选</h2><div class="grid">''']
for index,s in enumerate(selection['views'],1):
    parts += [f'<article id="view-{index}" class="'+('wide' if index==3 else '')+f'"><h3>{e(s["title"])}</h3><p>{e(s["state"])}</p>',picture(s['path'],s['title'])]
    if s.get('note'):parts.append(f'<p class="muted">{e(s["note"])}</p>')
    if s.get('alternative'):
        parts += ['<details><summary>展开首轮排版候选对照</summary>',picture(s['alternative'],'首轮候选，非定稿'),'</details>']
    parts.append('</article>')
parts += ['</div></section><section><h2>全部19个SKU与可切换价位</h2><p class="muted">图里当前档是示例低档，R级到默认价位的具体映射尚未设定；下表逐档给出完整数量。切换只覆盖已确认19SKU，不把经营报告中的高价对照档自动加入白名单。</p><div class="tablebox"><table><thead><tr><th>礼包</th><th>SKU / 价格</th><th>可翻倍道具：原包 → 用券</th><th>基础钻石 / VIP</th></tr></thead><tbody>']
for fam,ids in decisions['families'].items():
    for i in ids:
        c=items[i]
        bonus='<br>'.join(f'{e(x["name"])}：{x["base"]:,} → <b>{x["base"]*2:,}</b>' for x in c['bonus_items'])
        unchanged='<br>'.join(f'{e(x["name"])} ×{x["base"]:,}（不翻倍）' for x in c['unchanged_items']) or '无此类基础奖励'
        parts.append(f'<tr data-sku="{i}"><td>{e(fam)}</td><td>{i}<br>${c["price"]:.2f} {e(c["tab"])}</td><td>{bonus}</td><td>{unchanged}</td></tr>')
parts += ['</tbody></table></div></section><section><h2>原生样式参考</h2><p class="muted">道具图标来自现役资源，布局参考由这些完整图标拼装。面板、购买按钮、字体及关闭键以X3截图为来源；AI编辑会重新栅格化细节，图片是评审候选，不是游戏运行截图。</p><details><summary>展开X3实机参考图</summary><div class="sources">',picture(ROOT/'refs/native_shop.png','X3原生商店样式参考'),picture(ROOT/'refs/native_gift.webp','X3原生礼包与按钮参考'),'</div></details></section><footer>本轮只交付设计与图片。券数3、倒计时05:21为演示值；R级价位映射、支付结算与真实定位尚待后续实现和运行验收。整张效果图原样展示，页面没有用HTML覆盖重画游戏按钮或文字。所有图片已内嵌，本文件可独立离线转发。</footer></main></body></html>']
out=ROOT/'双倍礼包专区与购买引导_效果图待确认_单文件.html'
out.write_text('\n'.join(parts),encoding='utf-8')
print(str(out),round(out.stat().st_size/1024/1024,2),'MiB')
