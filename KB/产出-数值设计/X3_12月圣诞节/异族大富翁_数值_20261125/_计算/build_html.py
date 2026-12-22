import markdown,io,sys,os
d=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
md=io.open(os.path.join(d,'README.md'),encoding='utf-8').read()
body=markdown.markdown(md,extensions=['tables'])
css="""
:root{--bg:#fbfaf7;--fg:#1f2328;--mut:#59636e;--line:#d8dee4;--acc:#0b6bcb;--hl:#fff4d6}
@media (prefers-color-scheme:dark){:root{--bg:#16181d;--fg:#e6e6e6;--mut:#9aa4ae;--line:#30363d;--acc:#58a6ff;--hl:#3a3220}}
body{background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;max-width:1080px;margin:0 auto;padding:24px 16px}
h1{font-size:26px;margin:.2em 0 .6em}h2{font-size:20px;margin-top:1.8em;border-bottom:1px solid var(--line);padding-bottom:4px}h3{font-size:16px;margin-top:1.4em}
table{border-collapse:collapse;width:100%;margin:10px 0;font-size:14px;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:6px 8px;vertical-align:top}th{background:rgba(127,127,127,.08);text-align:left}
td:has(strong){background:var(--hl)}blockquote{color:var(--mut);border-left:3px solid var(--line);margin:0;padding:2px 12px}
code{font-size:13px;background:rgba(127,127,127,.12);padding:1px 4px;border-radius:3px}a{color:var(--acc)}
"""
html=f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>异族大富翁数值稿</title><style>{css}</style></head><body>{body}</body></html>"""
io.open(os.path.join(d,'异族大富翁_数值稿_v0.1.html'),'w',encoding='utf-8').write(html)
print('ok',len(html))
