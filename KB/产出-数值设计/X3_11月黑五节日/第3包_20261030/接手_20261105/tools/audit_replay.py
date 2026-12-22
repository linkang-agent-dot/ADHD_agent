"""Check target preservation, donor-owned rows, DK union and payment merge contracts."""
import csv,hashlib,io,json,re,subprocess,os
from collections import Counter
from pathlib import Path
R=Path(os.environ.get('X3_SLOT_REPLAY_EVIDENCE',str(Path(__file__).resolve().parents[1])))
W=Path(os.environ.get('X3_SLOT_REPLAY_WT','D:/X3Worktrees/bf-slot-df-20261105'))
P=json.loads((R/'replay_plan.json').read_text(encoding='utf-8'))
AUDIT_TARGET=os.environ.get('X3_SLOT_AUDIT_TARGET',P['target'])
def blob(ref,p):
    q=subprocess.run(['git','-C',P['repo'],'show',f'{ref}:{p}'],capture_output=True)
    return q.stdout if q.returncode==0 else None
def records(b):
    return list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
checks=[]
def add(name,passed,detail):checks.append({'name':name,'passed':bool(passed),'detail':detail})
for row in P['files']:
    p=row['path']
    if not p.endswith('.tsv'):continue
    dst=(W/p).read_bytes();src=blob(P['source'],p);old=blob(AUDIT_TARGET,p)
    if old is not None:
        oldrs=records(old);now=records(dst)
        # All edits for these tables are feature additions; every old logical row must survive, including duplicates.
        lost=Counter(tuple(r) for r in oldrs)-Counter(tuple(r) for r in now)
        add('target_rows_preserved:'+p,not lost,{'lost_rows':sum(lost.values()),'old_records':len(oldrs),'new_records':len(now)})
    if row['action']=='row_sync':
        srcmap={r[0]:r for r in records(src) if r};newmap={r[0]:r for r in records(dst) if r}
        bad=[k for k in row['changed_keys'] if srcmap.get(k)!=newmap.get(k)]
        add('donor_rows_exact:'+p,not bad,{'keys':len(row['changed_keys']),'bad':bad})
    elif row['action']=='new_tsv':add('new_table_exact:'+p,dst==src,{'source_sha256':hashlib.sha256(src).hexdigest()})
for p in ['client/Assets/Editor/Config/DisplayKey/Display_Activity.asset','client/Assets/Res/Config/DisplayKey/Path_Activity.asset']:
    old=blob(AUDIT_TARGET,p).decode('utf-8').replace('\r\n','\n');now=(W/p).read_text(encoding='utf-8')
    add('target_DK_prefix_preserved:'+p,now.startswith(old.rstrip('\n')),{'target_keys':len(re.findall(r'^\s*- key:',old,re.M)),'added_keys':8})

gift=(W/'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs').read_text(encoding='utf-8')
refund=(W/'server/GameServer.Hotfix/PlayerMeta/PayMeta.Refund.cs').read_text(encoding='utf-8')
expected=['public bool NotifyDeliveryGift(', 'out anyEndowed, paidOrderID: ntf.orderID',
          'ref endowItemDatas, isFree: isFree)', 'mGiftCouponPurchase != null) && rewardErr',
          'await ExecuteGiftCouponLocalPurchaseAsync(req, () => ApplyBuyGift(req));',
          'ApplyGiftCouponBonus(endowItemDatas);','var delivered = rewardErr == ErrCodeCommon.ErrCodeSuccess || anyEndowed;']
add('gift_target_and_coupon_contracts',all(s in gift for s in expected),{'missing':[s for s in expected if s not in gift]})
expected=['long giftId = 0','giftID = giftId','await ExecuteGiftCouponRefundAsync(ntf);',
          'private async Task<ValueTuple<ErrorCode, string>> GMRefundRecycleTest(',
          'giftID={ntf.giftID}']
add('refund_exact_instance_and_coupon_contracts',all(s in refund for s in expected),{'missing':[s for s in expected if s not in refund]})
post=(W/'gdconfig/Tools/table_exporter/PostProcessData.py').read_text(encoding='utf-8')
add('exporter_slot_imports_and_legacy_ids','from actvonline_def import ACTV_TYPE_SLOT_MACHINE, ACTV_TYPE_SLOT_MACHINE_DAILY,' in post and '105701, 105702, 105703' in post,{})
conflicts=[]
for row in P['files']:
    p=W/row['path']
    if p.is_file() and re.search(rb'^<<<<<<< |^=======\r?$|^>>>>>>> ',p.read_bytes(),re.M):conflicts.append(str(p))
add('no_merge_markers',not conflicts,conflicts)
add('private_skin_config_unchanged',all((W/p).read_bytes().replace(b'\r\n',b'\n')==blob(AUDIT_TARGET,p).replace(b'\r\n',b'\n') for p in ['gdconfig/tsv/Hero__HeroSkin.tsv','gdconfig/tsv/ActvBuildup__ActvBuildup.tsv']),{})
if AUDIT_TARGET!=P['target']:
    p='gdconfig/tsv/Pack__Pack.tsv'
    add('late_target_pack_exact',(W/p).read_bytes().replace(b'\r\n',b'\n')==blob(AUDIT_TARGET,p).replace(b'\r\n',b'\n'),{'target':AUDIT_TARGET})
result={'scope':'Technical replay, not production numeric approval','target':AUDIT_TARGET,'checks':checks,'passed':all(c['passed'] for c in checks)}
(R/'replay_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':result['passed'],'checks':len(checks),'failed':[c for c in checks if not c['passed']]},ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
