# -*- coding: utf-8 -*-
"""黑五每日充值加档位 · 一页汇报（11-12，用户要「简单点」）。图片 JPEG base64 内嵌，单文件可转发。
真源：MR !5442(dev 已合) / !5444(dev 已合) / !5466(df 未合)；数值依据 KB\\产出-数据分析\\X3_万圣_分R投放偏好_20261111\\README.md 追加 5 + 每日兑换币_数值建议_20261111.md；
实机图 = 用户 11-12 认可的 3 张。改内容直接改下面的文字后 `python build.py`。"""
import base64, io, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_FINAL_黑五每日充值加档位_汇报.html")
SHOT = r"D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\累充任务_用户认可截图_20261112"
IMGS = [("航海累充_103911_用户认可.png", "罗盘「航海累充」：第二行是新加的每日 200 积分档，奖励 1 个返场纪念卡自选宝箱"),
        ("航海累充_纪念卡宝箱tips_用户认可.png", "点开宝箱：从马戏节之前推出的纪念卡里自选 1 张（共 81 张）"),
        ("黑五累充_103912_用户认可.png", "福箱「黑五累充」：第二行是新加的每日 500 积分档，奖励 1500 枚黑五纪念勋章（兑换币）")]


def b64(fn):
    im = Image.open(os.path.join(SHOT, fn)).convert("RGB")
    im.thumbnail((720, 1400))
    b = io.BytesIO(); im.save(b, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


figs = "".join(f'<figure><img src="{b64(f)}" alt="{c}"><figcaption>{c}</figcaption></figure>' for f, c in IMGS)

html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五每日充值加档</title><style>
:root{{--bg:#faf8f4;--ink:#1f1d1a;--mute:#6b665e;--line:#e3ddd2;--acc:#a7741f;--card:#fff}}
@media (prefers-color-scheme:dark){{:root{{--bg:#15130f;--ink:#ece6da;--mute:#a59e90;--line:#3a352d;--acc:#e2b45a;--card:#1e1b16}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.7 "Microsoft YaHei","PingFang SC",sans-serif}}
main{{max-width:960px;margin:0 auto;padding:28px 16px 48px}}h1{{font-size:24px;margin:0 0 4px}}.sub{{color:var(--mute);margin:0 0 22px;font-size:13.5px}}
h2{{font-size:17px;margin:30px 0 10px;padding-left:10px;border-left:4px solid var(--acc)}}
.tw{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;background:var(--card);font-size:14px}}
th,td{{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}}th{{background:rgba(167,116,31,.1);white-space:nowrap}}
td b{{color:var(--acc)}}.small{{font-size:12.5px;color:var(--mute)}}
.figs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:6px;overflow:hidden}}figure img{{width:100%;display:block}}
figcaption{{padding:8px 10px;font-size:13px;color:var(--mute)}}ul{{margin:6px 0;padding-left:20px}}li{{margin:4px 0}}
</style></head><body><main>
<h1>黑五 · 每日充值任务加档位</h1>
<p class="sub">2026-11-12 · 不新做活动，在罗盘、福箱原有的「每日充值任务」里各加一个高档位</p>

<h2>加了什么</h2>
<div class="tw"><table><thead><tr><th>活动</th><th>原有每日档（保留）</th><th>新加每日档：门槛 → 奖励</th><th>瞄准谁</th></tr></thead><tbody>
<tr><td>罗盘（大富翁）<br><span class="small">航海累充，四期都挂</span></td><td>买 1 个 $4.99 及以上礼包 → 罗盘 ×2</td>
<td>当天节日礼包充值积分达 <b>200</b>（约 $19.99）→ <b>返场纪念卡自选宝箱 ×1</b><br><span class="small">从马戏节前推出的 81 张纪念卡里自选 1 张</span></td><td>中R</td></tr>
<tr><td>福箱<br><span class="small">黑五累充</span></td><td>买 1 个 $4.99 及以上礼包 → 钥匙 ×4</td>
<td>当天节日礼包充值积分达 <b>500</b>（约 $49.99）→ <b>黑五纪念勋章 ×1500</b><br><span class="small">福箱集市兑换币</span></td><td>大R</td></tr>
</tbody></table></div>
<p class="small">两个新档每天刷新，只算节日礼包（白名单 234 个包；顺手给罗盘四期补了老虎机的 8 个付费包，和福箱口径一致）。原有每日档、兑换商店价格和限购都没动。</p>

<h2>为什么加</h2>
<ul>
<li>原来的每日任务只有 $4.99 一档，各 R 级都一样。中R 有 42% 的节日付费日能花到 $19.99，大R 有 25% 的节日付费日能花到 $49.99，所以各给一个够得着、又要多花一点才能拿到的高档。</li>
<li>奖励给各自最想要的：中R 给纪念卡（返场宝箱自选）；大R 给兑换币，福箱集市里大R 有 36% 的币花在互动信物上。每天 1500 币，7 天攒 10500，正好换 1 个万能互动信物（10000 币）。</li>
</ul>

<h2>实机截图（用户已认可）</h2>
<div class="figs">{figs}</div>

</main></body></html>"""
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)
print(OUT, round(os.path.getsize(OUT) / 1024), "KB")
