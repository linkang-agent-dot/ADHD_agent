"""Confirm existing calibrated chest; rename it explicitly, never add duplicate loot."""
from pathlib import Path
from collections import Counter
import ast,csv,hashlib,io,json,subprocess
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'P2兑换币宝箱补充';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');BASE='a468cd57b09db3f58e2d42cd0350d6798ca99da0'
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='work/bf-slot-df-b776-20261105'
tree=ast.parse((R/'tools/configure_numeric_v1.py').read_text(encoding='utf-8'));scope={'csv':csv,'io':io,'Counter':Counter};cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Table');exec(compile(ast.Module(body=[cls],type_ignores=[]),'<raw-record Table>','exec'),scope)
p=W/'gdconfig/tsv/Item__Item.tsv';raw=p.read_bytes();t=scope['Table'](raw);chest=t.get(3791003)
assert chest['UseEffect']=='2' and chest['UseParameter']=='379701' and chest['Name']=='星璃勋章宝箱'
before={p:raw};t.update(3791003,Name='星璃兑换币宝箱');outputs={p:t.bytes()}
names={'cn':'星璃兑换币宝箱','en':'Celeste Exchange Currency Chest','sp':'Cofre de moneda de intercambio de Celeste','fr':'Coffre de monnaie d’échange de Céleste',
'id':'Peti Mata Uang Penukaran Xingli','de':'Celeste-Tauschwährungstruhe','kr':'성리 교환 재화 상자','zh':'星璃兌換幣寶箱','ru':'Сундук обменной валюты Селесты',
'ua':'Скриня обмінної валюти Селести','jp':'セレステの交換通貨宝箱','it':'Forziere di Valuta di Scambio di Celeste','pl':'Skrzynia Waluty Wymiany Celeste',
'po':'Baú de Moedas de Troca da Celeste','tr':'Celeste Takas Parası Sandığı','th':'หีบเหรียญแลกเปลี่ยนเซเลสต์'}
p=W/'gdconfig/tsv/i18n/Text__Text.tsv';raw=p.read_bytes();before[p]=raw;lines=raw.decode('utf-8-sig').splitlines(keepends=True);reader=csv.reader(lines,delimiter='\t');rows=[];records=[];last=0
for row in reader:rows.append(row);records.append(''.join(lines[last:reader.line_num]));last=reader.line_num
langs=rows[0][3:19];assert set(langs)==set(names)
ids=[i for i,x in enumerate(rows) if x and 'TXT_Item_Name_3791003' in x[0].split('|')];assert len(ids)==1
i=ids[0];row=rows[i].copy();assert row[0]=='TXT_Item_Name_3791003';row[3:19]=[names[k] for k in langs]
s=io.StringIO();csv.writer(s,delimiter='\t',lineterminator='\n').writerow(row);records[i]=s.getvalue();outputs[p]=(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+''.join(records).encode('utf-8')
for p,b in before.items():
 backup=O/('修改前_'+p.name);assert not backup.exists();backup.write_bytes(b)
for p,b in outputs.items():p.write_bytes(b)
receipt={'base_ref':BASE,'item':3791003,'old_name':'星璃勋章宝箱','new_name':'星璃兑换币宝箱','currency_item':3791002,'currency_actual_name':'星璃纪念勋章',
 'currency_alias':'星璃兑换币（同一道具，不是新增第三币）','new_items':0,'numerical_changes':0,'names_16':names,
 'confirmed_numeric':{'box_reward_group':379701,'contents':[[3791002,5,7000],[3791002,10,2500],[3791002,20,500]],'mean_coins':7,
 'two_matching_box_symbols':{'reward_group':379202,'chests':1,'weight':25005,'probability':.025005},'three_matching_box_symbols':{'reward_group':379203,'chests':2,'weight':10000,'probability':.01}},
 'before':{str(p):hashlib.sha256(b).hexdigest() for p,b in before.items()},'after':{str(p):hashlib.sha256(b).hexdigest() for p,b in outputs.items()},
 'reason':'既有v1已落同类结构，按用户认可正式确认数值并明确箱名；不重复新增/叠箱，不额外复制P2机甲和自选箱奖励。'}
(O/'配置改动.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'item':3791003,'name':names['cn'],'changed_tables':2,'names_languages':16,'new_items':0,'numeric_changes':0,'box_mean':7},ensure_ascii=False))
