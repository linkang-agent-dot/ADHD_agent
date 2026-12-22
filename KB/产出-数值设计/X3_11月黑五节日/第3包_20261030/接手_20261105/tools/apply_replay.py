"""Replay a reviewed fixed source into this task's new WT only; no commits/pushes.

TSV existing rows use the canonical row-sync tool. Text only migrates this feature's
keys because the donor snapshot also differs in unrelated historical translations.
"""
import csv,hashlib,io,json,re,subprocess,sys,os
from pathlib import Path
R=Path(os.environ.get('X3_SLOT_REPLAY_EVIDENCE',str(Path(__file__).resolve().parents[1])))
W=Path(os.environ.get('X3_SLOT_REPLAY_WT','D:/X3Worktrees/bf-slot-df-20261105'))
P=json.loads((R/'replay_plan.json').read_text(encoding='utf-8'))
REPO=P['repo'];SRC=P['source'];DST=P['target'];BASE=P['merge_base']
def git(repo,*args):
    p=subprocess.run(['git','-C',str(repo),*args],capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace'))
    return p.stdout
assert git(W,'rev-parse','HEAD').decode().strip()==DST
assert not git(W,'status','--porcelain','-uall').strip(),'Only run against the pristine new WT'
source_paths=[f['path'] for f in P['files']]
queries=[f'{SRC}:{p}' for p in source_paths]
batch=subprocess.run(['git','-C',REPO,'cat-file','--batch'],input=('\n'.join(queries)+'\n').encode(),capture_output=True,check=True).stdout
blobs={};offset=0
for p in source_paths:
    end=batch.index(b'\n',offset);header=batch[offset:end].split();size=int(header[2]);offset=end+1
    blobs[p]=batch[offset:offset+size];offset+=size+1

def once(text,old,new):
    assert text.count(old)==1,(old[:100],text.count(old))
    return text.replace(old,new,1)

def append_path_keys(text, additions):
    """SerializedDictionary needs parallel keys, not only appended value blocks."""
    anchor=re.search(r'^    values:\s*$',text,re.M);assert anchor,'Missing Path values section'
    prefix=text[:anchor.start()]
    keys=re.findall(r'^    - (DK_[^\r\n]+)$',prefix,re.M)
    values=re.findall(r'^    - key: (DK_[^\r\n]+)$',text[anchor.start():],re.M)
    assert keys==values,'Target Path already has mismatched keys/values; reconcile first'
    assert not set(keys)&set(additions)
    return prefix+''.join('    - '+key+'\n' for key in additions)+text[anchor.start():]

resolved={};decisions=[]
for f in P['files']:
    p=f['path'];action=f['action']
    if action=='threeway':resolved[p]=Path(f['merged_path']).read_bytes()
    elif action=='copy_source' or action=='new_tsv':resolved[p]=blobs[p]
    elif action=='review_conflict' and (p.endswith('/Protos/gift.cs') or p.endswith('/Protobuf/msgid.def')):
        resolved[p]=git(REPO,'show',f'{DST}:{p}')
        decisions.append({'path':p,'decision':'Preserve current target until official generation from merged proto; do not hand-merge generated code'})
    elif action=='review_conflict' and p.endswith('/Protobuf/gift.proto'):
        d=Path(f['merged_path']).read_text(encoding='utf-8')
        pattern=r'^<<<<<<<[^\n]*\n(.*?)^=======\n(.*?)^>>>>>>>[^\n]*\n'
        matches=list(re.finditer(pattern,d,re.M|re.S));assert len(matches)==1
        m=matches[0];ours,theirs=m.group(1),m.group(2)
        assert 'message GetTierPricePreferenceReq' in ours and 'message CancelGiftCouponAck' in theirs
        d=d[:m.start()]+ours+'}\n\n'+theirs+d[m.end():]
        resolved[p]=d.encode('utf-8')
        decisions.append({'path':p,'decision':'Union target tier-price preference and source coupon messages; preserve target field definitions'})
    elif action=='review_conflict' and '/DisplayKey/' in p:
        folder=str(Path(f['merged_path']))[:-len('.merged')]
        b=Path(folder+'.base').read_text(encoding='utf-8');s=Path(folder+'.source').read_text(encoding='utf-8');d=Path(folder+'.target').read_text(encoding='utf-8')
        def blocks(t):
            starts=list(re.finditer(r'^\s*- key: (.+)$',t,re.M))
            return {m.group(1):t[m.start():starts[i+1].start() if i+1<len(starts) else len(t)] for i,m in enumerate(starts)}
        bb,sb,db=blocks(b),blocks(s),blocks(d)
        additions={k:v for k,v in sb.items() if k not in bb}
        assert all('slot_' in k for k in additions)
        assert not(set(additions)&set(db));assert set(bb)<=set(sb)
        if Path(p).name.startswith('Path_'):
            d=append_path_keys(d,additions)
        resolved[p]=(d.rstrip('\n')+'\n'+''.join(additions.values())).encode('utf-8')
        decisions.append({'path':p,'decision':'Keep every target DK entry, append eight source slot-only entries','added':list(additions)})
    elif action=='review_conflict' and p.endswith('PostProcessData.py'):
        d=git(REPO,'show',f'{DST}:{p}').decode('utf-8').replace('\r\n','\n')
        d=once(d,'from actvonline_def import ACTV_TYPE_UNION_TASK,',
               'from actvonline_def import ACTV_TYPE_SLOT_MACHINE, ACTV_TYPE_SLOT_MACHINE_DAILY, ACTV_TYPE_UNION_TASK,')
        anchor='\tSKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_UNION_RECHARGE_BARGAIN)\n'
        d=once(d,anchor,anchor+'\tSKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_SLOT_MACHINE)\n\tSKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_SLOT_MACHINE_DAILY)\n')
        resolved[p]=d.encode('utf-8');decisions.append({'path':p,'decision':'Keep target legacy soldier IDs/comments; add only slot 504/505 exemption'})
    elif action=='review_conflict' and p.endswith('/Gift/GiftMeta.cs'):
        d=git(REPO,'show',f'{DST}:{p}').decode('utf-8').replace('\r\n','\n')
        src=blobs[p].decode('utf-8').replace('\r\n','\n')
        match=re.search(r'(            if \(req\.extarInfo\?\.couponExtraInfo != null\).*?            }\n)',src,re.S)
        assert match
        anchor='        private async Task OnBuyGiftReq(BuyGiftReq req)\n        {\n'
        d=once(d,anchor,anchor+match.group(1))
        d=once(d,'GetMeta<ActivityMeta>().IsUnionRechargeBargainEffectScope) && rewardErr',
               'GetMeta<ActivityMeta>().IsUnionRechargeBargainEffectScope || mGiftCouponPurchase != null) && rewardErr')
        anchor='                errCode = AddGiftReward(giftID, cfgID, extraInfo, ref endowItemDatas, isFree: isFree);\n'
        d=once(d,anchor,anchor+'                if (mGiftCouponPurchase != null && errCode == ErrCodeCommon.ErrCodeSuccess)\n                {\n                    ApplyGiftCouponBonus(endowItemDatas);\n                }\n')
        resolved[p]=d.encode('utf-8');decisions.append({'path':p,'decision':'Keep target bool-delivered/out-anyEndowed/paidOrderID/isFree/reason handling, add coupon guarded purchase/bonus and transaction failure guard'})
    elif action=='review_conflict' and p.endswith('/PayMeta.Refund.cs'):
        d=Path(f['merged_path']).read_text(encoding='utf-8')
        pattern=r'^<<<<<<<[^\n]*\n(.*?)^=======\n(.*?)^>>>>>>>[^\n]*\n'
        matches=list(re.finditer(pattern,d,re.M|re.S));assert len(matches) in (2,3)
        out=[];last=0
        for i,m in enumerate(matches):
            ours,theirs=m.group(1),m.group(2)
            if 'Logger.Info(' in ours and 'couponExtraInfo' in theirs:
                chosen=theirs[:theirs.index('            Logger.Info(')]+ours
            elif 'GMRefundRecycleTest(' in ours:
                chosen=ours.replace('private ValueTuple<ErrorCode, string> GMRefundRecycleTest(',
                                    'private async Task<ValueTuple<ErrorCode, string>> GMRefundRecycleTest(')
            elif 'RevokeAutoUsedOnRefund(cfg, ntf.orderID, deduct);' in ours and 'couponDeduct' in theirs:
                chosen=theirs+'\n'+ours
            else:
                raise RuntimeError('Unreviewed refund conflict: '+ours[:200])
            out.append(d[last:m.start()]);out.append(chosen);last=m.end()
        out.append(d[last:]);d=''.join(out)
        assert 'long giftId = 0' in d and 'await OnRefundProductNtfAsync' in d
        resolved[p]=d.encode('utf-8');decisions.append({'path':p,'decision':'Keep target giftID logging and exact-instance GM argument, add source async reliable coupon refund path'})
    elif action not in {'row_sync','review_tsv','exclude_generated','keep_target','already_equal'}:
        raise RuntimeError('Unresolved '+p)

# Validate all intended targets against the captured target before writing anything.
for f in P['files']:
    p=f['path'];dest=W/p
    if f['target_sha256'] is not None:
        assert dest.is_file(),str(dest)
        raw=dest.read_bytes();norm=raw.replace(b'\r\n',b'\n')
        target=git(REPO,'show',f'{DST}:{p}').replace(b'\r\n',b'\n')
        assert norm==target,'Unexpected current modification '+p
    else:assert not dest.exists(),'Unexpected newly occupied file '+p

for p,content in resolved.items():
    assert b'<<<<<<<' not in content,p
    dest=W/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(content)

tables=[f['path'] for f in P['files'] if f['action']=='row_sync']
cmd=[sys.executable,'C:/ADHD_agent/KB/方法论/tools/x3_row_sync_branch.py',
     '--src-repo',REPO,'--base',BASE,'--head',SRC,'--dst-repo',str(W),'--files',*tables]
q=subprocess.run(cmd,capture_output=True)
(R/'row_sync.log').write_bytes(q.stdout+q.stderr)
assert q.returncode==0,(R/'row_sync.log')

# Text: exact physical lines for feature-owned keys only; leave all other lines untouched.
p='gdconfig/tsv/i18n/Text__Text.tsv';dest=W/p
before=dest.read_bytes();lines=before.decode('utf-8-sig').splitlines(keepends=True)
def owned(k):
    return bool(re.match(r'^(?:Text_(?:GiftCoupon|SlotMachine)_|TXT_SlotMachine_|TXT_Item_(?:Name|Desc)_3791001$|TXT_ActvOnline_Actv(?:Name|Desc)_10379[123]$|TXT_RankCfg_Rank(?:Name|RewardTitle)_103791$)',k))
selected={l.split('\t',1)[0]:l for l in blobs[p].decode('utf-8-sig').splitlines(keepends=True) if owned(l.split('\t',1)[0])}
used=set();out=[]
for line in lines:
    key=line.split('\t',1)[0]
    if key in selected:
        assert key not in used,'Duplicate feature key '+key
        out.append(selected[key]);used.add(key)
    else:out.append(line)
text=''.join(out)
if text and not text.endswith('\n'):text+='\n'
text+=''.join(v if v.endswith('\n') else v+'\n' for k,v in selected.items() if k not in used)
dest.write_text(text,encoding='utf-8',newline='')
decisions.append({'path':p,'decision':'Only feature-owned localization keys; preserve unrelated sea-vow/siren/cum-recharge translations and existing duplicate-key baseline','keys':sorted(selected)})

hashes={str(W/f['path']):hashlib.sha256((W/f['path']).read_bytes()).hexdigest() for f in P['files'] if f['action']!='exclude_generated'}
(R/'replay_applied.json').write_text(json.dumps({'source':SRC,'base':BASE,'target':DST,'worktree':str(W),'local_commit_created':False,'pushed':False,'decisions':decisions,'file_sha256':hashes},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
mp=R/'gui-evidence.json';m=json.loads(mp.read_text(encoding='utf-8'));m['targets']=hashes
mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'files':len(hashes),'row_sync_tables':len(tables),'feature_text_keys':len(selected),'resolved_files':len(decisions),'worktree':str(W)},ensure_ascii=False))
