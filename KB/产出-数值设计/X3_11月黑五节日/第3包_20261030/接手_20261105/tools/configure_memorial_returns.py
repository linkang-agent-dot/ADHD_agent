"""Five July/August event cards; preserve old records and reuse eb's exact gate."""
from pathlib import Path
from collections import Counter
import ast,csv,hashlib,io,json,subprocess,sys
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'纪念卡返场补充';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');SRC='365dc4512f7f254f7f595f77ec4308b7d7c1bf5d';OLD='8c379769551a7536b232f6a1a1c4d2bfcf2e6c08'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def digest(b):return hashlib.sha256(b).hexdigest()
assert git('branch','--show-current').decode().strip()=='work/bf-slot-df-b776-20261105'
tree=ast.parse((R/'tools/configure_numeric_v1.py').read_text(encoding='utf-8'));cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Table')
scope={'csv':csv,'io':io,'Counter':Counter};exec(compile(ast.Module(body=[cls],type_ignores=[]),'<existing Table>','exec'),scope);Table=scope['Table']
def tab(n):return Table((W/'gdconfig/tsv'/(n+'.tsv')).read_bytes())
cards=[dict(card=79,item=180079,hero='爱莉希雅',event='世界杯（6/27上线、7月持续）',price=150,limit=99,source='210036',source_price=400),
 dict(card=80,item=180080,hero='霍普金斯',event='深海节（7月）',price=150,limit=99,source='134002',source_price=400),
 dict(card=83,item=180083,hero='阿米娜',event='马戏节（7/31起）',price=150,limit=5,source='134302',source_price=150),
 dict(card=84,item=180084,hero='阿米娜',event='马戏节（7/31起）',price=300,limit=1,source='134315',source_price=300),
 dict(card=88,item=180088,hero='克利欧佩特拉',event='尼罗（8月版本）',price=300,limit=3,source='134502',source_price=3000)]
mem=tab('MemorialCard__MemorialCard');levels=tab('MemorialCard__MemorialCardLevel');item=tab('Item__Item');exchange=tab('ActvExchange__ActvExchange');before={}
for j,d in enumerate(cards):
 c=mem.get(d['card']);ls=levels.select('Group',c['PropertyGroup']);it=item.get(d['item'])
 assert it['UseEffect']=='15' and it['UseParameter']==str(d['card'])
 d.update(name=c['Name'],group=c['PropertyGroup'],max_level=max(int(x['Level']) for x in ls),max_cards=sum(int(x['Num']) for x in ls),levels=[int(x['Num']) for x in sorted(ls,key=lambda x:int(x['Level']))],exchange_id=3791017+j,sort=975-j)
 assert d['limit']<=d['max_cards'] and d['limit']>0
 source=exchange.get(d['source']);assert source['ChangeItem']==str(d['item']) and int(source['Limit'])==d['limit'] and int(source['NeedItemNum'])==d['source_price']
 candidate=exchange.get('3791009').copy();candidate.update(ID=str(d['exchange_id']),ChangeItem=str(d['item']),ChangeItemNum='1',NeedItemNum=str(d['price']),Limit=str(d['limit']),Sort=str(d['sort']),Label='Text_ActvExchange_ReturningCommemorativeCards');candidate['道具名']=d['name']+'（纪念卡·返场）'
 if str(d['exchange_id']) in exchange.ids:assert exchange.get(d['exchange_id'])==candidate
 else:exchange.add(candidate)
 old=item.get(d['item']);obtain=old.get('ObtainID','').split('|') if old.get('ObtainID') else []
 if '965208' not in obtain:item.update(d['item'],ObtainID='|'.join(obtain+['965208']))
assert sum(d['price']*d['limit'] for d in cards)==31650

# The same GUI and server predicate are replayed, not rewritten. Preflight is
# pure: all three-way inputs and previews are kept under KB until GUI inspect.
paths=git('diff-tree','--no-commit-id','--name-only','-r',SRC).decode().splitlines();code=[]
for p in paths:
 if not p.endswith('.cs'):continue
 base=git('show',SRC+'^:'+p);theirs=git('show',SRC+':'+p);dest=W/p;current=dest.read_bytes() if dest.exists() else git('show',OLD+':'+p)
 folder=O/'代码承接'/p;folder.parent.mkdir(parents=True,exist_ok=True);files=[]
 for suffix,b in [('current',current),('base',base),('eb',theirs)]:
  f=Path(str(folder)+'.'+suffix);f.write_bytes(b.replace(b'\r\n',b'\n'));files.append(str(f))
 q=subprocess.run(['git','merge-file','-p',*files],capture_output=True);merged=Path(str(folder)+'.merged');merged.write_bytes(q.stdout)
 code.append({'path':p,'baseSHA256':digest(base),'currentSHA256':digest(current),'sourceSHA256':digest(theirs),'merge_exit':q.returncode,'preview':str(merged),'outputSHA256':digest(q.stdout),'materialized_before':dest.exists()})
assert len(code)==5 and all(x['merge_exit']==0 for x in code),code

# One new group label, plus the exact max-level localization supplied by eb.
tp=W/'gdconfig/tsv/i18n/Text__Text.tsv';raw=tp.read_bytes();rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));langs=rows[0]
translation={'cn':'返场纪念卡','en':'Returning Commemorative Cards','sp':'Tarjetas conmemorativas de regreso','fr':'Cartes commémoratives de retour','id':'Kartu Kenangan Kembali','de':'Wiederkehrende Gedenkkarten','kr':'복각 기념 카드','zh':'返場紀念卡','ru':'Вернувшиеся памятные карты','ua':"Повернені пам'ятні картки",'jp':'復刻記念カード','it':'Carte commemorative riproposte','pl':'Powracające karty pamiątkowe','po':'Cartões comemorativos de volta','tr':'Geri Dönen Anı Kartları','th':'การ์ดที่ระลึกรีรัน'}
template=next(r for r in rows if r and r[0]=='Text_Debrief_Src_MemorialCard').copy();template[0]='Text_ActvExchange_ReturningCommemorativeCards'
for j,k in enumerate(langs):
 if k in translation:template[j]=translation[k]
peer=list(csv.reader(io.StringIO(git('show',SRC+':gdconfig/tsv/i18n/Text__Text.tsv').decode('utf-8-sig')),delimiter='\t'))
maxrow=next(r for r in peer if r and 'Text_ActvExchange_MemorialCard_MaxLevel' in r[0].split('|'))
add=[]
for new in [template,maxrow]:
 existing=next((r for r in rows if r and new[0] in r[0].split('|')),None)
 if existing:assert existing==new
 else:add.append(new)
out=io.StringIO();csv.writer(out,delimiter='\t',lineterminator='\n').writerows(add)
text_after=raw+(b'\n' if raw and not raw.endswith(b'\n') else b'')+out.getvalue().encode('utf-8')
outputs={'ActvExchange__ActvExchange':exchange.bytes(),'Item__Item':item.bytes()}
plan={'parent_snapshot':OLD,'code_source':SRC,'cards':cards,'added_finite_depth':31650,'new_finite_depth':152498,'currency':3791002,'entry_currency_not_accepted':3791001,'shop_rows':21,'title_key':template[0],'code':code,'text_added_keys':[r[0] for r in add],
 'pricing_basis':'同类马戏福箱1517→集市1343：基础134302=150勋章、高级134315=300；旧卡返场按基础150，88按高级300。原5卡限购99/99/5/1/3保留；不同币种原价不是同面值直比。',
 'exclusions':['81/82是伟大航道海妖爬塔100575~578，不是节日卡','89为常驻航海，另列扩展候选，本次不自动纳入','90/85/87/91按09-09定稿及iGame实查W1 09-07~13/W2 09-16起，为9月周年；8月旧计划不是实际投放月份'],
 'applied':'--apply' in sys.argv}
if '--apply' in sys.argv:
 import os
 inspection=O/'gui-evidence.json';assert inspection.exists(),'GUI inspection must precede code replay'
 gate=subprocess.run(['python',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py','check','--manifest',str(inspection),'--phase','inspect'],capture_output=True)
 assert gate.returncode==0,gate.stdout+gate.stderr
 for n,b in outputs.items():
  p=W/'gdconfig/tsv'/(n+'.tsv');backup=O/('before_'+n+'.tsv')
  if not backup.exists():backup.write_bytes(p.read_bytes())
  p.write_bytes(b)
 backup=O/'before_Text__Text.tsv'
 if not backup.exists():backup.write_bytes(raw)
 tp.write_bytes(text_after)
 for c in code:
  p=W/c['path'];p.parent.mkdir(parents=True,exist_ok=True);backup=O/'代码写前备份'/c['path'];backup.parent.mkdir(parents=True,exist_ok=True)
  if p.exists() and not backup.exists():backup.write_bytes(p.read_bytes())
  p.write_bytes(Path(c['preview']).read_bytes())
 m=json.loads(inspection.read_text(encoding='utf-8'));m['targets']={str(W/c['path']):digest((W/c['path']).read_bytes()) for c in code};inspection.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
(O/'返场配置计划.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'applied':plan['applied'],'cards':[(x['card'],x['name'],x['price'],x['limit'],x['max_cards']) for x in cards],'new_shop_rows':21,'added_depth':31650,'new_finite_depth':152498,'clean_code_replays':len(code)},ensure_ascii=False))
