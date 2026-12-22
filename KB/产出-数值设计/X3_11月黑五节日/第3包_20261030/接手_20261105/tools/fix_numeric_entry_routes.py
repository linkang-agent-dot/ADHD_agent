"""Close review findings with real ItemObtain routes and clean child-pack presentation."""
from pathlib import Path
import sys,csv,io,json
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';sys.path.insert(0,str(R/'tools'))
from configure_numeric_v1 import W,Table
backup=E/'entry_route_fix';backup.mkdir(exist_ok=True)
def load(n):
 p=W/'gdconfig/tsv'/f'{n}.tsv';raw=p.read_bytes();(backup/f'{n}.before.tsv').write_bytes(raw);return p,Table(raw)
ap,ao=load('ActvOnline__ActvOnline');p,obtain=load('ItemObtain__ItemObtain');start=max(int(k) for k in obtain.ids if k.isdigit())+1;routes={}
for j,(act,name) in enumerate([('103791','星璃老虎机'),('103793','兑换商店')]):
 key=start+j;d=obtain.get('553');d.update(ID=str(key),备注='老虎机数值v1实际获取入口',Sort='1006',Value=act,ObtainIcon=ao.get(act)['ActvIcon'],ObtainName=name,ObtainDesc='通过活动获取');obtain.add(d);routes[act]=key
p.write_bytes(obtain.bytes())
p,items=load('Item__Item')
for k in ['3791001','3791003','3791004','5304403','5304405','5304411']:items.update(k,ObtainID=routes['103791'],ObtainTips='')
for k in ['3791002','5304412']:items.update(k,ObtainID=routes['103793'],ObtainTips='')
ids=items.get('1230')['ObtainID'].split('|');ids.append(str(routes['103793']));items.update('1230',ObtainID='|'.join(dict.fromkeys(ids)));p.write_bytes(items.bytes())
p,packs=load('Pack__Pack')
for k in range(3791100,3791107):packs.update(k,MainBg='',BottomBg='',OtherBottomBg='',ContentBg='',MallContentBg='')
p.write_bytes(packs.bytes())
# Six distinct symbol graphics. The sixth is a coin motif; probability UI shows its actual medal prizes.
p,slot=load('ActvSlotMachine__ActvSlotMachine');slot.update('103791',SymbolItems='3791003,19003,4302,3791002,52003,3791001');p.write_bytes(slot.bytes())
# Complete the 14 imported QA reward sequence numbers too; no RewardID or reward content changes.
p,rewards=load('Reward__Reward');legacy=[str(k) for k in range(37910101,37910115)];top=max(int(k) for k in rewards.ids if k.isdigit());seqmap={}
for j,k in enumerate(legacy):
 if k in rewards.ids:rewards.update(k,ID=top+j+1);seqmap[k]=top+j+1
p.write_bytes(rewards.bytes())
# Reuse already complete authoritative translations, keeping all shared aliases untouched.
p=W/'gdconfig/tsv/i18n/Text__Text.tsv';raw=p.read_bytes();lines=raw.decode('utf-8-sig').splitlines(keepends=True);rs=list(csv.reader(lines,delimiter='\t'));langs=rs[0][3:19]
def vals(key):return next(r[3:19] for r in rs[4:] if r and key in r[0].split('|') and all(r[3:19]))
activity=vals('TXT_ActvOnline_ActvName_103791');shop=vals('TXT_ActvOnline_ActvName_103793');desc=next(r[3:19] for r in rs[4:] if len(r)>18 and r[3]=='通过活动获取' and all(r[3:19]));new={}
for act,translations in [('103791',activity),('103793',shop)]:
 new[f'TXT_ItemObtain_ObtainName_{routes[act]}']=dict(zip(langs,translations));new[f'TXT_ItemObtain_ObtainDesc_{routes[act]}']=dict(zip(langs,desc))
b=io.StringIO();writer=csv.writer(b,delimiter='\t',lineterminator='\n')
for key,translations in new.items():
 assert not any(r and key in r[0].split('|') for r in rs),key
 writer.writerow([key,'AI','']+[translations[l] for l in langs]+['']*9)
(backup/'Text.before.tsv').write_bytes(raw);p.write_bytes(raw+(b'\n' if not raw.endswith(b'\n') else b'')+b.getvalue().encode('utf-8'))
(backup/'receipt.json').write_text(json.dumps({'routes':routes,'jump_type':24,'obtain_type':5,'source_route':553,'full_16_language_keys':new,'pack_fields_cleared':['MainBg','BottomBg','OtherBottomBg','ContentBg','MallContentBg'],'symbol6_graphic':3791001,'symbol6_actual_reward':'3791002 x2/x6; no entrance coin paid back','imported_QA_reward_seq_map':seqmap,'runtime':'not_verified'},ensure_ascii=False,indent=2),encoding='utf-8')
print('Real ItemObtain routes:',routes,'4keys x16; 7child pack backgrounds cleared; six distinct symbols; 14 legacy QA row seqs normalized')
