"""Paused downstream mode: render only the source-copied shop, no economy math."""
from pathlib import Path
import json,hashlib
import markdown
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/商店照抄_1818'
CSS='body{margin:0;background:#f4f1e9;color:#183047;font:16px/1.85 "Microsoft YaHei",sans-serif}main{overflow-wrap:anywhere;max-width:1380px;margin:auto;padding:32px}h1{font:36px/1.4 serif}h2{font:28px/1.5 serif}strong{color:#805e25}.table-wrap{overflow:auto;margin:24px 0}table{border-collapse:collapse;min-width:980px;width:100%;font-size:14px}th,td{padding:12px;border:1px solid #ded5c6;vertical-align:top}th{background:#e9e3d6}tr:nth-child(even){background:#f8f5ef}main>p:first-of-type{padding:20px;background:#fff4d7;border-left:4px solid #b8842d}@media(max-width:600px){main{padding:12px}h1{font-size:28px}}@media print{table{min-width:0;font-size:10px}main{padding:0}}'
def main():
 md=(OUT/'商店照抄_审稿.md').read_text(encoding='utf-8');model=json.loads((OUT/'商店表.json').read_text(encoding='utf-8'))
 soup=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in soup.find_all('table'):t.wrap(soup.new_tag('div',attrs={'class':'table-wrap'}))
 embedded=json.dumps(model,ensure_ascii=False).replace('</',r'<\/')
 doc='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼商店照抄价表</title><style>'+CSS+'</style><main>'+str(soup)+'</main><script id="shop-only-model" type="application/json">'+embedded+'</script></html>'
 for f in [ROOT/'正式值_给98_20261109.html',OUT/'商店照抄_审稿.html']:f.write_text(doc,encoding='utf-8')
 (ROOT/'正式值_给98_20261109.md').write_text(md,encoding='utf-8')
 print(json.dumps({'mode':'shop only; downstream paused','html_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.html').read_bytes()).hexdigest()},ensure_ascii=False))
if __name__=='__main__':main()
