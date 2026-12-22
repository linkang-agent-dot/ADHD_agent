"""X3 网页版节日活动 · 多语言逐页体检（网关 x3_webactv_devgw.py + 本地服已起）
对每门语言、每个活动打开网页：①残留中文（非中/日语言里还出现汉字的文字节点）②文字溢出（文字实际宽高超出所在框）③截图。
  python x3_webactv_lang_audit.py --langs en,ru --out <目录> [--cfgs 100651,101410]
产出：<out>/<lang>/<cfgId>.png、audit.json（每页：残留中文样本、溢出样本）
"""
import argparse
import json
import os
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x3_webactv_rpc import call  # noqa: E402

PROBE = r"""(lang)=>{
const cjk=/[\u4e00-\u9fff]/, out={cjk:[],overflow:[]};
for(const el of document.querySelectorAll('.native-text')){
  const t=(el.textContent||'').trim(); if(!t)continue;
  const r=el.getBoundingClientRect(); if(r.width<2||r.height<2)continue;
  const st=getComputedStyle(el); if(st.visibility==='hidden'||st.display==='none')continue;
  let hid=false; for(let p=el;p;p=p.parentElement){const s=getComputedStyle(p); if(s.display==='none'||s.visibility==='hidden'||s.opacity==='0'){hid=true;break}}
  if(hid)continue;
  const path=(el.closest('[data-native-path]')||el).dataset.nativePath||'';
  if(!['cn','zh','jp'].includes(lang)&&cjk.test(t)) out.cjk.push({t:t.slice(0,40),path});
  const rg=document.createRange(); rg.selectNodeContents(el); const tr=rg.getBoundingClientRect();
  if(tr.width>r.width+3||tr.height>r.height+3) out.overflow.push({t:t.slice(0,40),path,box:[Math.round(r.width),Math.round(r.height)],text:[Math.round(tr.width),Math.round(tr.height)]});
}
return out}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--langs", default="en,ru")
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", default="http://localhost:8770")
    ap.add_argument("--cfgs", default="", help="只测这些 cfgId（逗号分隔）；默认快照里所有有入口的活动")
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    a = ap.parse_args()
    if a.cfgs:
        cfgs = [int(x) for x in a.cfgs.split(",")]
    else:
        d = call("snapshot", {})["data"]
        cfgs = sorted({x["cfgId"] for x in d["activities"] if x.get("showEntry", True) and x.get("groupId")})
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=a.chrome, headless=True)
        pg = b.new_page(viewport={"width": 430, "height": 900})
        for lang in a.langs.split(","):
            os.makedirs(os.path.join(a.out, lang), exist_ok=True)
            for cfg in cfgs:
                pg.goto(f"{a.base}/?raw=1&activity={cfg}&lang={lang}", wait_until="load", timeout=180000)
                try:
                    pg.wait_for_function("document.querySelector('#app')?.dataset?.nativeBootstrap==='ready'", timeout=90000)
                except Exception:
                    pass
                pg.wait_for_timeout(2500)
                pg.screenshot(path=os.path.join(a.out, lang, f"{cfg}.png"))
                r = pg.evaluate(PROBE, lang)
                res.setdefault(lang, {})[cfg] = r
                print(lang, cfg, "cjk", len(r["cjk"]), "overflow", len(r["overflow"]), flush=True)
        b.close()
    json.dump(res, open(os.path.join(a.out, "audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
