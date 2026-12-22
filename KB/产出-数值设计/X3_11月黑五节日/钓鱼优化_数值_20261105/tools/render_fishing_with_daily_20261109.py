"""20:01 add optional proposal to the immutable basis report; no baseline refit."""
from pathlib import Path
import json,hashlib
import markdown
from bs4 import BeautifulSoup
from render_fishing_basis_20261109 import report as basis_report
from fishing_puzzle_report_20261109 import report as puzzle_report
from fishing_daily_report_20261109 import report as daily_report
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'收口_20261109/每日礼包_活跃增强_2001'
BASIS_MODEL=ROOT/'收口_20261109/基础表统一重算_1846/基础表统一模型.json'

def main():
    d=json.loads(BASIS_MODEL.read_text(encoding='utf-8'));pd=json.loads((ROOT/'收口_20261109/活跃拼图_2001/活跃拼图模型.json').read_text(encoding='utf-8'));mild=json.loads((OUT/'温和20/每日礼包模型.json').read_text(encoding='utf-8'));strong=json.loads((OUT/'每日礼包模型.json').read_text(encoding='utf-8'))
    parts=basis_report(d)
    for z in parts:
        if z['key'] in ['paths','experience','exchange','emission']:
            lines=z['md'].split('\n\n',1);z['md']=lines[0]+'\n\n> 本页保留18:46基线，不含待审拼图或每日礼包改配；新增联动见对应提案页，未默认重选最优策略或重算本页兑换首达。\n\n'+lines[1]
    puzzle={'key':'puzzle','label':'活跃拼图（提案）','md':puzzle_report(pd)}
    puzzle['md']=puzzle['md'].replace('\n\n','\n\n> 本拼图页采用原礼包内容；每日礼包新给量的叠加测算见“每日礼包”页，阈值/奖励仍待确认。\n\n',1)
    daily={'key':'daily','label':'每日礼包（提案）','md':daily_report(mild,strong)}
    parts.insert(3,puzzle);parts.insert(4,daily);combined={'basis':d,'puzzle':pd,'daily':{'recommended':mild,'alternative':strong}}

    md='# 钓鱼数值｜同店同币，反推投放（20:01含每日礼包与活跃拼图提案）\n\n'+ '\n\n'.join(x['md'] for x in parts)
    (ROOT/'正式值_给98_20261109.md').write_text(md,encoding='utf-8');(OUT/'钓鱼数值_含每日礼包_审稿.md').write_text(md,encoding='utf-8')
    tabs=''.join(f'<button role="tab" id="tab-{z["key"]}" aria-controls="panel-{z["key"]}">{z["label"]}</button>' for z in parts);panels=[]
    for z in parts:
        soup=BeautifulSoup(markdown.markdown(z['md'],extensions=['tables']),'html.parser')
        for t in soup.find_all('table'):t.wrap(soup.new_tag('div',attrs={'class':'table-wrap'}))
        panels.append(f'<article role="tabpanel" id="panel-{z["key"]}" aria-labelledby="tab-{z["key"]}">'+str(soup)+'</article>')
    css='body{overflow-wrap:anywhere;margin:0;background:#f4f1e9;color:#183047;font:16px/1.85 "Microsoft YaHei",sans-serif}header,main{max-width:1400px;margin:0 auto;padding:32px}header{padding-top:48px}h1{font:42px/1.3 serif}h2{font:30px/1.5 serif}h3,strong{color:#805e25}article{background:#fffdf8;border:1px solid #ded5c6;padding:28px}nav{position:sticky;top:0;background:#f4f1e9;padding:10px 0;display:flex;gap:8px;overflow:auto}button{cursor:pointer;background:transparent;border:0;padding:14px;color:#183047;white-space:nowrap;font:inherit}button[aria-selected=true]{background:#183047;color:white}.table-wrap{overflow:auto;margin:24px 0}table{border-collapse:collapse;min-width:1100px;width:100%;font-size:14px}td,th{padding:12px;border:1px solid #ded5c6;vertical-align:top}th{background:#e9e3d6}tr:nth-child(even){background:#f8f5ef}[hidden]{display:none!important}@media(max-width:600px){header,main{padding:12px}article{padding:18px}h1{font-size:30px}}@media print{nav,header button{display:none}article[hidden]{display:block!important}article{break-before:page}table{min-width:0;font-size:10px}td,th{padding:4px}}'
    js="const tabs=[...document.querySelectorAll('[role=tab]')],panels=[...document.querySelectorAll('[role=tabpanel]')];function show(i){tabs.forEach((t,j)=>{t.setAttribute('aria-selected',String(i===j));t.tabIndex=i===j?0:-1;panels[j].hidden=i!==j;});}function route(){let i=tabs.findIndex(t=>t.id==='tab-'+location.hash.slice(1));show(i<0?0:i);}tabs.forEach((t,i)=>{t.onclick=()=>{show(i);history.replaceState(null,'','#'+t.id.slice(4));};t.onkeydown=e=>{let n=i;if(e.key==='ArrowRight')n=(i+1)%tabs.length;else if(e.key==='ArrowLeft')n=(i+tabs.length-1)%tabs.length;else if(e.key==='Home')n=0;else if(e.key==='End')n=tabs.length-1;else return;e.preventDefault();tabs[n].click();tabs[n].focus();};});route();addEventListener('hashchange',route);"
    embedded=json.dumps(combined,ensure_ascii=False).replace('</',r'<\/')
    doc='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼同店同币数值稿</title><style>'+css+'</style><header><h1>钓鱼同店同币<br>以基础收益表为唯一底数</h1><p>1鱼币＝1勋章＝$0.048 · Point全额 · 首获只返饵不加成</p><p>新增每日礼包主推20%活跃增强，40%为备选；拼图及礼包改配均待审，其余基线路径不含两提案。未改TSV或游戏代码。</p></header><main><nav role="tablist">'+tabs+'</nav>'+''.join(panels)+'</main><script id="fishing-daily-combined" type="application/json">'+embedded+'</script><script>'+js+'</script></html>'
    target=ROOT/'正式值_给98_20261109.html';target.write_text(doc,encoding='utf-8');(OUT/'钓鱼数值_含每日礼包_审稿.html').write_text(doc,encoding='utf-8')
    meta={'html_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'md_sha256':hashlib.sha256((ROOT/'正式值_给98_20261109.md').read_bytes()).hexdigest(),'daily_recommended_sha256':hashlib.sha256((OUT/'温和20/每日礼包模型.json').read_bytes()).hexdigest(),'daily_alternative_sha256':hashlib.sha256((OUT/'每日礼包模型.json').read_bytes()).hexdigest(),'puzzle_model_sha256':hashlib.sha256((ROOT/'收口_20261109/活跃拼图_2001/活跃拼图模型.json').read_bytes()).hexdigest(),'basis_model_sha256':hashlib.sha256(BASIS_MODEL.read_bytes()).hexdigest(),'panels':[z['key'] for z in parts]}
    standalone=BeautifulSoup(markdown.markdown(daily['md'],extensions=['tables']),'html.parser')
    for t in standalone.find_all('table'):t.wrap(standalone.new_tag('div',attrs={'class':'table-wrap'}))
    solo='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>钓鱼每日礼包活跃增强方案</title><style>'+css+'</style><main><article>'+str(standalone)+'</article></main><script id="fishing-daily-model" type="application/json">'+json.dumps({'recommended':mild,'alternative':strong},ensure_ascii=False).replace('</',r'<\/')+'</script></html>'
    (OUT/'每日礼包_单文件.html').write_text(solo,encoding='utf-8')
    (OUT/'每日礼包方案.md').write_text(daily['md'],encoding='utf-8')
    meta['standalone_sha256']=hashlib.sha256((OUT/'每日礼包_单文件.html').read_bytes()).hexdigest()
    (OUT/'生成记录.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(meta,ensure_ascii=False))

if __name__=='__main__':main()
