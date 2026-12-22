"""Apply one exact, explicitly approved batch without approving sibling candidates."""
import argparse,hashlib,json,re
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--dispatch',required=True,type=Path);ap.add_argument('--batch',required=True);ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--approval-text',required=True);ap.add_argument('--authority',required=True);ap.add_argument('--receipt-tag',required=True);ap.add_argument('--reframe-ids',nargs='*',default=[]);ap.add_argument('--reframe-text',default='主体偏小·待重取景');ap.add_argument('--rejected-ids',nargs='*',default=[]);ap.add_argument('--rejection-text',default='');args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
dispatch=args.dispatch.resolve();assert dispatch.is_relative_to(Path('C:/ADHD_agent/CodexDispatch').resolve()) and dispatch.name.startswith('01a1f32a-4bea-7b42-981d-5548556a8442__')
raw=dispatch.read_bytes();text=raw.decode('utf-8-sig');ids=set(args.ids);reframe=set(args.reframe_ids)
rejected=set(args.rejected_ids)
assert 0<len(args.ids)==len(ids) and len(rejected)==len(args.rejected_ids) and not ids.intersection(rejected) and 0<len(ids|rejected)<=10 and reframe<=ids and args.receipt_tag.isdigit()
assert '[LEADER_DISPATCH]' in text and 'leader linkang-25' in text and args.approval_text in text and any(w in args.approval_text for w in ['通过','放行']) and not any(w in args.approval_text for w in ['未通过','不放行'])
assert all(re.search(r'(?<!\d)'+re.escape(s)+r'(?!\d)',text) for s in ids|rejected)
positive_tail=text.split(args.approval_text,1)[1]
positive_list=re.match(r'[\s:：*]*([0-9]{5}(?:\s*[,，、/]\s*[0-9]{5})*)',positive_tail)
quoted_ids=set(re.findall(r'[0-9]{5}',args.approval_text))
assert (quoted_ids==ids if quoted_ids else positive_list and set(re.findall(r'[0-9]{5}',positive_list.group(1)))==ids),'Bind IDs to the actual positive approval span, not another part of the dispatch'
if rejected:assert args.rejection_text and args.rejection_text in text and '不放行' in args.rejection_text and all(s in args.rejection_text for s in rejected)
if reframe:assert args.reframe_text in text and '主体偏小' in args.reframe_text and '待重取景' in args.reframe_text
batch=(STAGE/args.batch/'manifest.json').resolve();assert batch.is_relative_to(STAGE.resolve());m=read(batch)
assert m['configuration_count']==len(ids|rejected) and {r['id'] for r in m['records']}==ids|rejected
batch_rows={r['id']:r for r in m['records']}
docs=[]
for p in [batch,*map(Path,m['source_manifests'])]:
    assert p.resolve().is_relative_to(STAGE.resolve());d=read(p)
    assert all(r['qualified'] for r in d['records'] if r['id'] in ids)
    assert all(r['cover']['sha256']==batch_rows[r['id']]['cover']['sha256'] for r in d['records'] if r['id'] in ids|rejected),'Source revision differs from the reviewed batch'
    docs.append((p,d))
receipt=batch.parent/('leader验收_'+args.receipt_tag+'.json')
value={'authority':args.authority,'recorded_at':datetime.now().astimezone().isoformat(),'source':str(dispatch),'sha256':hashlib.sha256(raw).hexdigest(),'message':text,'approved_ids':sorted(ids),'reframe_ids':sorted(reframe),'rejected_ids':sorted(rejected),'rejection_text':args.rejection_text,'scope':'Only explicitly approved IDs; exact rejected IDs are unqualified, sibling candidates and blocked runs are not approved.'}
if receipt.exists():
    old=read(receipt);assert old['sha256']==value['sha256'] and old['approved_ids']==value['approved_ids']
else:write(receipt,value)
for p,d in docs:
    for row in d['records']+d['appearances']:
        if row['id'] in rejected:
            row.update(qualified=False,ready_for_gallery=False,leader_verdict='退回：'+args.authority,leader_acceptance_receipt=str(receipt),leader_rejection_reason=args.rejection_text,needs_reframing=True)
            for reviewpath in [p.parent/('视觉核验_'+row['id']+'.json'),p.parent/'视觉核验.json']:
                if not reviewpath.exists():continue
                review=read(reviewpath)
                if review['id']==row['id']:review.update(leader_rejected=True,leader_verdict='退回',leader_acceptance_receipt=str(receipt));write(reviewpath,review)
            continue
        if row['id'] not in ids:continue
        row.update(ready_for_gallery=True,leader_verdict='通过：'+args.authority,leader_acceptance_receipt=str(receipt))
        if 'gap' in row:row['gap']=row['gap'].replace('待leader审查。',args.authority+'已通过。')
        if row['id'] in reframe:
            label='主体偏小·待重取景';old=row.get('visual_warning','')
            row.update(gallery_warning=label,needs_reframing=True,visual_warning=old if label in old else (old+'；'+label).strip('；'))
    for row in d['records']:
        if row['id'] in ids|rejected:write(p.parent/'逐款JSON'/(row['id']+'.json'),row)
    ready=all(r.get('ready_for_gallery') for r in d['records'])
    d.update(ready_for_gallery=ready,leader_verdict='通过' if ready else 'partial')
    write(p,d)
for p,_ in docs:
    saved=read(p)
    assert all(r['ready_for_gallery'] for r in saved['records'] if r['id'] in ids)
    assert all(not r['qualified'] and not r['ready_for_gallery'] for r in saved['records'] if r['id'] in rejected)
print(json.dumps({'approved_ids':sorted(ids),'configuration_count':len(ids),'appearance_count':len({r['appearance_id'] for r in m['records'] if r['id'] in ids}),'rejected_ids':sorted(rejected),'receipt':str(receipt),'approved_ready_for_gallery':True,'whole_batch_ready':not rejected},ensure_ascii=False))
