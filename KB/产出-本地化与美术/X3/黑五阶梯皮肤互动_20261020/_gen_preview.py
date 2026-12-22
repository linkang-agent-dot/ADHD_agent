# -*- coding: utf-8 -*-
"""黑五阶梯皮肤互动 · 预览页生成（单文件自包含：视频/图全部 base64 内嵌，视频为 500x800 预览压缩版，不是落库件）。
用法: python _gen_preview.py   → 输出 _预览_黑五阶梯皮肤互动.html"""
import base64, glob, io, os, subprocess, tempfile
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
SKINS = [("克里斯塔尔_100803", "黑天鹅·克里斯塔尔", "krystal_100803", "krystal"),
         ("爱莉希雅_104004", "秋林宁芙·爱莉希雅", "elysia_104004", "elysia")]
LAYER = [("drink", "层1 共饮（免费，有皮肤即可看）"), ("whisper", "层2 耳语（第2档信物解锁）"), ("intimate", "层3 亲昵（第3档信物解锁）")]
# 按皮肤覆盖层名/标新版（10-20 用户反馈：克里斯塔尔层2 叫「眨眼」；层3 去写实重出 v2）
LABEL = {("krystal", "whisper"): "层2 眨眼（第2档「克里斯塔尔·眨眼信物」解锁）"}
NEW = {("krystal", "intimate"): "v2 新版 · 画风去写实（10-20）", ("krystal", "whisper"): "改名：耳语 → 眨眼（视频未变）"}
BASE = ["idle", "greet", "reject", "touch_head_low", "touch_head_high", "touch_hand_low", "touch_hand_high", "touch_body_low", "touch_body_high"]
BASE_CN = dict(zip(BASE, ["待机", "打招呼", "拒绝", "摸头·初级", "摸头·高级", "摸手·初级", "摸手·高级", "摸身·初级", "摸身·高级"]))


def vid(p, w):
    t = os.path.join(tempfile.gettempdir(), "_pv.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-an", "-vf", f"scale={w}:-2", "-c:v", "libx264", "-crf", "30", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", t], check=True)
    return "data:video/mp4;base64," + base64.b64encode(open(t, "rb").read()).decode()


def img(p, w, bg=None):
    im = Image.open(p).convert("RGBA")
    im.thumbnail((w, w * 2))
    if bg:
        b = Image.new("RGBA", im.size, bg); b.alpha_composite(im); im = b
    buf = io.BytesIO()
    if bg or im.mode == "RGB":
        im.convert("RGB").save(buf, "JPEG", quality=85); m = "jpeg"
    else:
        im.save(buf, "PNG"); m = "png"
    return f"data:image/{m};base64," + base64.b64encode(buf.getvalue()).decode()


parts = []
for d, cn, key, short in SKINS:
    F = os.path.join(D, d, "_FINAL_可落库")
    cards = ""
    for l, lc in LAYER:
        ff = os.path.join(F, f"img_heroclub_{key}_interact_{l}_locked_firstframe.png")
        v = os.path.join(F, f"video_heroclub_{key}_interact_{l}.mp4")
        ic = os.path.join(F, f"img_club_interact_{l}_{short}.png")
        cards += (f'<figure class="iv"><div class="stage"><video src="{vid(v, 500)}" muted loop playsinline controls preload="metadata" poster="{img(ff, 400)}"></video>'
                  f'<img class="fr" src="{img(os.path.join(F, f"img_heroclub_{key}_interact_frame_bg.png"), 500)}" alt=""></div>'
                  f'<figcaption><img class="ic" src="{img(ic, 72)}" alt=""><b>{LABEL.get((short, l), lc)}</b>{('<em class="new">' + NEW[(short, l)] + '</em>') if (short, l) in NEW else ''}<span>video_heroclub_{key}_interact_{l}.mp4</span></figcaption></figure>')
    locks = "".join(f'<figure><img src="{img(os.path.join(F, f"img_heroclub_{key}_interact_{l}_locked_firstframe.png"), 260)}" alt=""><figcaption>{l} 未解锁首帧</figcaption></figure>' for l, _ in LAYER)
    toks = "".join(f'<figure class="sm"><img src="{img(os.path.join(F, f"icon_global_{short}_token_{t}.png"), 128)}" alt=""><figcaption>{n}</figcaption></figure>' for t, n in [("whisper", "眨眼信物" if short == "krystal" else "耳语信物"), ("intimate", "亲昵信物")])
    btns = "".join(f'<figure class="sm"><img src="{img(os.path.join(F, f"img_club_interact_{l}_{short}.png"), 128)}" alt=""><figcaption>{l} 按钮</figcaption></figure>' for l, _ in LAYER)
    base = ""
    bd = os.path.join(F, "HeroClubVideo_基础9支")
    if os.path.isdir(bd):
        mask = img(os.path.join(F, "RoleF1040_104004_mask.png"), 300)
        base = '<h3>俱乐部基础 9 支（绿幕抠像后叠在棕底上）</h3><div class="grid9">' + "".join(
            f'<figure class="b9"><canvas></canvas><video src="{vid(os.path.join(bd, f"RoleF1040_104004_{a}_sbs.mp4"), 810)}" muted loop playsinline></video><figcaption>{BASE_CN[a]}</figcaption></figure>' for a in BASE
        ) + f'<figure class="b9"><img src="{mask}" alt="" style="width:100%;background:#000"><figcaption>点击遮罩（红头/绿身/蓝手）</figcaption></figure></div>'
    elif short == "krystal":
        base = '<p class="note">基础 9 支 + 点击遮罩：100803 现役已全有（dev_festival 体检无缺），本次不补。</p>'
    parts.append(f'<section><h2>{cn}</h2><h3>专属互动三层（叠互动边框，点播放）</h3><div class="grid3">{cards}</div>'
                 f'<h3>未解锁首帧 / 层按钮 / 信物图标</h3><div class="row">{locks}{btns}{toks}</div>{base}</section>')

html = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>黑五阶梯皮肤互动预览</title><style>
:root{{--bg:#f4f1ec;--card:#fff;--ink:#222;--sub:#777}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1b1916;--card:#26231f;--ink:#eee;--sub:#999}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,"Microsoft YaHei",sans-serif;padding:16px;max-width:1280px;margin:auto}}
h1{{font-size:22px}} h2{{font-size:20px;border-bottom:2px solid #b08a3c;padding-bottom:4px;margin-top:32px}} h3{{font-size:15px;color:var(--sub)}}
.grid3{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}}
.grid9{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}}
figure{{margin:0;background:var(--card);border-radius:8px;overflow:hidden;box-shadow:0 1px 3px #0003}}
.stage{{position:relative;aspect-ratio:5/8}} .stage video{{width:100%;height:100%;display:block;object-fit:cover}}
.stage .fr{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}}
figcaption{{padding:6px 8px;font-size:12px;display:flex;flex-direction:column;gap:2px}} figcaption span{{color:var(--sub);word-break:break-all}}
.new{{display:inline-block;background:#c0392b;color:#fff;font-style:normal;border-radius:4px;padding:1px 6px;width:max-content}} .ic{{width:36px;height:36px}} .row{{display:flex;flex-wrap:wrap;gap:10px}} .row figure{{width:160px}} .row figure.sm{{width:110px}}
.row img{{width:100%;display:block}} .b9 canvas{{width:100%;display:block;background:#4a3326}} .b9 video{{display:none}} .note{{color:var(--sub)}}
</style></head><body><h1>黑五「皮肤阶梯礼包」· 女仆俱乐部专属互动预览</h1>
<p class="note">10-20 更新：克里斯塔尔层3 亲昵已换 v2（去写实）、层2 改名「眨眼」；爱莉希雅整组定稿未动。视频为预览压缩版（落库件 1000×1600/30fps 在各自 _FINAL_可落库 里）。基础 9 支按右半白模还原透明度叠棕底循环播放。</p>
{"".join(parts)}
<script>
document.querySelectorAll('.b9').forEach(f=>{{const v=f.querySelector('video'),c=f.querySelector('canvas');if(!v)return;const x=c.getContext('2d');
v.addEventListener('loadedmetadata',()=>{{c.width=v.videoWidth/2;c.height=v.videoHeight;v.play();}});
const t=document.createElement('canvas');const tx=t.getContext('2d');
(function loop(){{if(v.videoWidth){{const w=v.videoWidth/2,h=v.videoHeight;t.width=w*2;t.height=h;tx.drawImage(v,0,0);
const a=tx.getImageData(0,0,w,h),m=tx.getImageData(w,0,w,h);for(let i=0;i<a.data.length;i+=4){{const al=m.data[i]/255;
a.data[i]=a.data[i]+74*(1-al);a.data[i+1]=a.data[i+1]+51*(1-al);a.data[i+2]=a.data[i+2]+38*(1-al);a.data[i+3]=255}}x.putImageData(a,0,0)}}requestAnimationFrame(loop)}})();}});
</script></body></html>'''
out = os.path.join(D, "_预览_黑五阶梯皮肤互动.html")
open(out, "w", encoding="utf-8").write(html)
print(out, round(os.path.getsize(out) / 1e6, 1), "MB")
