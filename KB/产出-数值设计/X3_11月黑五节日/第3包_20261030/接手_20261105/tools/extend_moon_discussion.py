"""Append the 14:43 read-only moon-ticket audit to frozen 14:39 deliverables.

The approved price directions and numeric model remain unchanged. Preserve dated
14:39 files/evidence, and publish a new dated artifact plus canonical entry points.
"""
from pathlib import Path
import hashlib,html,json,re
import markdown

R=Path(__file__).resolve().parents[1]
OLD=R/'整体数值_用户口径_1439_证据'
E=R/'整体数值_用户口径_1443_证据';E.mkdir(exist_ok=True)
M=R/'月亮球兑换券_调查证据'
md=(R/'03_老虎机整体数值_讨论稿_20261105_1439.md').read_text(encoding='utf-8-sig')
ht=(R/'03_老虎机整体数值_讨论稿_20261105_1439.html').read_text(encoding='utf-8-sig')
body=(M/'月亮球调查.md').read_text(encoding='utf-8')
decision={'id':58,'status':'细则建议','topic':'月亮球券承接','current':'不投P2月亮球兑换券（111130223），不复用弹珠币（1215）/高级兑换券（1218）/黑五纪念勋章（1243）；普通兑换沿拟新增星璃兑换币','basis':'当前远端589 TSV无该P2物品；数仓证实弹珠候选仍有存量与兑换出口','options':'推荐本期独立币；借旧币或第三币均另重算','impact':'本轮增量投放/ROI为0；借旧币会引入往期余额跨店兑物敞口','question':'是否采用独立星璃兑换币承接P2普通货币作用？'}
pending=['细则建议 58',decision['topic']+'：'+decision['current'],decision['basis'],decision['options'],decision['impact'],decision['question']]
mdrow='|'+'|'.join(pending)+'|'
htrow='<tr>'+''.join('<td>'+html.escape(x)+'</td>' for x in pending)+'</tr>'
assert md.count('## 待拍板清单')==1
md=md.replace('## 待拍板清单',body+'\n\n## 待拍板清单',1)
assert md.count('现役已核事实：耳语1/亲昵2')==1
md=md.replace('\n\n现役已核事实：耳语1/亲昵2','\n'+mdrow+'\n\n现役已核事实：耳语1/亲昵2',1)
assert ht.count('id="tab-11"')==1 and ht.count('id="panel-11"')==1
ht=ht.replace('id="tab-11"','id="tab-12"').replace('aria-controls="panel-11"','aria-controls="panel-12"').replace('data-tab="11"','data-tab="12"').replace('id="panel-11"','id="panel-12"').replace('aria-labelledby="tab-11"','aria-labelledby="tab-12"')
tab='<button role="tab" id="tab-11" aria-controls="panel-11" aria-selected="false" tabindex="-1" data-tab="11">月亮球兑换券调查</button>'
ht=ht.replace('<button role="tab" id="tab-12"',tab+'<button role="tab" id="tab-12"',1)
def render(s):return markdown.markdown(s,extensions=['tables']).replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
newpanel='<section class="panel" role="tabpanel" id="panel-11" aria-labelledby="tab-11" hidden>'+render(body)+'</section>'
ht=ht.replace('<section class="panel" role="tabpanel" id="panel-12"',newpanel+'<section class="panel" role="tabpanel" id="panel-12"',1)
p=ht.index('id="panel-12"');end=ht.index('</tbody>',p);ht=ht[:end]+htrow+ht[end:]
ht=ht.replace('仅文档与离线测算，未写配置。','仅文档与离线测算，未写配置。另附14:43月亮球券只读调查；P2商店精确比例待补源。',1)
check=E/'新增调查独立复查.json'
if check.exists():
    d=json.loads(check.read_text(encoding='utf-8-sig'))
    rows=[[x.get('rule',''), '通过' if x.get('passed') else '待补/人工',x.get('detail','')] for x in d.get('checks',[])]
    review='\n\n### 新增调查独立复查\n\n'+d.get('summary','')+'\n\n'
    review+='|检查|结果|意见|\n|---|---|---|\n'+'\n'.join('|'+'|'.join(v.replace('|','／') for v in row)+'|' for row in rows)
    review+='\n\n'+'\n'.join('- '+x for x in d.get('human_review',[]))
    md=md.replace('\n\n## 待拍板清单',review+'\n\n## 待拍板清单',1)
    p=ht.index('id="panel-11"');end=ht.index('</section>',p);ht=ht[:end]+render(review)+ht[end:]
for ext,value in [('md',md),('html',ht)]:
    p=R/f'03_老虎机整体数值_讨论稿_20261105_1443.{ext}';p.write_text(value,encoding='utf-8')
    (R/f'03_老虎机整体数值_讨论稿.{ext}').write_bytes(p.read_bytes())
(E/'计算结果.json').write_bytes((OLD/'计算结果.json').read_bytes())
dec=json.loads((OLD/'决策清单.json').read_text(encoding='utf-8-sig'));assert len(dec)==57;dec.append(decision)
(E/'决策清单.json').write_text(json.dumps(dec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files=[R/f'03_老虎机整体数值_讨论稿{x}.{ext}' for x in ['', '_20261105_1443'] for ext in ['md','html']]+[E/'计算结果.json',E/'决策清单.json']
(E/'交付指纹.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'tabs':13,'decisions':58,'numeric_model_unchanged':True,'dated_html':str(files[3]),'extra_review_attached':check.exists()},ensure_ascii=False))
