"""给 +1 的汇报版（一屏左右）：单文件自包含 HTML，图片 data URI。口径=效果图 v3.1；数字全部取自案子 README / SKU 文档 / SS 调研 README。"""
import base64, io
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / '节日折扣券_汇报版_20261116.html'


def uri(name, w=520):
    im = Image.open(ROOT / 'img' / f'{name}.png').convert('RGB')
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=86)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


CSS = '''
:root{--bg:#f6f1e7;--fg:#2b2117;--mute:#6f6253;--card:#fffaf0;--line:#e3d6bf;--acc:#b5651d;--pend:#c2185b}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1b1712;--fg:#efe6d6;--mute:#b3a58f;--card:#262019;--line:#3b3127;--acc:#e0a050;--pend:#ff5c9e}}
:root[data-theme="dark"]{--bg:#1b1712;--fg:#efe6d6;--mute:#b3a58f;--card:#262019;--line:#3b3127;--acc:#e0a050;--pend:#ff5c9e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:1040px;margin:0 auto;padding:20px 16px 40px}
h1{font-size:22px;margin:0 0 4px}.one{font-size:17px;font-weight:700;color:var(--acc);margin:0 0 14px}
h2{font-size:16px;margin:18px 0 8px}
.box{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px}
.kpis{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:10px}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.k b{display:block;font-size:20px;color:var(--acc)}.k span{color:var(--mute);font-size:13px}
.figs{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(230px,100%),1fr));gap:12px}
figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
figure img{display:block;width:100%;height:auto}figcaption{padding:8px 10px;font-size:13px;color:var(--mute)}figcaption b{color:var(--fg)}
ul,ol{margin:4px 0;padding-left:20px}.pend li{color:var(--fg)}.pend li::marker{color:var(--pend)}
.small{color:var(--mute);font-size:12px;margin-top:14px}
'''


def build():
    figs = [('5_领券页', '领券页', '每轮登录领 1 张、本轮充值满 $5 再领 1 张；顶部能看到本轮还剩多久。'),
            ('3_折扣专区', '礼包专区', '能用券的礼包集中在这里，角标写「xx% OFF」，按钮里划线原价 → 折后价。'),
            ('4a_原礼包_罗盘连锁_勾选用券', '原礼包界面', '买东西时多一个「使用折扣券」勾选框，默认勾上；不勾会再确认一次。')]
    f_html = ''.join(f'<figure><img src="{uri(n)}" alt="{t}"><figcaption><b>{t}</b>：{c}</figcaption></figure>' for n, t, c in figs)
    html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>节日折扣券汇报</title><style>{CSS}</style></head><body><main>
<h1>节日折扣券 · 方案汇报</h1>
<p class="one">节日付费低谷期发限时折扣券，拉节日礼包复购。独立专区活动，不绑月卡。</p>

<h2>为什么做</h2>
<div class="box"><ul>
<li><b>低谷明显</b>：万圣逐日流水，周二～周四日均约 $9.1k～9.9k，周六约 $15k，平日只有周末的六成左右；各玩法段第 3 天起都会回落。</li>
<li><b>SS 在用</b>：SS 周年做了同类礼包打折券，购买时默认勾选用券；券靠通行证和任务免费发，每个礼包限购 1～2 次控让利。</li>
</ul></div>

<h2>怎么做</h2>
<div class="box"><ol>
<li><b>只在低谷窗口发券</b>：每轮 2 天，登录领 1 张、本轮充值满 $5 再领 1 张；券只在本轮有效，过期回收。</li>
<li><b>券用在节日礼包上</b>：礼包池 9 块（福箱 / 罗盘 / 弹珠连锁、代币直购、许愿池、存钱罐等），整块一起折。</li>
<li><b>购买时勾选用券</b>：礼包专区和原礼包界面都能用，默认勾上；按钮直接显示折后价。</li>
</ol></div>
<div class="figs" style="margin-top:10px">{f_html}</div>

<h2>关键数字</h2>
<div class="kpis">
<div class="k"><b>20% / 25%</b><span>$4.99、$9.99 打 8 折；$19.99 起统一 25%（$99.99→$74.99）</span></div>
<div class="k"><b>每轮 2 张</b><span>登录 1 张 + 本轮充值满 $5 再 1 张</span></div>
<div class="k"><b>圣诞 ≤10 张</b><span>5 轮；黑五第三周 2 轮 ≤4 张</span></div>
<div class="k"><b>仅当轮有效</b><span>每轮 2 天，结束统一过期，不能攒</span></div>
<div class="k"><b>9 块 · $6.3 万</b><span>可用券礼包池，万圣 22 天流水</span></div>
<div class="k"><b>让利 ≤ 约 $1.5 万</b><span>万圣口径、不算新增购买；发到每人 5 张以上基本封顶</span></div>
</div>

<h2>什么时候上</h2>
<div class="box"><ul>
<li><b>黑五第三周试水</b>（11-30～12-06，2 轮），赶得上就上：要 11-18 前定稿，客户端更新截止 11-26。</li>
<li><b>圣诞正式</b>（12-08 起，5 轮）。</li>
<li><b>新价位已就绪</b>：$34.99 / $74.99（PackPrice 117/118）已配好、已合 dev；iOS 世界版审核中，上线前 beta 各渠道真实下单测一次。</li>
</ul></div>

<h2>还要拍板</h2>
<div class="box"><ol class="pend">
<li>券有效期：现按只在当轮有效（每轮 2 天，结束统一过期，不能攒到下一轮）。</li>
<li>领券日期以最终排期为准（现按低谷窗口排）。</li>
<li>充值那张的门槛：现按本轮充值满 $5（买一个 $4.99 就够）。</li>
<li>实现路线：只做「折扣入口」，还是真建「原礼包 + 折扣礼包」两个 SKU（影响开发工期，不影响玩家看到的样子）。</li>
</ol></div>
<p class="small">详细方案、全部效果图和 SS 对照：同目录 节日折扣券_效果图v3.1_单文件_20261116.html。图为效果图示意，日期、礼包为示例。</p>
</main></body></html>'''
    OUT.write_text(html, encoding='utf-8')
    print(OUT, OUT.stat().st_size)


if __name__ == '__main__':
    build()
