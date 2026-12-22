import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue

root=Path(__file__).parent
paths=['client/Assets/Scripts/Entity/Player/Gift', 'client/Assets/Scripts/CSShared/Game/DataModel/GiftData.CouponPack.cs',
       'client/Assets/Scripts/CSSharedHotfix/Common/Utils/GiftCouponPackHotfixPolicy.cs',
       'client/Assets/Scripts/UI/UITokenPayWebSelect.cs','client/Assets/Scripts/Sdk/TGS/TgsHelper.Pay.cs',
       'server/GameServer.Hotfix/PlayerMeta/Gift','server/GameServer.Hotfix/PlayerMeta/PayMeta.cs',
       'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityBoundGiftRule.cs',
       'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.UnionRechargeBargain.Payment.cs']
for iid in (6108,6109):
    label=f'{iid}_A2_final'
    current=json.loads((root/(label+'_snapshot.json')).read_text(encoding='utf-8'))
    prior=json.loads((root/f'{iid}_A2_snapshot.json').read_text(encoding='utf-8'))
    mr=queue.get(f'/projects/{queue.PROJ}/merge_requests/{iid}')
    assert mr['sha']==current['head']
    (root/(label+'_mr.json')).write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
    print(iid, mr.get('detailed_merge_status'), 'description:', (mr.get('description') or '')[:6000])
    parent_line=subprocess.check_output(['git','-C','C:/x3-project','rev-list','--parents','-n','1',current['head']],text=True).split()
    parent1,parent2=parent_line[1:]
    evidence={'head':current['head'],'prior_review_head':prior['head'],'parents':[parent1,parent2],'diffs':{}}
    for tag,start in [('since_review',prior['head']),('merge_resolution',parent1),('over_upstream',parent2)]:
        raw=subprocess.check_output(['git','-C','C:/x3-project','diff',start,current['head'],'--']+paths)
        out=root/(label+'_'+tag+'.diff')
        out.write_bytes(raw)
        evidence['diffs'][tag]={'start':start,'path':out.name,'sha256':hashlib.sha256(raw).hexdigest()}
    context=['server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.PaidUnsettled.cs',
       'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Receipts.cs',
       'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Activity.cs',
       'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.Refund.cs',
       'server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs','server/GameServer.Hotfix/PlayerMeta/PayMeta.cs',
       'client/Assets/Scripts/CSShared/Game/Utils/GiftCouponPackReceiptPolicy.cs']
    # The receipt policy location is discovered below rather than assuming a directory.
    tree=subprocess.check_output(['git','-C','C:/x3-project','ls-tree','-r','--name-only',current['head']],text=True).splitlines()
    receipt=next(p for p in tree if p.endswith('/GiftCouponPackReceiptPolicy.cs'))
    context[-1]=receipt
    for path in context:
        raw=subprocess.check_output(['git','-C','C:/x3-project','show',current['head']+':'+path])
        dest=root/(label+'_source')/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(raw)
    for suffix in ('.md','_review_evidence.json','_completion.json'):
        source=root/(f'{iid}_A2'+suffix)
        dest=root/(f'{iid}_A2_before_merge'+suffix)
        if not dest.exists(): dest.write_bytes(source.read_bytes())
    (root/(label+'_merge_evidence.json')).write_text(json.dumps(evidence,indent=2),encoding='utf-8')
