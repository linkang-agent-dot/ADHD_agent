import re,io
p=r"C:\Users\linkang\.openclaw\workspace\tmp_sse.py"
s=open(p,encoding='utf-8').read()
s=s.replace("txt = r['result']['content'][0]['text']","print(json.dumps(r, ensure_ascii=False)[:3000])\nimport sys as _s; _s.exit(0)\ntxt = r['result']['content'][0]['text']")
open(p,'w',encoding='utf-8').write(s)
