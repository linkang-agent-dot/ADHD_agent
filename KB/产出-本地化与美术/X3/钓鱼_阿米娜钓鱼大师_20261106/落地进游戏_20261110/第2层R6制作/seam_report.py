# -*- coding: utf-8 -*-
"""修前/修后接缝对比表（单文件 HTML，图片 base64 内嵌）。
用法：python seam_report.py <修前.mp4> <修后.mp4> <输出.html> [参考段=T1] [放大接缝=A1→T1]
每个接缝取「接缝前 0.06s / 后 0.06s」各 1 帧，修前一行、修后一行；列出 ΔL、Δab（Lab 均值差，阈值 Δab≤3）。
另列各段中段对参考段的 Δab（整体色调漂移）；指定接缝再出脸部放大对比。
"""
import base64, html, io, sys
from color_audit import audit, frame, lab  # noqa

TH = 3.0


def b64(im, w=None):
    if w:
        im = im.resize((w, int(im.size[1] * w / im.size[0])))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def big(f, t):
    import subprocess
    from PIL import Image
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", f, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return Image.frombytes("RGB", (720, 1280), raw)


def main():
    pre, post, out = sys.argv[1:4]
    ref = sys.argv[4] if len(sys.argv) > 4 else "T1"
    zoom = sys.argv[5] if len(sys.argv) > 5 else "A1→T1"
    import json
    R = {}
    for tag, f in (("修前", pre), ("修后", post)):
        rows, segs = audit(f, ref)
        st = json.load(open(f + ".json", encoding="utf-8"))["starts"]
        R[tag] = (rows, segs, st, f)
    trs = []
    for i, r in enumerate(R["修后"][0]):
        cells = []
        for tag in ("修前", "修后"):
            rows, _, st, f = R[tag]
            rr = rows[i] if i < len(rows) else None
            if not rr:
                cells.append("<td>—</td>"); continue
            t = rr["t"]
            a, b = frame(f, t - 0.06), frame(f, t + 0.06)
            ok = rr["dab"] <= TH
            cells.append(f"<td><img src='{b64(a)}'><img src='{b64(b)}'><div class='{'ok' if ok else 'bad'}'>Δab {rr['dab']:.2f} · ΔL {rr['dL']:+.2f}</div></td>")
        trs.append(f"<tr><th>{html.escape(r['seam'])}<br><small>{r['t']:.2f}s</small></th>{''.join(cells)}</tr>")
    seg_rows = "".join(
        f"<tr><td>{a['seg']}</td><td>{a['dab_vs_ref']:.2f}</td><td class='{'ok' if b['dab_vs_ref'] <= 4 else 'bad'}'>{b['dab_vs_ref']:.2f}</td>"
        f"<td>a {a['a']:.1f} / b {a['b']:.1f}</td><td>a {b['a']:.1f} / b {b['b']:.1f}</td></tr>"
        for a, b in zip(R["修前"][1], R["修后"][1]))
    # 放大接缝：脸部（上半画面）
    zs = []
    for tag in ("修前", "修后"):
        rows, _, st, f = R[tag]
        rr = next((r for r in rows if r["seam"] == zoom), None)
        if rr:
            t = rr["t"]; A0 = big(f, 0.4); A = big(f, t - 0.06); B = big(f, t + 0.06)
            crop = lambda im: im.crop((60, 0, 660, 700))
            zs.append(f"<h3>{tag}：开场 0.4s ｜ 接缝前 ｜ 接缝后</h3><div class='z'><img src='{b64(crop(A0), 300)}'><img src='{b64(crop(A), 300)}'><img src='{b64(crop(B), 300)}'></div>")
    page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>阿米娜接缝色调对比</title><style>
:root{{--bg:#f7f5f2;--fg:#222;--muted:#777;--ok:#1b7f3b;--bad:#c0392b;--bd:#ddd}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1b1a19;--fg:#eee;--muted:#aaa;--ok:#5fd28a;--bad:#ff7b6b;--bd:#444}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,"Microsoft YaHei",sans-serif}}main{{max-width:1100px;margin:0 auto;padding:16px}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid var(--bd);padding:6px;vertical-align:top;text-align:center}}
img{{width:90px;margin:1px}}.z img{{width:31%;max-width:300px}}.ok{{color:var(--ok);font-weight:600}}.bad{{color:var(--bad);font-weight:600}}
.wrap{{overflow-x:auto}}</style></head><body><main>
<h1>阿米娜第 2 层 v3 → v3.1：接缝色调对比</h1>
<p>参考段 <b>{ref}</b>。指标：Lab 均值差，Δab（白平衡/色相）阈值 ≤ {TH}；ΔL 为亮度差。每格左图=接缝前 0.06s，右图=接缝后 0.06s。</p>
<h2>开场接缝放大（{html.escape(zoom)}，对比脸与画风）</h2>{''.join(zs)}
<h2>各接缝</h2><div class="wrap"><table><tr><th>接缝</th><th>修前</th><th>修后</th></tr>{''.join(trs)}</table></div>
<h2>各段整体色调对参考段（{ref}）的偏移 Δab</h2><div class="wrap"><table><tr><th>段</th><th>修前</th><th>修后</th><th>修前 a/b</th><th>修后 a/b</th></tr>{seg_rows}</table></div>
</main></body></html>"""
    open(out, "w", encoding="utf-8").write(page)
    worst = max(r["dab"] for r in R["修后"][0])
    print(out, "修后最大接缝 Δab", worst, "超阈值:", [r["seam"] for r in R["修后"][0] if r["dab"] > TH])


if __name__ == "__main__":
    main()
