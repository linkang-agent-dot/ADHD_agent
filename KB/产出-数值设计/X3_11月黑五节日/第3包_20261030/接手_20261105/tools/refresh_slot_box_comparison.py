"""Refresh visible payout tables from current TSVs; distinguish direct and box outputs."""
from pathlib import Path
from fractions import Fraction as F
from collections import defaultdict
import csv,io,json,re,datetime,hashlib
import markdown

R=Path(__file__).resolve().parents[1];W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
D=R/'宝箱展开与福箱对比_当前版';D.mkdir(exist_ok=True)
def tab(name):
 p=next((W/'gdconfig/tsv').rglob('*__'+name+'.tsv'))
 a=list(csv.reader(io.StringIO(p.read_text(encoding='utf-8')),delimiter='\t'))
 return p,[dict(zip(a[5],x)) for x in a[6:] if x and x[0]]
source={};tables={}
for n in ['ActvSlotMachineReward','Item','Reward']:
 p,tables[n]=tab(n);source[str(p.relative_to(W))]=hashlib.sha256(p.read_bytes()).hexdigest()
items={r['ID']:r for r in tables['Item']};rewards=defaultdict(list)
for r in tables['Reward']:rewards[r['RewardID']].append(r)
pool=[r for r in tables['ActvSlotMachineReward'] if r['Group']=='103791'];total=sum(int(r['Weight']) for r in pool);assert total==1000000
direct=defaultdict(F)
for r in pool:
 for v in rewards[r['RewardID']]:
  assert v['ItemType']=='1' and not v['MaxNum']
  direct[v['ItemID']]+=F(int(r['Weight']),total)*int(v['MinNum'])
assert '19003' not in direct and '11004' not in direct
assert direct['55015']==F('0.108') and direct['3791005']==F('0.038995')
full=defaultdict(F,direct);contents={}
for iid in ['3791003','3791005']:
 group=items[iid]['UseParameter'];rs=rewards[group];weights=[int(v['DropPara']) for v in rs];den=sum(weights)
 details=[]
 for v,weight in zip(rs,weights):
  assert v['ItemType']=='1' and not v['MaxNum']
  p=F(weight,den);q=int(v['MinNum']);full[v['ItemID']]+=direct[iid]*p*q
  details.append({'item':v['ItemID'],'quantity':q,'probability':p,'per_box':p*q,'per_1000_spins':direct[iid]*p*q*1000})
 contents[iid]=details;del full[iid]
names={iid:items[iid]['Name'] for iid in set(direct)|set(full)}
baseline=json.loads((R/'福箱期望返还_2042/福箱对老虎机_期望返还测算.json').read_text(encoding='utf-8'))
box=baseline['box'];unit={k:F(str(v['unit_gems']))/500 for k,v in box['direct_items'].items() if v['unit_gems'] is not None}
e=json.loads((R/'随机养成箱与船只技能_用户调整/配置落表证据.json').read_text(encoding='utf-8'))
unit.update({str(x['item_id']):F(str(x['outcome_USD']))/x['quantity'] for x in e['box_contents']})
unit['55015']=F(1);unit['3791002']=F(24,500)
slot_ev=sum(q*unit[i] for i,q in full.items());assert abs(float(slot_ev)-.70330736)<1e-10
assert full['3791002']==F('5.478445')
def num(v,n=6):return f'{float(v):,.{n}f}'.rstrip('0').rstrip('.')
def item(i,q=None):return f"{items[i]['Name']}（{i}）"+(f'×{q}' if q is not None else '')
direct_rows=[]
for iid in ['3791003','55015','3791005','3791002','52003']:
 direct_rows.append(f"|{item(iid)}|{num(direct[iid])}|{num(direct[iid]*1000)}|"+('须开箱，内容见下表' if iid in contents else '直接到账')+'|')
detail=[]
for iid in ['3791003','3791005']:
 detail.append(f"### {item(iid)}：每1000次抽奖平均获得{num(direct[iid]*1000)}箱\n\n每箱随机一种；下列箱内产出仅在使用宝箱后获得。\n\n|箱内实际物品|每箱中奖数量|概率|每箱期望数量|每1000次抽奖的箱内期望产出|\n|---|---:|---:|---:|---:|")
 for x in contents[iid]:
  detail.append(f"|{item(x['item'])}|{x['quantity']:,}|{num(x['probability']*100)}%|{num(x['per_box'])}|{num(x['per_1000_spins'])}|")
 if iid=='3791003':detail.append('\n每箱平均7勋章；每1000抽开箱平均315.035勋章。主池直接勋章5163.41枚，合计5478.445枚。宝箱本身不再另加一次价值。\n')
 else:
  cats={'英雄':['52003','19003'],'船只':['55101','55100'],'海妖':['1142'],'加速':['11004']}
  category='、'.join(k+num(sum(x['probability'] for x in contents[iid] if x['item'] in ids)*100)+'%' for k,ids in cats.items())
  detail.append('\n类别：'+category+'；每箱期望$1.60，每1000抽箱内期望$62.392。箱内技能书/加速不属于主池直接奖励。\n')
order=['55015','19003','11004','52003','55101','55100','1142','19002','11003','11002','5003']
comparison=[]
for iid in order:
 old=box['direct_items'].get(iid);bq=F(str(old['quantity'])) if old else F(0);sq=full.get(iid,F(0));u=unit[iid]
 origin=('直接＋养成箱' if iid=='52003' else '养成箱内' if iid in ['19003','11004','55101','55100','1142'] else '主池直接' if sq else '本池无此产出')
 comparison.append(f"|{item(iid)}|${num(u,8)}/个|{num(bq*1000)}|${num(bq*u)}|{num(sq*1000)}|{origin}|${num(sq*u)}|")
comparison.append(f"|勋章：黑五1243／星璃3791002|共同兑换标尺$0.048/枚|{num(F(str(box['medals']))*1000)}|${num(F(str(box['medal_contribution_gems']))/500)}|{num(full['3791002']*1000)}|直接＋兑换币宝箱|${num(full['3791002']*unit['3791002'])}|")
comparison.append(f"|合计：主池＋开箱，不含阶段/皮肤|—|—|**${num(F(str(box['EV_USD'])),8)}**|—|不重复计算箱体|**${num(slot_ev,8)}**|")
section='''## 当前主池、宝箱展开与福箱完整产出对比

**本节已按当前WT重算。** 对比继续使用福箱；先区分“主池直接到账”和“使用宝箱后开出”，再合并比较最终实物。技能书与加速已经从主池直接奖励中移除，阶段/兑换中的同款物品仍保留。

同舟共济（55015）直接按用户定的**$1/片**，不反查或反推钻石价。本表统一用美元估值，勋章仍沿两店相同金属档的共同标尺；不是现金兑现价。均值不保证每人实际拿到同样数量。

### 主池直接获得什么

|直接奖励|每1次基础抽奖期望数量|每1000次基础抽奖期望数量|到账方式|
|---|---:|---:|---|
'''+ '\n'.join(direct_rows)+'''

第六个老虎机币图案实际给星璃勋章，不返入场币。下面把两种宝箱分别展开，主池图案不是直接抽出所有箱内材料。

'''+ '\n'.join(detail)+'''
### 全部宝箱打开后：福箱与老虎机逐物品比较

数量按每1000次1倍基础抽奖展示；价值列按单次抽奖展示。福箱已含每开一次固定1勋章。两边均不含阶段/每日/兑换后再次换出的物品、BP、累充和榜奖，避免重复算价值。

|最终实际物品|单价口径|福箱每1000次数量|福箱贡献$/次|老虎机每1000次数量|老虎机来源|老虎机贡献$/次|
|---|---|---:|---:|---:|---|---:|
'''+ '\n'.join(comparison)+'''

普通/私密皮仅固定累计阶段；福箱随机艾琳娜皮肤另列，未按0估值后混入材料合计。两处图案替换保留原投放预算，因此合计仍为老虎机$0.70330736对福箱$0.77939358，单抽低9.7622%，但实际物品分布已经改变。

### 兑换也类比福箱：同商品价格、数量、限购逐档对照

原15档继续按福箱1:1，完整逐行表见“福箱逐档兑换”。例如万能传奇信物52003×1：100勋章限5／200勋章限100；传奇技能书19003×1：20勋章限300；神秘金属55101×1：25勋章限100；头像框5304412×1：1000勋章限1；万能互动信物1230×1：10000勋章限3。

同价格不代表同速度：每1000抽，福箱平均4249.964枚勋章，老虎机5478.445枚，多28.9057%。下表按各自平均余额取整，且只购买该行商品，已经扣除限购；每行是互斥的单品预算示例，不是实际期望购买数或保证收益。

|同类商品|两店共同价格/限购|福箱1000抽均值预算能买|老虎机1000抽均值预算能买|
|---|---|---:|---:|
|头像框：福箱5304712／老虎机5304412，各×1|1000勋章/限1|1|1|
|万能传奇信物52003×1，折扣档|100勋章/限5|5|5|
|传奇技能书19003×1|20勋章/限300|212|273|
|通用技能碎片55000×1|200勋章/限100|21|27|
|神秘金属55101×1|25勋章/限100|100|100|
|万能互动信物1230×1|10000勋章/限3|0|0|

原15档商品的数量、价格、限购仍逐档1:1；这张表只补充产币速度和限购如何影响实际消费能力。

老虎机另加五张返场卡和无限加速，不能称与福箱完全同一商店：有限池152498勋章，福箱120848；卡满级者停售后有效容量会减少。新增商品的价格与限购仍在原逐档表明确列出。
'''
tuning_file=R/'随机养成箱_技能书增权_20261106/概率调整回执.json'
if tuning_file.exists():
 tuning=json.loads(tuning_file.read_text(encoding='utf-8'))
 tuning_rows='\n'.join(f"|{item(x['item'],x['quantity'])}|{num(F(str(x['old_probability']))*100)}%|{num(F(str(x['new_probability']))*100)}%|" for x in tuning['applied_recommendation'])
 tuning_note='''### 本轮资源箱：技能书上调、信物下调

用户要求提高技能书、降低信物；具体幅度先按推荐落本地实测。为保留每箱$1.60的既有期望预算，神秘金属和高级木板各让出2.5个百分点，海妖经验与加速不动。

|箱内物品和单次给量|调整前|当前概率|
|---|---:|---:|
'''+tuning_rows+'''

每1000次抽奖，箱内技能书11.30855→13.453275本，箱内信物0.38995→0.194975枚；包括主池直接信物后，信物总量27.38495→27.189975枚。**只减箱内信物，主池直接信物概率没有改变。** 箱均值仍$1.60，方差由0.832降到0.480美元平方；单抽总期望、皮肤耗币门槛及兑换价格不变。

'''
 section=section.replace('### 主池直接获得什么',tuning_note+'### 主池直接获得什么',1)
# Replace actual visible tables, not just the introductory banner.
main=R/'数值配置_v1_1502/数值配置_v1说明.md';oldmd=main.read_text(encoding='utf-8');mainhtml=main.with_suffix('.html');oldhtml=mainhtml.read_text(encoding='utf-8')
previous=(D/'宝箱展开与福箱完整对比.md').read_text(encoding='utf-8') if (D/'宝箱展开与福箱完整对比.md').exists() else ''
refresh=bool(previous and previous in oldmd)
backup=D/'修改前';backup.mkdir(exist_ok=True)
for p in [main,mainhtml]:
 b=backup/p.name
 if not b.exists():b.write_bytes(p.read_bytes())
def md_tables(text,fn):
 return re.sub(r'(?m)^\|[^\n]*\|\n(?:\|[^\n]*\|\n?)+',lambda m:fn(m.group(0)),text)
counts=defaultdict(int)
def fix_md(t):
 if '福箱期望数量' in t.splitlines()[0] and '老虎机期望数量' in t.splitlines()[0]:counts['comparison_md']+=1;return section+'\n'
 if '实际图案组合' in t.splitlines()[0]:
  counts['pool_md']+=1
  t=t.replace('两个相同：传奇技能书（19003）×1','两个相同：同舟共济碎片（55015）').replace('三个相同：传奇技能书（19003）×1','三个相同：同舟共济碎片（55015）')
  t=t.replace('|传奇技能书（19003）×1|','|同舟共济碎片（55015）×2|').replace('|传奇技能书（19003）×3|','|同舟共济碎片（55015）×6|')
  t=t.replace('1小时通用加速（11004）','星璃养成资源箱（3791005）');return t
 if '每日配置行' in t.splitlines()[0]:counts['daily_md']+=1;return t.replace('传奇技能书（19003）','同舟共济碎片（55015）').replace('1小时通用加速（11004）','星璃养成资源箱（3791005）')
 return t
newmd=md_tables(oldmd,fix_md)
if refresh:
 assert newmd.count(previous)==1
 newmd=newmd.replace(previous,section,1);counts['comparison_md']=1
newmd=newmd.replace('## 期望返还主表：同一24钻勋章标尺','## 单抽产出对比：当前六图案与开箱结果')
oldintro='下表逐项展开“抽1次”的期望数量与贡献；“本池不投”只说明奖池未包含该物品，**无锚外显不当成价值0**。概率皮肤放到皮肤表，不加进材料合计。'
newmd=newmd.replace(oldintro,'以下从当前配置重新展开直接奖励和箱内奖励；兑换继续对照福箱，皮肤/阶段另列。')
oldpara='每消耗星璃老虎机币（3791001）×1，主池开箱后的勋章期望为5.478445枚；传奇技能书（19003）、1小时通用加速（11004）、万能传奇信物（52003）分别约0.054、0.038995、0.026995件，和勋章结果互斥。原4302已从主池移除，避免15000钻最高选项带来过量资源。'
newpara=f"每消耗星璃老虎机币（3791001）×1，直接同舟共济碎片55015期望0.108片、养成箱3791005期望0.038995箱；全部开箱后技能书19003为{num(full['19003'],9)}本、1小时加速11004为{num(full['11004'],9)}个，万能传奇信物52003直接加箱内共{num(full['52003'],9)}枚。勋章直接加箱内为5.478445枚；具体来源见本页宝箱展开表。"
if oldpara in newmd:newmd=newmd.replace(oldpara,newpara)
else:
 newmd,n=re.subn(r'每消耗星璃老虎机币（3791001）×1，直接同舟共济碎片55015期望.*?具体来源见本页宝箱展开表。',lambda _:newpara,newmd,count=1);assert n==1
# Keep unselected old allocation studies available as visibly collapsed history.
def hide_old_md(t):
 h=t.splitlines()[0]
 if ('预算路径' in h and '书含阶段' in h) or ('预算代表' in h and '数量期望' in h) or '对齐候选每抽期望量' in h:
  return '<details><summary>历史材料结构表（已被当前六图案替代，不作现行投放）</summary>\n\n'+t+'\n</details>\n'
 return t
if not refresh:newmd=md_tables(newmd,hide_old_md)
rendered=markdown.markdown(section,extensions=['tables'])
def fix_html(m):
 t=m.group(0);header=t[:t.find('</thead>')+8] if '</thead>' in t else t[:1000]
 if '福箱期望数量' in header and '老虎机期望数量' in header:counts['comparison_html']+=1;return rendered
 if '实际图案组合' in header:
  counts['pool_html']+=1
  t=t.replace('两个相同：传奇技能书（19003）×1','两个相同：同舟共济碎片（55015）').replace('三个相同：传奇技能书（19003）×1','三个相同：同舟共济碎片（55015）')
  t=t.replace('<td>传奇技能书（19003）×1</td>','<td>同舟共济碎片（55015）×2</td>').replace('<td>传奇技能书（19003）×3</td>','<td>同舟共济碎片（55015）×6</td>')
  return t.replace('1小时通用加速（11004）','星璃养成资源箱（3791005）')
 if '每日配置行' in header:counts['daily_html']+=1;return t.replace('传奇技能书（19003）','同舟共济碎片（55015）').replace('1小时通用加速（11004）','星璃养成资源箱（3791005）')
 if not refresh and (('预算路径' in header and '书含阶段' in header) or ('预算代表' in header and '数量期望' in header) or '对齐候选每抽期望量' in header):
  return '<details><summary>历史材料结构表（已被当前六图案替代，不作现行投放）</summary>'+t+'</details>'
 return t
newhtml=re.sub(r'<table\b[^>]*>.*?</table>',fix_html,oldhtml,flags=re.S|re.I)
if refresh:
 previous_render=markdown.markdown(previous,extensions=['tables']);assert newhtml.count(previous_render)==1
 newhtml=newhtml.replace(previous_render,rendered,1);counts['comparison_html']=1
newhtml=newhtml.replace('期望返还主表：同一24钻勋章标尺','单抽产出对比：当前六图案与开箱结果')
# HTML markdown renders this paragraph as plain text, without embedded formatting.
if oldpara in newhtml:newhtml=newhtml.replace(oldpara,newpara)
else:
 newhtml,n=re.subn(r'每消耗星璃老虎机币（3791001）×1，直接同舟共济碎片55015期望.*?具体来源见本页宝箱展开表。',lambda _:newpara,newhtml,count=1);assert n==1
for k in ['comparison_md','comparison_html','pool_md','pool_html','daily_md','daily_html']:assert counts[k]==1,(k,counts)
assert num(full['19003'],9) in newmd and '养成箱内' in newhtml
main.write_text(newmd,encoding='utf-8');mainhtml.write_text(newhtml,encoding='utf-8')
(D/'宝箱展开与福箱完整对比.md').write_text(section,encoding='utf-8')
css='body{max-width:1350px;margin:35px auto;padding:0 24px;background:#faf7ef;color:#122c45;font:16px/1.7 sans-serif}h2,h3{color:#81541d}table{border-collapse:collapse;width:100%;margin:16px 0}th,td{border:1px solid #d2c5af;padding:9px;text-align:left}th{background:#e8dfcf}a{color:#175b8b}'
(D/'宝箱展开与福箱完整对比.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>当前宝箱展开与福箱对比</title><style>'+css+'</style><body>'+rendered+'</body></html>',encoding='utf-8')
def encode(x):
 if isinstance(x,F):return float(x)
 raise TypeError(type(x))
result={'at':datetime.datetime.now().astimezone().isoformat(),'source_sha256':source,'direct_per_spin':dict(direct),'box_contents':contents,'full_opened_per_spin':dict(full),'slot_EV_USD':slot_ev,'box_EV_USD':box['EV_USD'],'updated_tables':dict(counts),'configuration_modified':False,'comparison_basis':'same-value goods and medal anchor; no visit; stages/skins/exchanges/BP excluded from pool EV; boat uses user USD price directly'}
(D/'当前产出_重算证据.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=encode),encoding='utf-8')
print(json.dumps({'updated_tables':dict(counts),'slot_EV_USD':float(slot_ev),'direct_book_or_speed':False,'report':str(D/'宝箱展开与福箱完整对比.html')},ensure_ascii=False))
