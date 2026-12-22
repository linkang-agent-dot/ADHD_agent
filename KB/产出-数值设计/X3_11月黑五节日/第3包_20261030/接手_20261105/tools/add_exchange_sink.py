"""One owned exchange row: replayable, byte-preserving, no shared workspace writes."""
from pathlib import Path
import ast, collections, csv, hashlib, io, json, subprocess, sys
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502/兑换丰富度补充';E.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='work/bf-slot-df-b776-20261105'
tree=ast.parse((R/'tools/configure_numeric_v1.py').read_text(encoding='utf-8'))
cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='Table')
scope={'csv':csv,'io':io,'Counter':collections.Counter}
exec(compile(ast.Module(body=[cls],type_ignores=[]),'<existing raw-preserving Table>','exec'),scope)
p=W/'gdconfig/tsv/ActvExchange__ActvExchange.tsv';raw=p.read_bytes();t=scope['Table'](raw)
assert len(t.select('ContentID','103791')) in [15,16]
row=t.get('3791012').copy();assert row['NeedItem']=='3791002' and row['NeedItemNum']=='1'
row.update(ID='3791016',ChangeItem='11001',ChangeItemNum='1',NeedItemNum='1',Limit='0',Sort='1',Label='')
row['道具名']='1分钟通用加速'
if '3791016' in t.ids:
 current=t.get('3791016');old=row.copy();old.update(Sort='0');old['道具名']='硬木板'
 assert current in [row,old]
 t.update('3791016',**row)
else:t.add(row)
assert all(t.records[i]==scope['Table'](raw).records[i] for i in range(len(scope['Table'](raw).records)) if t.rows[i][0]!='3791016')
proposed=t.bytes();receipt={'table':str(p.relative_to(W)),'beforeSHA256':hashlib.sha256(raw).hexdigest(),'afterSHA256':hashlib.sha256(proposed).hexdigest(),'added':row,'preexisting_records_unchanged':True,
 'reference':'福箱15档逐格保留；新增加速兜底的单价与82062012期末勋章回收一致',
 'unlimited_evidence':['server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Exchange.cs:170 checks Limit>0 only','client/Assets/Scripts/UI/Actv/UIActvExchange.ExchangeItem.cs:97 Limit==0 renders unlimited','client/Assets/Scripts/UI/SlotMachine/UISlotMachineShop.cs inherits UIActvExchange'],
 'nominal_unit_value_gems':13.3333,'nominal_unit_value_source':'官方道具表527行11001；与原回收同值，不另加一份奖励',
 'applied':'--apply' in sys.argv}
if '--apply' in sys.argv and raw!=proposed:
 backup=E/('ActvExchange_before_'+hashlib.sha256(raw).hexdigest()[:12]+'.tsv')
 if not backup.exists():backup.write_bytes(raw)
 else:assert backup.read_bytes()==raw
 p.write_bytes(proposed)
(E/'兑换兜底改动.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'apply':receipt['applied'],'newID':'3791016','item':'11001','price':1,'quantity':1,'limit':0,'old_rows_unchanged':True},ensure_ascii=False))
