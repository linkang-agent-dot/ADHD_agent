# -*- coding: utf-8 -*-
"""单文件 HTML：一期美术_20261201.html。卡面以 JPEG(q90) base64 内嵌，传说动态以 webm(VP9) base64 内嵌；
总量 >15MB 时动态改为「首帧 + 文件路径」。用法：python -X utf8 build_html.py
"""
import os, sys, base64, io, subprocess, tempfile, html
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build_cards import ORDER, PICK, TN  # noqa

LIMIT = 15 * 1024 * 1024
DESIGN = {
    "fletcher": ("雪夜集市：墨绿兜帽短斗篷 + 格纹围巾 + 针织毛衣裙", "胡桃夹子礼兵：白底猩红礼服、金肩章、高筒白靴、鎏金燧发长枪", "午夜玩具王国阅兵广场：巨型圣诞树、礼花、糖果城堡"),
    "frost": ("雪院晨练：白色短羽绒 + 墨绿高领 + 红发带、缠臂布", "雪梅武袍：象牙白/深红拼色长袍、白绒领、冬青梅花金绣、红腰封", "月夜雪山古寺屋顶：山谷巨型圣诞树与红灯笼、雪旋"),
    "nightrose": ("哥特冬街：黑呢长大衣 + 深红毛领、玫瑰冬青花束", "午夜弥撒礼服：黑丝绒霜花蕾丝长礼服、雪花斗篷、冬青玫瑰小冠、银烛台", "哥特大教堂：玫瑰花窗月光、成排烛火、黑红银巨树"),
    "liuliu": ("壁炉夜：酒红针织毛衣裙 + 奶白长开衫、热可可", "雪金晚宴：象牙白缎面长礼服、金线冬青、白毛皮披肩、红宝石发冠、金铃", "冰湖水晶宫：极光、湖心巨型圣诞树、冰面倒影"),
    "hani": ("林间小屋：苔绿斗篷 + 红毛衣 + 格纹裙、围巾松鼠、松果姜饼篮", "冬青精灵盛装：深红天鹅绒长礼服、金线冬青松枝、白绒披肩、星形提灯、圣诞帽松鼠", "雪夜魔法森林：古树圣诞树挂满灯笼、光点、极光"),
}


def jpg64(p, q=90):
    b = io.BytesIO(); Image.open(p).convert("RGB").save(b, "JPEG", quality=q, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def webm64(mp4):
    t = os.path.join(tempfile.mkdtemp(), "v.webm")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "36", "-an", "-row-mt", "1", t], check=True)
    return "data:video/webm;base64," + base64.b64encode(open(t, "rb").read()).decode()


def main():
    vids = {}
    for h, cn in ORDER:
        p = os.path.join(BASE, cn, "传说_动态.mp4")
        vids[h] = webm64(p) if os.path.exists(p) else None
    vid_bytes = sum(len(v) for v in vids.values() if v)
    rows = []
    for hi, (h, cn) in enumerate(ORDER):
        cells = []
        for ti, t in enumerate(("common", "rare", "legend")):
            img = jpg64(os.path.join(BASE, cn, TN[t] + ".png"))
            media = f'<img src="{img}" alt="{cn}{TN[t]}">'
            note = ""
            if t == "legend":
                v = vids[h]
                if v and vid_bytes < LIMIT - 6 * 1024 * 1024:
                    media = f'<video src="{v}" poster="{img}" autoplay loop muted playsinline></video>'
                    note = '<span class="tag">3 秒循环动态</span>'
                else:
                    note = f'<span class="tag">动态见 {html.escape(cn)}\\传说_动态.mp4</span>'
            cells.append(f'<figure class="card {t}">{media}<figcaption><b>{TN[t]}</b>{note}<br><small>选版 {PICK[h][t]}</small><p>{html.escape(DESIGN[h][ti])}</p></figcaption></figure>')
        rows.append(f'<section><h2>{cn}</h2><div class="grid">{"".join(cells)}</div></section>')
    page = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>圣诞收藏卡一期美术</title><style>
:root{{--bg:#16141c;--fg:#ece6d6;--mut:#a59f92;--acc:#e3c27a;--card:#211e29}}
@media (prefers-color-scheme: light){{:root:not([data-theme="dark"]){{--bg:#f6f2ea;--fg:#2a251c;--mut:#6d665a;--acc:#9a6b12;--card:#fffdf8}}}}
:root[data-theme="light"]{{--bg:#f6f2ea;--fg:#2a251c;--mut:#6d665a;--acc:#9a6b12;--card:#fffdf8}}
body{{margin:0;background:var(--bg);color:var(--fg);font-family:"Microsoft YaHei",system-ui,sans-serif;padding:24px 16px}}
h1{{font-size:22px;margin:0 0 6px;color:var(--acc)}} .lead{{color:var(--mut);font-size:14px;max-width:960px;line-height:1.6}}
section{{max-width:1100px;margin:28px auto}} h2{{font-size:18px;border-left:4px solid var(--acc);padding-left:10px}}
.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}
@media (max-width:720px){{.grid{{grid-template-columns:1fr}}}}
figure{{margin:0;background:var(--card);border-radius:10px;padding:10px}} img,video{{width:100%;aspect-ratio:680/1024;display:block;border-radius:6px;object-fit:cover}}
figcaption{{font-size:13px;margin-top:8px;line-height:1.5}} figcaption p{{margin:4px 0 0;color:var(--mut)}} small{{color:var(--mut)}}
.tag{{margin-left:8px;font-size:12px;color:var(--acc)}}
</style></head><body><header style="max-width:1100px;margin:0 auto">
<h1>X3 圣诞收藏卡 · 英雄主题 一期美术（15 张 + 5 段动态）</h1>
<p class="lead">弗莱彻、凌霜、夜玫瑰、柳柳、哈妮，每人 3 张。普通 = 新圣诞日常装 + 圣诞场景（原金框）；稀有 = 新圣诞盛装（银框）；传说 = 稀有同款服装 + 加强场景 + 3 秒循环动态（金框 + 编号铭牌）。三档服装全部原创，不沿用任何已有皮肤。卡面 680×1024，本页图片为 JPEG 预览，原图 PNG 见各英雄目录。</p></header>
{''.join(rows)}</body></html>"""
    out = os.path.join(BASE, "一期美术_20261201.html")
    open(out, "w", encoding="utf-8").write(page)
    print("OK", out, round(os.path.getsize(out) / 1048576, 2), "MB")


if __name__ == "__main__":
    main()
