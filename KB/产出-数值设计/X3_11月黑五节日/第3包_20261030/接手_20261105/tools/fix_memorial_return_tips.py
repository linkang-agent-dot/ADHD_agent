"""Fix actual MemorialCard/Item source text and its16-language live aliases."""
from pathlib import Path
from collections import Counter
import ast,csv,hashlib,io,json,subprocess
R=Path(__file__).resolve().parents[1];W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');O=R/'数值配置_v1_1502/纪念卡返场补充'
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='work/bf-slot-df-b776-20261105'
tree=ast.parse((R/'tools/configure_numeric_v1.py').read_text(encoding='utf-8'));scope={'csv':csv,'io':io,'Counter':Counter};cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Table');exec(compile(ast.Module(body=[cls],type_ignores=[]),'<existing raw-record Table>','exec'),scope)
Table=scope['Table'];before={};tables={}
for n in ['MemorialCard__MemorialCard','Item__Item','ActvExchange__ActvExchange']:
 p=W/'gdconfig/tsv'/f'{n}.tsv';before[p]=p.read_bytes();tables[n]=Table(before[p])
langs=['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
suffix={
'cn':'也可在星璃老虎机返场兑换开放期间获得。','en':'Also available from returning Commemorative Cards in the Slot Machine exchange while the event is open.',
'sp':'También disponible como carta conmemorativa de regreso en el canje de la Tragaperras mientras el evento esté abierto.',
'fr':'Également disponible parmi les cartes commémoratives de retour dans la boutique de la Machine à sous pendant l’événement.',
'id':'Juga tersedia sebagai Kartu Peringatan yang kembali di penukaran Mesin Slot selama event dibuka.',
'de':'Während des Events auch als zurückkehrende Gedenkkarte im Spielautomaten-Tausch erhältlich.',
'kr':'이벤트 기간 중 슬롯머신 교환소의 복각 기념 카드에서도 획득할 수 있습니다.',
'zh':'也可在星璃老虎機返場兌換開放期間獲得。',
'ru':'Также доступно среди вернувшихся памятных карт в обмене игрового автомата, пока событие открыто.',
'ua':'Також доступно серед повернених пам’ятних карт в обміні ігрового автомата, поки подія відкрита.',
'jp':'イベント開催中は、スロットマシン交換所の復刻記念カードからも獲得できます。',
'it':'Disponibile anche tra le carte commemorative riproposte nello scambio della Slot Machine durante l’evento.',
'pl':'Dostępna także wśród powracających kart pamiątkowych w wymianie automatu do gry podczas wydarzenia.',
'po':'Também disponível entre as Cartas Comemorativas de retorno na troca da Máquina Caça-níqueis enquanto o evento estiver aberto.',
'tr':'Etkinlik açıkken Slot Makinesi takasında geri dönen Hatıra Kartları arasından da elde edilebilir.',
'th':'รับได้จากการแลกการ์ดที่ระลึกกลับมาในตู้สล็อตระหว่างที่กิจกรรมเปิดด้วย'}
keys=set();changed=[]
for cid in [79,80,83,84,88]:
 card=tables['MemorialCard__MemorialCard'].get(cid);item=tables['Item__Item'].get(180000+cid)
 updates={}
 for field in ['GetTips','GetMoreTips']:
  old=card[field];assert suffix['cn'] not in old,'Already applied; do not duplicate suffix'
  updates[field]=old+'；'+suffix['cn'];keys.add(f'TXT_MemorialCard_{field}_{cid}')
 tables['MemorialCard__MemorialCard'].update(cid,**updates)
 tables['Item__Item'].update(180000+cid,ObtainTips=item['ObtainTips']+'；'+suffix['cn']);keys.add(f'TXT_Item_ObtainTips_{180000+cid}')
 changed.append({'card':cid,'fields':updates,'item_obtain_tips':item['ObtainTips']+'；'+suffix['cn']})
p=W/'gdconfig/tsv/i18n/Text__Text.tsv';raw=p.read_bytes();before[p]=raw
lines=raw.decode('utf-8-sig').splitlines(keepends=True);rs=[];records=[];start=0
reader=csv.reader(lines,delimiter='\t')
for row in reader:rs.append(row);records.append(''.join(lines[start:reader.line_num]));start=reader.line_num
assert rs[0][3:19]==langs
used=set();splits=[];translated={}
def encode(row):
 s=io.StringIO();csv.writer(s,delimiter='\t',lineterminator='\n').writerow(row);return s.getvalue()
for i,row in enumerate(rs):
 if i<4 or not row:continue
 if 'Text_ActvExchange_ReturningCommemorativeCards' in row[0].split('|'):
  new=row.copy();new[0]+='|'+'|'.join(f'TXT_ActvExchange_Label_{n}' for n in range(3791017,3791022));records[i]=encode(new)
  continue
 aliases=row[0].split('|');owned=[k for k in aliases if k in keys]
 if not owned:continue
 assert not used.intersection(owned) and len(row)>=19 and all(row[j+3] for j in range(16))
 remain=[k for k in aliases if k not in keys];new=row.copy();new[0]='|'.join(owned)
 new[3:19]=[row[j+3]+' '+suffix[l] if l not in ['cn','zh'] else row[j+3]+'；'+suffix[l] for j,l in enumerate(langs)]
 for key in owned:translated[key]=new[3:19]
 if remain:
  keep=row.copy();keep[0]='|'.join(remain);records[i]=encode(keep)+encode(new);splits.append({'preserved':remain,'updated':owned})
 else:records[i]=encode(new)
 used.update(owned)
missing=keys-used
assert missing=={'TXT_Item_ObtainTips_180083'},missing
# Existing83 Item.ObtainTips had no LC; reuse the same-card GetTips16-language source.
for key in missing:records.append(encode([key,'AI','']+translated['TXT_MemorialCard_GetTips_83']));used.add(key)
assert used==keys
output={p:(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+''.join(records).encode('utf-8')}
for n in range(3791017,3791022):tables['ActvExchange__ActvExchange'].update(n,Label='返场纪念卡')
for n,t in tables.items():output[W/'gdconfig/tsv'/f'{n}.tsv']=t.bytes()
backup=O/'获取提示修复前';assert not backup.exists();backup.mkdir()
for p,b in before.items():(backup/p.name).write_bytes(b)
for p,b in output.items():p.write_bytes(b)
receipt={'root_cause':'UIMemorialCard.cs271 directly reads GetMoreTips; UIMemorialCardPop.MemorialCardItem.cs30 reads GetTips, neither consumes Item.ObtainID',
 'keys':sorted(keys),'label_auto_keys':[f'TXT_ActvExchange_Label_{n}' for n in range(3791017,3791022)],'languages':16,'changed':changed,'alias_splits':splits,'only_owned_aliases_changed':True,
 'before':{str(p):hashlib.sha256(b).hexdigest() for p,b in before.items()},'after':{str(p):hashlib.sha256(b).hexdigest() for p,b in output.items()}}
(O/'获取提示修复.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'cards':5,'keys':len(keys),'languages':16,'alias_splits':len(splits)},ensure_ascii=False))
