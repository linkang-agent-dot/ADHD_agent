# -*- coding: utf-8 -*-
"""R6：串联试听（台词+3 个 QTE 反应声+环境声+BGM，-20 LUFS）+ 单文件审稿 HTML（音频 data URI）。"""
import base64, html, json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
V = os.path.join(HERE, "配音")
R5V = os.path.join(B, "第2层剧本R5", "配音")
SND = os.path.join(B, "五语新造型", "声音")
S = json.load(open(os.path.join(HERE, "剧本_R6.json"), encoding="utf-8"))
REC = json.load(open(os.path.join(V, "挑选记录.json"), encoding="utf-8"))
R5PICK = json.load(open(os.path.join(R5V, "串联时间轴.json"), encoding="utf-8"))["pick"]


def line_file(sh):
    lid = sh["line_id"]
    if lid in ("N1", "N2"):
        return os.path.join(R5V, f"{lid}_{R5PICK[lid]}.wav")
    return os.path.join(V, f"{lid}_{REC[lid + '_pick']}.wav")


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)


REACT = {"Q1": (os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_a.mp3"), 1.0),
         "Q2": (os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_b.mp3"), 1.0),
         "Q3": (os.path.join(SND, "heroclub_qte_react_amina_softlaugh_doubao_b.mp3"), 0.6)}
AMB = os.path.join(SND, "heroclub_qte_amb_amina_boat_cloth_doubao_src.mp3")
BGM = os.path.join(SND, "heroclub_qte_bgm_amina_sunset_doubao_src.mp3")


def build_chain(out):
    inputs, filters, t, spans, idx, tl = [], [], 0.6, [], 0, []

    def add(f, at, vol=1.0):
        nonlocal idx
        inputs.extend(["-i", f])
        filters.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{idx}]")
        idx += 1

    for sh in S["shots"]:
        if sh.get("type") == "QTE":
            t += 0.8
            f, vol = REACT[sh["id"]]
            add(f, t, vol); add(AMB, t, 2.0); tl.append((sh["id"], round(t, 2))); t += 1.5
        elif "line" in sh:
            f = line_file(sh); d = dur(f); add(f, t); spans.append((t, t + d)); tl.append((sh["line_id"], round(t, 2))); t += d + 0.25
    total = t + 1.2
    expr = "1"
    for a, b in spans:
        expr = (f"if(between(t,{a-0.3:.3f},{b+0.3:.3f}),max(0.7,1-0.3*min(min(1,(t-({a-0.3:.3f}))/0.3),min(1,({b+0.3:.3f}-t)/0.3))),{expr})")
    inputs.extend(["-i", BGM])
    filters.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,aloop=loop=-1:size=2e9,atrim=0:{total:.2f},volume='{expr}':eval=frame,"
                   f"volume=0.22,afade=t=in:d=0.8,afade=t=out:st={total-1.0:.2f}:d=1[bgm]")
    filters.append("".join(f"[s{i}]" for i in range(idx)) + f"[bgm]amix=inputs={idx+1}:duration=longest:normalize=0,atrim=0:{total:.2f}[m]")
    pre = os.path.join(V, "_串联_premix.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[m]", "-ar", "44100", pre], check=True)
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", pre, "-af", "loudnorm=I=-20:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af",
                    f"loudnorm=I=-20:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
                    f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "44100", "-b:a", "160k", out], check=True)
    return tl, total


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def main():
    chain = os.path.join(V, "R6_串联试听_台词+反应声+BGM.mp3")
    tl, total = build_chain(chain)
    cards = []
    for sh in S["shots"]:
        if sh.get("type") == "QTE":
            cards.append(f"""<div class="card qte"><div class="tag">{sh['id']} · QTE（{sh['kind']}）</div>
<p><b>玩家回应：</b>{html.escape(sh['prompt_graphic'])}</p><p><b>成功后：</b>{html.escape(sh['on_success'])}</p></div>""")
            continue
        f = line_file(sh)
        acting = sh.get("acting", "沿用 R5 已挑配音")
        risk = f"<p class='risk'><b>内容闸风险与替代：</b>{html.escape(sh['gate_risk'])}</p>" if sh.get("gate_risk") else ""
        note = "（R5 原句，沿用）" if sh.get("reuse") else ""
        if sh["line_id"] == "P3":
            note = "（极轻气声耳语，音高测值偏低属正常；觉得太平可换成更有笑意的版本）"
        cards.append(f"""<div class="card"><div class="tag">{sh['id']} · {html.escape(sh['camera'])}</div>
<p><b>画面：</b>{html.escape(sh['action'])}</p><p class="line">「{html.escape(sh['line'])}」</p>
<p class="muted"><b>表演指导：</b>{html.escape(acting)} {note}</p>
<audio controls preload="none" src="{b64(f, 'audio/wav')}"></audio>{risk}</div>""")
    page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>阿米娜第2层剧本R6</title><style>
:root{{--bg:#fbf7f2;--fg:#2b2320;--muted:#7a6c64;--card:#fff;--line:#b3402e;--qte:#fff4e5;--bd:#eadfd6;--risk:#8a5a00}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1d1916;--fg:#f1e9e2;--muted:#b3a69c;--card:#272220;--line:#f08a6e;--qte:#33281d;--bd:#3a322d;--risk:#f0c060}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
main{{max-width:760px;margin:0 auto;padding:16px}}h1{{font-size:22px;margin:8px 0}}h2{{font-size:18px;margin:24px 0 8px}}
.card{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:12px 14px;margin:10px 0}}.qte{{background:var(--qte)}}
.tag{{font-size:13px;color:var(--muted);margin-bottom:4px}}.line{{font-size:19px;color:var(--line);margin:6px 0}}
.muted{{color:var(--muted);font-size:14px}}.risk{{color:var(--risk);font-size:14px}}audio{{width:100%;margin-top:6px}}ul{{padding-left:20px}}
</style></head><body><main>
<h1>阿米娜·钓鱼大师｜第 2 层互动剧本 R6（待审）</h1>
<div class="card"><b>和 R5 的区别：</b>{html.escape(S['diff_vs_R5'])}</div>
<p class="muted">对标：{html.escape(S['benchmark'])} 配音全部豆包（看脸选声，每句 3 条挑最有戏），停顿 ≤0.35 秒。<b>本页只有声音，画面等剧本点头后再出。</b></p>
<div class="card"><div class="tag">先听这条 · 整段串联（约 {total:.0f} 秒：台词 + 3 个 QTE 反应声 + 环境声 + BGM）</div>
<audio controls preload="none" src="{b64(chain, 'audio/mpeg')}"></audio></div>
<h2>分镜（每个 QTE 推进一级亲密）</h2>{''.join(cards)}
<h2>需要您定</h2><div class="card"><ul>
<li>这条亲密升级线（靠怀 → 侧坐抚脸 → 衬衫滑落 → 接吻 → 靠颈窝）是否到位。</li>
<li>橙色字标出的三处是视频生成内容闸的高风险动作，我写了替代动作；如果您更想保原动作，我先试原动作，被拦再退。</li></ul></div>
</main></body></html>"""
    out = os.path.join(HERE, "阿米娜第2层剧本R6_审稿.html")
    open(out, "w", encoding="utf-8").write(page)
    json.dump({"timeline": tl, "total": round(total, 2)}, open(os.path.join(V, "串联时间轴.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, round(os.path.getsize(out) / 1e6, 2), "MB", tl, round(total, 2))


if __name__ == "__main__":
    main()
