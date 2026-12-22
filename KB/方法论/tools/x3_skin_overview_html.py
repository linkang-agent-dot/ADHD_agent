# -*- coding: utf-8 -*-
r"""X3 皮肤资源总览 HTML（单文件自包含）：按 HeroSkin 行把一款皮肤在仓里「真落了什么」全部摆出来。

为什么有它（2026-10-10 用户：「把全部皮肤资源都放到一个 html 我过一下，万圣节的包括互动啥的」）：
资源散在 Role/Skin/Video/HeroClubVideo/HeroSkinCG/Club 六七个目录，按 DK 或文件名约定引用，
人工翻容易漏「配置填了 DK 但图没进仓」。本脚本只认仓里的真实文件：
  - 2D：HeroSkin 行的每个 DK_ 列 → Path_*.asset 解析 objPath → 读图（缺＝标红「缺」）
  - 展示视频：HeroSkin [20] DK_皮肤视频
  - 俱乐部：HeroClubVideo/RoleF{hero}_{skin}_{greet,idle,reject,touch_*,interact_*}_sbs.mp4（文件名约定，不走 DK）
  - CG：DownloadVideo/HeroSkinCG/{name}_obtain / _promo.mp4（按展示视频名前缀推）
SBS 视频一律合成到深色底再缩小内嵌（左 RGB 预乘 / 右 alpha；俱乐部视频是白 alpha 同法）。

用法：
  python x3_skin_overview_html.py --repo <x3-project 或 worktree 根，需已检出这些目录> --skins 102203,102204,102205 \
      --out <out.html> [--title 标题] [--extra-section 名称=DK1,DK2,...] [--width 220]
--extra-section 可重复：额外一组 DK（头衔/头像框/活动包装等）按 DK 解析后平铺。
"""
import argparse, base64, glob, io, os, re, subprocess, sys, tempfile
import cv2
import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
FF = r"C:\x3-project\client\Tools\VideoTools\ffmpeg\ffmpeg.exe"


def load_dk_map(client):
    m = {}
    for f in glob.glob(os.path.join(client, "Assets/Res/Config/DisplayKey/Path_*.asset")):
        s = io.open(f, encoding="utf-8", errors="replace").read()
        for k, p in re.findall(r"- key: (DK_\S+)\s+objPath: (\S.*)", s):
            m[k] = p.strip()
    return m


def read_tsv(path):
    rows = {}
    with io.open(path, encoding="utf-8", newline="") as fh:
        lines = fh.read().split("\n")
    head = [l.rstrip("\r").split("\t") for l in lines[:6]]
    for l in lines[6:]:
        c = l.rstrip("\r").split("\t")
        if c and c[0]:
            rows[c[0]] = c
    return head, rows


def img_tag(path, maxw, maxh, label):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    im.thumbnail((maxw * 2, maxh * 2))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True) if im.getextrema()[3][0] < 255 else im.convert("RGB").save(buf, "JPEG", quality=85)
    mime = "png" if im.getextrema()[3][0] < 255 else "jpeg"
    b = base64.b64encode(buf.getvalue()).decode()
    return f'<figure><img src="data:image/{mime};base64,{b}" style="max-width:{maxw}px;max-height:{maxh}px"><figcaption>{label}<small>{w}×{h}</small></figcaption></figure>'


def video_tag(path, width, label, tmpdir):
    c = cv2.VideoCapture(path)
    W, H, fps, n = int(c.get(3)), int(c.get(4)), c.get(5) or 30, int(c.get(7))
    sbs = W > H  # SBS：左 RGB 右 alpha；竖版普通视频直接缩
    out = os.path.join(tmpdir, f"v{abs(hash(path))}.mp4")
    if sbs:
        hw = W // 2
        ow = width; oh = int(H * width / hw) // 2 * 2
        p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{ow}x{oh}", "-r", str(fps), "-i", "-",
                              "-c:v", "libx264", "-crf", "30", "-preset", "fast", "-pix_fmt", "yuv420p", "-an", out], stdin=subprocess.PIPE)
        yy = np.linspace(0, 1, oh)[:, None, None]
        bg = (np.array([46, 31, 42], np.float32) * (1 - yy) + np.array([18, 14, 22], np.float32) * yy) * np.ones((1, ow, 1))
        white = None
        while True:
            ok, f = c.read()
            if not ok:
                break
            f = cv2.resize(f, (ow * 2, oh), interpolation=cv2.INTER_AREA)
            L = f[:, :ow].astype(np.float32); A = f[:, ow:, 0:1].astype(np.float32) / 255
            if white is None:  # 左半背景是白（俱乐部白底）还是黑（预乘）
                white = L[A[..., 0] < 0.02].mean() > 128 if (A < 0.02).any() else False
            comp = L * A + bg * (1 - A) if white else L + bg * (1 - A)
            p.stdin.write(comp.clip(0, 255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
    else:
        ow = width; oh = int(H * width / W) // 2 * 2
        subprocess.run([FF, "-v", "error", "-y", "-i", path, "-vf", f"scale={ow}:{oh}", "-c:v", "libx264", "-crf", "30", "-preset", "fast",
                        "-pix_fmt", "yuv420p", "-an", out], check=True)
    b = base64.b64encode(open(out, "rb").read()).decode()
    return (f'<figure><video src="data:video/mp4;base64,{b}" muted loop playsinline preload="metadata" controls style="width:{width}px"></video>'
            f'<figcaption>{label}<small>{W}×{H} · {n / fps:.1f}s</small></figcaption></figure>')


def missing(label, why):
    return f'<figure class="miss"><div>缺</div><figcaption>{label}<small>{why}</small></figcaption></figure>'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--skins", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="皮肤资源总览")
    ap.add_argument("--extra-section", action="append", default=[])
    ap.add_argument("--width", type=int, default=220)
    a = ap.parse_args()
    client = os.path.join(a.repo, "client"); tsv = os.path.join(a.repo, "gdconfig", "tsv")
    dk = load_dk_map(client)
    head, rows = read_tsv(os.path.join(tsv, "Hero__HeroSkin.tsv"))
    names = head[4] if len(head) > 4 else []
    tmp = tempfile.mkdtemp(prefix="skinov_")
    stats = {"ok": 0, "miss": 0}

    def dk_fig(key, label, maxw=200, maxh=260):
        if not key:
            return ""
        p = dk.get(key)
        f = os.path.join(client, p) if p else None
        if not f or not os.path.exists(f) or os.path.getsize(f) < 500:
            stats["miss"] += 1
            return missing(label, key + ("（未注册）" if not p else "（文件缺/LFS 指针）"))
        stats["ok"] += 1
        if f.lower().endswith(".mp4"):
            return video_tag(f, a.width, label, tmp)
        return img_tag(f, maxw, maxh, label)

    def file_fig(f, label):
        if not os.path.exists(f) or os.path.getsize(f) < 500:
            stats["miss"] += 1
            return missing(label, os.path.basename(f))
        stats["ok"] += 1
        return video_tag(f, a.width, label, tmp)

    sections = []
    for sid in a.skins.split(","):
        r = rows.get(sid)
        if not r:
            sections.append(f"<section><h2>{sid}</h2><p class=warn>HeroSkin 行不存在</p></section>"); continue
        g = lambda i: r[i] if i < len(r) else ""
        hero = g(3); short = hero[-2:]
        hidden = "（界面不展示）" if g(4) == "1" else ""
        tag = g(18)
        plate = dk_fig(g(17), f"典藏标签「{tag}」", 160, 64)
        two_d = "".join([dk_fig(g(5), "头像", 128, 128), dk_fig(g(9), "英雄卡", 154, 210), dk_fig(g(6), "立绘", 180, 270), plate,
                         dk_fig(g(19), "卡片边框", 136, 170), dk_fig(g(24), "英雄界面背景", 150, 240)])
        inter = "".join(dk_fig(g(i), lab, 160, 256) for i, lab in [(25, "共饮 未解锁首帧"), (26, "耳语 未解锁首帧"), (27, "亲昵 未解锁首帧"), (28, "互动界面背景框")] if g(i))
        inter += "".join(dk_fig(g(i), lab) for i, lab in [(29, "共饮 互动视频"), (30, "耳语 互动视频"), (31, "亲昵 互动视频")] if g(i))
        vids = dk_fig(g(20), "展示视频（HeroSkin [20]）")
        vname = os.path.basename(dk.get(g(20), "")).replace("_entrance_sbs.mp4", "").replace("_sbs.mp4", "")
        cg = ""
        if vname:
            for kind, lab in [("obtain", "获取 CG"), ("promo", "宣传 CG")]:
                f = os.path.join(client, "Assets/Res/Video/DownloadVideo/HeroSkinCG", f"{vname}_{kind}.mp4")
                if os.path.exists(f):
                    cg += file_fig(f, lab)
        club_dir = os.path.join(client, "Assets/Res/Video/HeroClubVideo")
        club = ""
        order = ["greet", "idle", "reject", "touch_head_low", "touch_head_high", "touch_hand_low", "touch_hand_high", "touch_body_low", "touch_body_high",
                 "interact_drink", "interact_whisper", "interact_intimate"]
        for k in order:
            f = os.path.join(club_dir, f"RoleF{hero}_{sid}_{k}_sbs.mp4")
            if os.path.exists(f):
                club += file_fig(f, k)
        mask = os.path.join(client, "Assets/Res/UI/Spirits/Club/images/mask", f"RoleF{hero}_{sid}_mask.png")
        if os.path.exists(mask):
            club += img_tag(mask, 120, 160, "俱乐部点击遮罩")
        if not club:
            club = '<p class=note>无俱乐部视频（仓内无 RoleF{0}_{1}_* 文件）</p>'.format(hero, sid)
        sections.append(f'''<section><h2>{sid} · {g(2)} <span class=tag>{tag or "—"}</span> <span class=sub>{g(1)} {hidden}</span></h2>
<h3>2D</h3><div class=row>{two_d}</div>
{f"<h3>互动首帧 / 背景</h3><div class=row>{inter}</div>" if inter else ""}
<h3>展示视频 / CG</h3><div class=row>{vids}{cg}</div>
<h3>女仆俱乐部</h3><div class=row>{club}</div></section>''')
    for ex in a.extra_section:
        name, keys = ex.split("=", 1)
        figs = "".join(dk_fig(k.strip(), k.strip().replace("DK_", "")[-34:], 200, 260) for k in keys.split(",") if k.strip())
        sections.append(f"<section><h2>{name}</h2><div class=row>{figs}</div></section>")
    html = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{a.title}</title>
<style>:root{{--bg:#15121a;--card:#211b27;--fg:#eee6f0;--mute:#a99bb0;--acc:#e0a050;--bad:#e05a5a}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 "Microsoft YaHei",sans-serif;padding:20px 16px}}
h1{{font-size:20px;margin:0 0 4px}} .lead{{color:var(--mute);margin:0 0 18px}}
section{{background:var(--card);border-radius:10px;padding:12px 14px;margin:0 0 18px}} h2{{font-size:17px;margin:0 0 6px}} h3{{font-size:13px;color:var(--acc);margin:12px 0 6px}}
.tag{{background:#7a2340;padding:1px 8px;border-radius:9px;font-size:12px}} .sub{{color:var(--mute);font-size:12px;font-weight:normal}}
.row{{display:flex;flex-wrap:wrap;gap:10px;align-items:flex-end}} figure{{margin:0;display:flex;flex-direction:column;align-items:center;max-width:100%}}
img,video{{background:repeating-conic-gradient(#2a2430 0 25%,#221c28 0 50%) 0 0/16px 16px;border-radius:4px;max-width:100%;height:auto}}
figcaption{{font-size:12px;color:var(--fg);text-align:center;margin-top:3px;display:flex;flex-direction:column}} figcaption small{{color:var(--mute)}}
.miss div{{width:110px;height:110px;display:flex;align-items:center;justify-content:center;border:2px dashed var(--bad);color:var(--bad);border-radius:6px;font-size:20px}}
.note,.warn{{color:var(--mute)}} .warn{{color:var(--bad)}}</style></head><body>
<h1>{a.title}</h1><p class="lead">只读仓内真实文件（{os.path.basename(a.repo)}）；视频是 SBS 合成到深色底的缩小预览，点开可放大/拖进度。共 {stats["ok"]} 件已入库，<b style="color:var(--bad)">{stats["miss"]} 件缺</b>。</p>
{"".join(sections)}</body></html>'''
    io.open(a.out, "w", encoding="utf-8").write(html)
    print(f"{a.out}  {len(html) // 1024} KB  ok={stats['ok']} miss={stats['miss']}")


if __name__ == "__main__":
    main()
