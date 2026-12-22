# -*- coding: utf-8 -*-
"""互动新增语音 & QTE 优化 · 单功能汇报（11-12，版式照 build.py 的「黑五每日充值加档位」）。视频 base64 内嵌，单文件可转发。
真源：分支 feature/heroclub-qte-preview-df-20261112；交接 KB\\产出-数值设计\\X3_11月黑五节日\\互动QTE_20261106\\11_交接_6c_20261112_福箱互动预览.md。
换福箱录屏：`python build_qte_voice.py <新录屏.mp4>`；发布：`python KB\\方法论\\tools\\demo_publish.py <输出html> --name x3-bf-heroclub-qte-voice --login`。"""
import base64, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_FINAL_互动新增语音与QTE优化_汇报.html")
REC = sys.argv[1] if len(sys.argv) > 1 else r"D:\KB_录屏过程稿\fuxiang_preview_20261112\福箱互动预览_中文实机_20261112.mp4"
FINAL = r"C:\Users\linkang\Desktop\艾琳娜声音审听_手机\一条成片_20261111\v7\艾琳娜_v7e_新QTE界面.mp4"
VIDS = [(REC, "福箱「互动预览」实机：点开小窗先播亲密互动，玩家点第一个 QTE「牵起她的手」，播到「褪下长裙」停 3 秒，提示「后续内容需解锁获取」，点「去开福箱」回到福箱。"),
        (FINAL, "艾琳娜亲密互动最终版：新增中文语音台词，QTE 换成「浪漫·爱心」样式（心形提示、环绕小爱心、点中爆点、吻时唇印上飘）。")]


def b64(p):
    return "data:video/mp4;base64," + base64.b64encode(open(p, "rb").read()).decode()


figs = "".join(f'<figure><video controls playsinline preload="metadata" src="{b64(p)}"></video><figcaption>{c}</figcaption></figure>' for p, c in VIDS)

html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>互动新增语音&amp;QTE优化</title><style>
:root{{--bg:#faf8f4;--ink:#1f1d1a;--mute:#6b665e;--line:#e3ddd2;--acc:#a7741f;--card:#fff}}
@media (prefers-color-scheme:dark){{:root{{--bg:#15130f;--ink:#ece6da;--mute:#a59e90;--line:#3a352d;--acc:#e2b45a;--card:#1e1b16}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.7 "Microsoft YaHei","PingFang SC",sans-serif}}
main{{max-width:960px;margin:0 auto;padding:28px 16px 48px}}h1{{font-size:24px;margin:0 0 4px}}.sub{{color:var(--mute);margin:0 0 22px;font-size:13.5px}}
h2{{font-size:17px;margin:30px 0 10px;padding-left:10px;border-left:4px solid var(--acc)}}
.figs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:6px;overflow:hidden}}
figure video{{width:100%;display:block;background:#000;max-height:80vh}}
figcaption{{padding:8px 10px;font-size:13px;color:var(--mute)}}ul{{margin:6px 0;padding-left:20px}}li{{margin:4px 0}}
</style></head><body><main>
<h1>互动新增语音 &amp; QTE 优化</h1>
<p class="sub">2026-11-12 · 黑五至尊外显艾琳娜（104703）· 俱乐部亲密互动 + 福箱互动预览</p>

<h2>做了什么</h2>
<ul>
<li><b>亲密互动加语音 + 新 QTE 界面</b>：艾琳娜亲密互动配上中文台词语音；QTE 提示改成心形框 + 爱心粒子，4 个动作提示「牵起她的手 / 褪下长裙 / 抱住她 / 吻她」。</li>
<li><b>福箱加「互动预览」</b>：福箱界面新增入口，玩家能先试玩一段亲密互动，停在关键处提示「获取至尊外显，解锁完整互动」，引导开箱。</li>
</ul>

<h2>实机录屏</h2>
<div class="figs">{figs}</div>

</main></body></html>"""
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)
print(OUT, round(os.path.getsize(OUT) / 1e6, 1), "MB")
