"""Prepare per-file W source intents outside the live main and rehearsal exporter."""
from pathlib import Path
import difflib, hashlib, json, os, re, subprocess, sys
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from x3_restore_inflight import Reader
ROOT=Path(__file__).parent
WT=Path(r'D:\X3Worktrees\main-upgrade-df-20261105-1358')
BACKUP=Path(r'D:\X3MainInflightBackup_01a1a18e_20261105_1221\files')
INV=json.loads((ROOT/'W_H_T_inventory.json').read_text(encoding='utf-8'))
ENV=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
reader=Reader(['git','-C',str(WT)],ENV)
out=ROOT/'W_source_overlay_v2';out.mkdir(exist_ok=True)
temp=ROOT/'W_source_merge_temp';temp.mkdir(exist_ok=True)
feature=re.compile(r'SlotMachine|SLOT_MACHINE|GiftCoupon|GIFT_COUPON|couponExtraInfo|CouponReliable|PersistentReliable|[Pp]ersistentCoupon')
generated=('client/Assets/Scripts/Protos/','client/Assets/Scripts/CSSharedHotfix/Common/Protos/',
           'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/', 'client/Assets/Res/Config/Proto/')
special=['client/Assets/TFWConfig/Protobuf/gift.proto','client/Assets/TFWConfig/Protobuf/msgid.def']
rows=[]; conflicts=[];removed=[]
for r in INV['rows']:
    path=r['path'];suffix=Path(path).suffix.lower()
    if suffix not in ('.cs','.py','.bat','.def','.proto'):
        continue
    row={'path':path,'inventory':r['status']}
    if not path.startswith(('client/','server/','gdconfig/')):
        row['disposition']='preserve_local_auxiliary'
    elif r['status'] in ('baseline_equivalent','absorbed_in_T'):
        row['disposition']=r['status']
    elif feature.search(path) or '.Coupon' in path:
        row['disposition']='patch_only_slot_coupon_feature_1358_scope2'
    elif path in special:
        row['disposition']='pending_explicit_gift_protocol_union'
    elif path.startswith(generated) or path.endswith(('/AutoScan/UITypeAutoRegisterGen.cs','/Version/VersionControl.cs')):
        row['disposition']='regenerate_from_final_inputs_no_W_generated_file_copy'
    elif suffix=='.proto':
        # W's activity delta consists of the slot import/slot81; fishing is a
        # same-name renumber already explicitly adjudicated to T80.
        assert path=='client/Assets/TFWConfig/Protobuf/activity.proto', path
        row['disposition']='formal_T_activity_numbers_slot_delta_patch_only_scope2'
    else:
        h=reader.get(INV['H']+':'+path)
        t=reader.get(':'+path)
        w=(BACKUP/path).read_bytes()
        normalize=lambda b:(b or b'').decode('utf-8-sig').replace('\r\n','\n')
        hs,ws,ts=map(normalize,(h,w,t))
        # Remove only old W feature-specific change blocks, not all W in a
        # shared file. Unrelated card/privilege/regatta edits remain candidates.
        clean=[]
        hl,wl=hs.splitlines(keepends=True),ws.splitlines(keepends=True)
        for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,hl,wl,autojunk=False).get_opcodes():
            before,after=''.join(hl[i1:i2]),''.join(wl[j1:j2])
            if tag!='equal' and feature.search(before+'\n'+after):
                clean.append(before)
                removed.append({'path':path,'before':before,'W_after':after,'reason':'1358 scope2 feature-specific W block protected in patch only; gift proto/IDs are explicit separate exception'})
            else:
                clean.append(after)
        ws_clean=''.join(clean)
        if ws_clean==hs:
            row['disposition']='W_feature_only_or_no_business_delta_keep_merged_H_T'
        elif ws_clean==ts:
            row['disposition']='W_safe_intent_already_in_merged_source'
        elif h is None and t is None:
            dest=out/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(w)
            row.update(disposition='preserve_W_unique_nonfeature_source',candidate_sha256=hashlib.sha256(w).hexdigest())
        else:
            for n,s in [('M',ts),('H',hs),('W',ws_clean)]:
                (temp/n).write_text(s,encoding='utf-8')
            proc=subprocess.run(['git','merge-file','-p',str(temp/'M'),str(temp/'H'),str(temp/'W')],capture_output=True,env=ENV)
            dest=out/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(proc.stdout)
            if proc.returncode:
                row.update(disposition='manual_source_conflict',returncode=proc.returncode);conflicts.append(path)
            else:
                row.update(disposition='true_threeway_nonfeature_W_source',candidate_sha256=hashlib.sha256(proc.stdout).hexdigest())
    rows.append(row)
reader.close()
result={'rows':rows,'conflicts':conflicts,'feature_blocks_patch_only':removed,'overlay_root':str(out),
        'scope':'prepared outside WT and main; not applied; removed blocks require review before adoption'}
(ROOT/'W_source_intents.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'source_rows':len(rows),'conflicts':conflicts,'feature_blocks':len(removed)},ensure_ascii=False))
