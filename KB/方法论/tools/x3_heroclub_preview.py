# -*- coding: utf-8 -*-
r"""女仆俱乐部互动视频预览页：把一个皮肤目录下 SBS_落库\*.mp4 + 遮罩做成单文件自包含 HTML（视频 base64 内嵌）。

页面里按右半白模还原透明度后叠在棕色底上循环播放，可一键叠加点击遮罩、单击卡片重播。
多个皮肤目录时另出 `_总预览入口.html`（链接到各目录的单页，只供本机看；单页本身可直接转发）。

用法: python x3_heroclub_preview.py <皮肤目录> [<皮肤目录> ...] [--index <总入口输出目录>]
"""
import argparse, base64, glob, os

NAMES = {"idle": "待机（循环）", "greet": "打招呼", "reject": "拒绝",
         "touch_head_low": "摸头·初级", "touch_head_high": "摸头·高级",
         "touch_hand_low": "摸手·初级", "touch_hand_high": "摸手·高级",
         "touch_body_low": "摸身·初级", "touch_body_high": "摸身·高级"}
ORDER = list(NAMES)


def b64(p, mime):
    return f"data:{mime};base64," + base64.b64encode(open(p, "rb").read()).decode()


def build(d):
    vids = glob.glob(os.path.join(d, "SBS_落库", "*_sbs.mp4"))
    if not vids:
        return None
    def act(p):
        n = os.path.basename(p)[:-8]
        return n.split("_", 2)[2]
    vids.sort(key=lambda p: ORDER.index(act(p)) if act(p) in ORDER else 99)
    masks = glob.glob(os.path.join(d, "RoleF*_mask.png"))
    mask = b64(masks[0], "image/png") if masks else ""
    title = os.path.basename(os.path.normpath(d))
    cards = "".join(
        f'<figure><canvas data-src="v{i}"></canvas><video id="v{i}" src="{b64(p, "video/mp4")}" muted loop playsinline></video>'
        f'<figcaption><b>{NAMES.get(act(p), act(p))}</b><span>{os.path.basename(p)}</span></figcaption></figure>'
        for i, p in enumerate(vids))
    html = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} 互动视频预览</title><style>
:root{{--bg:#f4f1ec;--card:#fff;--ink:#222;--sub:#777;--stage:#4a3326}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1b1916;--card:#26231f;--ink:#eee;--sub:#999}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,"Microsoft YaHei",sans-serif;padding:16px}}
h1{{font-size:20px;margin:0 0 4px}} p{{color:var(--sub);margin:0 0 14px;font-size:13px}}
.bar{{display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap}} button{{padding:6px 12px;border-radius:6px;border:1px solid #888;background:var(--card);color:var(--ink);cursor:pointer}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}}
figure{{margin:0;background:var(--card);border-radius:8px;overflow:hidden;box-shadow:0 1px 3px #0002;cursor:pointer}}
canvas{{width:100%;aspect-ratio:3/4;display:block;background:var(--stage)}} video{{display:none}}
figcaption{{padding:6px 8px;font-size:13px}} figcaption span{{display:block;color:var(--sub);font-size:11px;font-family:monospace;word-break:break-all}}
</style></head><body>
<h1>{title} · 女仆俱乐部互动视频</h1>
<p>{len(vids)} 支 SBS（1620×1080 / 30fps），按右半白模还原透明度后叠在棕色底上预览。点卡片单独重播。</p>
<div class="bar"><button id="all">全部从头播</button><button id="mk">叠加点击遮罩：关</button></div>
<div class="grid">{cards}</div>
<script>
const M=new Image();M.src="{mask}";let showMask=false;
document.getElementById('mk').onclick=e=>{{showMask=!showMask;e.target.textContent='叠加点击遮罩：'+(showMask?'开':'关')}};
document.querySelectorAll('canvas').forEach(cv=>{{
 const v=document.getElementById(cv.dataset.src);cv.width=405;cv.height=540;
 const ctx=cv.getContext('2d',{{willReadFrequently:true}});const t=document.createElement('canvas');t.width=810;t.height=540;const tc=t.getContext('2d',{{willReadFrequently:true}});
 cv.parentElement.onclick=()=>{{v.currentTime=0;v.play()}};
 v.play().catch(()=>{{}});
 (function draw(){{
  if(v.readyState>=2){{tc.drawImage(v,0,0,810,540);const d=tc.getImageData(0,0,810,540).data;
   const out=ctx.createImageData(405,540);const o=out.data;
   for(let y=0;y<540;y++)for(let x=0;x<405;x++){{const i=(y*810+x)*4,j=(y*810+x+405)*4,k=(y*405+x)*4,a=d[j]/255;
    o[k]=d[i]+74*(1-a);o[k+1]=d[i+1]+51*(1-a);o[k+2]=d[i+2]+38*(1-a);o[k+3]=255}}
   ctx.putImageData(out,0,0);if(showMask&&M.src){{ctx.globalAlpha=.35;ctx.drawImage(M,0,0,405,540);ctx.globalAlpha=1}}}}
  requestAnimationFrame(draw)}})();
}});
document.getElementById('all').onclick=()=>document.querySelectorAll('video').forEach(v=>{{v.currentTime=0;v.play()}});
</script></body></html>'''
    out = os.path.join(d, "_互动视频预览.html")
    open(out, "w", encoding="utf-8").write(html)
    return out, title, len(vids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+"); ap.add_argument("--index")
    a = ap.parse_args()
    built = [r for r in (build(d) for d in a.dirs) if r]
    for out, title, n in built:
        print(f"{title}: {n} 支 -> {out} ({os.path.getsize(out)//1024}KB)")
    if a.index:
        links = "".join(f'<li><a href="{os.path.relpath(o, a.index).replace(os.sep, "/")}">{t}</a>（{n} 支）</li>' for o, t, n in built)
        page = (f'<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>互动视频补件预览</title><style>body{{font-family:system-ui,"Microsoft YaHei",sans-serif;padding:16px;background:#f4f1ec;color:#222}}'
                f'@media (prefers-color-scheme:dark){{body{{background:#1b1916;color:#eee}}a{{color:#9cf}}}}li{{margin:8px 0;font-size:16px}}</style></head>'
                f'<body><h1>女仆俱乐部互动视频补件 · 预览入口</h1><p>每个链接是一页单文件预览（视频已内嵌，可单独转发）。</p><ul>{links}</ul></body></html>')
        p = os.path.join(a.index, "_总预览入口.html")
        open(p, "w", encoding="utf-8").write(page)
        print("index ->", p)


if __name__ == "__main__":
    main()
