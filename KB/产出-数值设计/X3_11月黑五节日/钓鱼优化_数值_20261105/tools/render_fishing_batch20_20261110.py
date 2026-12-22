"""Independent priority-review artifact; does not rewrite the chosen auto policy."""
from pathlib import Path
import json,hashlib,markdown
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/最高竿20条对比_2039'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 d=json.loads((OUT/'20条对比模型.json').read_text(encoding='utf-8'));md=(OUT/'20条对比.md').read_text(encoding='utf-8');src=ROOT/'正式值_给98_20261109.html';css=BeautifulSoup(src.read_text(encoding='utf-8'),'html.parser').style.string
 body=BeautifulSoup(markdown.markdown(md,extensions=['tables']),'html.parser')
 for t in body.find_all('table'):t.wrap(body.new_tag('div',attrs={'class':'table-wrap'}))
 html='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>最高竿备选20条｜收益对比</title><style>'+css+'main{max-width:1440px;margin:auto;padding:24px}article{overflow:visible}article table{min-width:1100px}h1{font-size:32px;line-height:1.4}</style><main><article>'+str(body)+'</article></main><script id="batch20-model" type="application/json">'+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'</script></html>'
 p=OUT/'最高竿20条对比_单文件.html';p.write_text(html,encoding='utf-8');meta={'html_sha256':sha(p),'md_sha256':sha(OUT/'20条对比.md'),'model_sha256':sha(OUT/'20条对比模型.json'),'existing_auto_main_sha256_unchanged':sha(src)};(OUT/'生成记录.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(json.dumps(meta))
if __name__=='__main__':main()
