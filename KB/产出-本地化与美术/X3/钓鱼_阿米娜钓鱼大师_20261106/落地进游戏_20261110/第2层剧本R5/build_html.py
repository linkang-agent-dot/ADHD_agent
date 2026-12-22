# -*- coding: utf-8 -*-
"""阿米娜第2层剧本 R5 审稿页：单文件 HTML（音频 base64 内嵌，可直接转发/手机打开）。"""
import base64, html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "剧本_R5.json"), encoding="utf-8"))
P = json.load(open(os.path.join(HERE, "配音", "挑选记录.json"), encoding="utf-8"))
TL = json.load(open(os.path.join(HERE, "配音", "串联时间轴.json"), encoding="utf-8"))
PICK = TL["pick"]


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def audio_tag(path, mime="audio/wav"):
    return f'<audio controls preload="none" src="{b64(path, mime)}"></audio>'


NOTE = {
    "N1": "3 条里起伏最大（6.0 半音），「早就发现你了」的笑意。",
    "N2": "起伏 4.8 半音；R4 里偏平的陈述句已改成撒娇+命令的祈使句。",
    "N3": "气声耳语、句尾上挑，起伏 4.75 半音。",
    "N4": "得意邀功、明亮收尾，起伏 6.0 半音。",
}

rows = []
for sh in S["main"]["shots"]:
    if sh.get("type") == "QTE":
        rows.append(f"""<div class="card qte"><div class="tag">QTE · {sh['kind']}</div>
<p><b>提示：</b>{html.escape(sh['prompt_graphic'])}</p><p><b>成功后：</b>{html.escape(sh['on_success'])}</p>
<p class="muted">不操作就停在等待循环（无未操作分支）。</p></div>""")
        continue
    lid = sh["line_id"]
    wav = os.path.join(HERE, "配音", f"{lid}_{PICK[lid]}.wav")
    rows.append(f"""<div class="card"><div class="tag">{sh['id']} · {html.escape(sh['camera'])}</div>
<p><b>画面：</b>{html.escape(sh['action'])}</p>
<p class="line">「{html.escape(sh['line'])}」</p>
<p class="muted"><b>表演指导：</b>{html.escape(sh['acting'])}</p>
{audio_tag(wav)}<p class="muted">{html.escape(NOTE.get(lid, ''))}</p></div>""")

alt = []
for sh in S.get("alt", {}).get("shots", []):
    if sh.get("type") == "QTE":
        alt.append(f"<li><b>QTE（{sh['kind']}）</b>：{html.escape(sh['prompt_graphic'])}</li>")
    else:
        alt.append(f"<li><b>{sh['id']}</b>｜{html.escape(sh['camera'])}｜{html.escape(sh['action'])}<br>「{html.escape(sh['line'])}」<span class='muted'>（{html.escape(sh['acting'])}）</span></li>")

chain = os.path.join(HERE, "配音", "主推_串联试听_台词+反应声+BGM.mp3")
page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>阿米娜第2层剧本R5</title><style>
:root{{--bg:#fbf7f2;--fg:#2b2320;--muted:#7a6c64;--card:#fff;--line:#b3402e;--qte:#fff4e5;--bd:#eadfd6}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1d1916;--fg:#f1e9e2;--muted:#b3a69c;--card:#272220;--line:#f08a6e;--qte:#33281d;--bd:#3a322d}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
main{{max-width:760px;margin:0 auto;padding:16px}}h1{{font-size:22px;margin:8px 0}}h2{{font-size:18px;margin:24px 0 8px}}
.card{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:12px 14px;margin:10px 0}}
.qte{{background:var(--qte)}}.tag{{font-size:13px;color:var(--muted);margin-bottom:4px}}.line{{font-size:19px;color:var(--line);margin:6px 0}}
.muted{{color:var(--muted);font-size:14px}}audio{{width:100%;margin-top:6px}}ul{{padding-left:20px}}li{{margin:8px 0}}
</style></head><body><main>
<h1>阿米娜·钓鱼大师｜第 2 层互动剧本 R5（待审）</h1>
<div class="card"><b>和 R4 的区别：</b>{html.escape(S['diff_vs_R4'])}</div>
<p class="muted">沿用用户已认可的方向：性张力、她主动挑逗、距离一步步拉近、镜头可切（她的背影过肩 / 侧脸 / 特写）。
全程穿着；镜头可切；台词内停顿已压到 ≤0.4 秒。配音全部豆包（看脸选声），每句出 3 条挑最有戏的一条。<b>本页只有声音，画面等剧本点头后再出。</b></p>
<div class="card"><div class="tag">先听这条 · 主推整段串联（约 {TL['total']:.0f} 秒：台词 + QTE 反应声 + 环境声 + BGM）</div>{audio_tag(chain, 'audio/mpeg')}</div>
<h2>主推：{html.escape(S['main']['title'])}</h2>{''.join(rows)}

<h2>需要您定</h2><div class="card"><ul><li>以她为主角的这一版剧情、台词是否通过（通过后出画面）。</li><li>尺度：目前是贴近、耳语、指尖划手臂、靠肩，全程穿着。要更进一步（如短吻）请说明。</li></ul></div>
</main></body></html>"""
out = os.path.join(HERE, "阿米娜第2层剧本R5_审稿.html")
open(out, "w", encoding="utf-8").write(page)
print(out, round(os.path.getsize(out) / 1e6, 2), "MB")
