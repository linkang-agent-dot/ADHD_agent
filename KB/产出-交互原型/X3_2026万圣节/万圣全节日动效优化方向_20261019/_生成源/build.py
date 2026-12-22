# -*- coding: utf-8 -*-
"""万圣全节日动效优化方向 · 生成器。python build.py <输出html>。纯文本方向文档，不含图。
内容在 content.py，样式在 tpl.html。"""
import io, sys, os, html as H
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content as C

def esc(s): return s  # 文案里允许少量 <code>/<b>，不转义

def tag(t):
    cls = {"已有方案": "done", "已在动": "nodo", "可做": "go", "需拍板": "ask", "不做": "nodo", "待核": "warn"}.get(t, "go")
    return f'<span class="pp {cls}">{H.escape(t)}</span>'

def section(sec):
    out = [f'<section class="blk" id="{sec["id"]}"><div class="bh"><h2>{sec["title"]}</h2>']
    if sec.get("sub"): out.append(f'<span class="sub">{sec["sub"]}</span>')
    out.append('</div>')
    if sec.get("lede"): out.append(f'<p class="lede2">{sec["lede"]}</p>')
    out.append('<div class="tw"><table><tr><th style="width:17%">活动 · 界面</th><th style="width:9%">状态</th><th style="width:30%">现在在动的 / 静止的</th><th style="width:34%">可做的动效方向</th><th style="width:10%">优先</th></tr>')
    for r in sec["rows"]:
        tags = "".join(tag(t) for t in r.get("tags", []))
        out.append(f'<tr><td><b>{r["act"]}</b><br><span class="ids">{r.get("ids","")}</span></td>'
                   f'<td>{tags}</td><td>{r["now"]}</td><td>{r["plan"]}</td><td class="pri">{r.get("pri","")}</td></tr>')
    out.append('</table></div>')
    if sec.get("note"): out.append(f'<div class="note">{sec["note"]}</div>')
    out.append('</section>')
    return "\n".join(out)

def main(outp):
    tpl = io.open(os.path.join(HERE, "tpl.html"), encoding="utf-8").read()
    body = [C.HEAD]
    body += [section(s) for s in C.SECTIONS]
    body.append(C.TAIL)
    page = tpl.replace("{{BODY}}", "\n".join(body)).replace("{{TITLE}}", C.TITLE)
    io.open(outp, "w", encoding="utf-8").write(page)
    print("wrote", outp, len(page))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "万圣全节日_动效优化方向_FINAL.html"))
