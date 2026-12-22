"""Root evidence reconciliation. Changes only review artifacts, never config."""
from primary_verify import *
import hashlib, datetime

proof=('主复核固定ref='+REF+'：Text__Text的col0/col2按|拆键后，'
       'Text_ErrCodeActivityAlreadyGetReward/ActivityCfgNotFound/ActivityIsNotOpened及Text_ErrorCodeGiftNotBuy'
       '均命中合并行，语言列3..18全16语非空；详text_key_presence.json及finish_inspect_output.txt。原缺4个错误码翻译结论为误报。')
old_receipt=ROOT/'root_verification.json'
changes=json.loads(old_receipt.read_text(encoding='utf-8')).get('root_corrections',[]) if old_receipt.exists() else []
changed_ids={r['id'] for r in changes}
for f in sorted(ROOT.glob('ledger_part*.csv')):
    with f.open(encoding='utf-8-sig',newline='') as s:
        reader=csv.DictReader(s); fields=reader.fieldnames; rows=list(reader)
    before=[tuple(r[c] for c in fields[:3]) for r in rows]
    for r in rows:
        rid=r['条目ID']
        if rid in ['must-check-112','bug-lib-005']:
            if rid not in changed_ids: changes.append(dict(id=rid,before=r['结论'],after='通过',evidence=proof))
            r['结论']='通过'; r['证据']=proof
        elif rid=='precheck-list-048':
            r['证据']='未核：未提供本次expect基线，不能据静态快照声称已做基线差分；'+proof+' 本范围另有两个真实缺失的Pack.Tag key（must-check-039），不以错误码缺失为依据。'
        elif rid=='bug-lib-001':
            r['证据']='未核：运行日志及同窗部署证据未提供，历史问题尚待动态回归；'+proof
        elif rid=='must-check-077':
            r['结论']='不适用'
            r['证据']='主复核Reward组63500~63559共66行、19种奖励Item（numeric_facts.json列出）无英雄皮肤大奖，该条“皮肤本体可得性”不适用；铲的消费期风险保留在must-check-085/precheck-list-024，不重复借此条报错。'
            if rid not in changed_ids: changes.append(dict(id=rid,before='不通过',after='不适用',evidence=r['证据']))
        elif rid in ['must-check-081','gate-festival-013'] and '主复核：def/' not in r['证据']:
            r['证据']+='；主复核：def/battlepassscorereward_def.py将Count计入Level+1，Lv1=0、Lv20=28500分；三轨基础21/42/440铲，至尊免费轨翻倍后实际全购上限524铲+16000固定钻。'
        if rid in ['precheck-list-011','must-check-079','must-check-083','gate-festival-002'] and '主复核边界' not in r['证据']:
            r['证据']+='；主复核边界：build_review未传入完整ticket_list，PAY-F01不能单独证明iGame确实未提单，实际单号/排期/服列表本轮未核。'
    assert before==[tuple(r[c] for c in fields[:3]) for r in rows]
    with f.open('w',encoding='utf-8-sig',newline='') as s:
        w=csv.DictWriter(s,fieldnames=fields);w.writeheader();w.writerows(rows)

facts=[]
for f in sorted(ROOT.glob('ledger_part*.csv')):
    for r in csv.DictReader(f.open(encoding='utf-8-sig',newline='')):
        facts.append(dict(file=f.name,**r))
counts={v:sum(r['结论']==v for r in facts) for v in ['通过','不通过','不适用']}
# Seven rows correspond to three confirmed static findings/risk conditions;
# all other non-pass rows explicitly remain evidence gaps, not bug counts.
finding_ids={'PC-061','must-check-125','must-check-137','bug-index-155','must-check-039','must-check-095','precheck-list-015'}
gaps=[r for r in facts if r['结论']=='不通过' and r['条目ID'] not in finding_ids]
hist=[r for r in gaps if r['来源']=='bug-index']
latest=git('rev-parse','origin/dev_festival').strip()
delta=git('diff','--name-only',REF,latest).splitlines()
receipt={'ref':REF,'latest_checked_ref':latest,'latest_delta_files':delta,'counts':counts,
         'unverified_rows':len(gaps),'unverified_ids':[r['条目ID'] for r in gaps],
         'history_without_fix_evidence_rows':len(hist),'history_ids':[r['条目ID'] for r in hist],
         'root_corrections':changes,'time':datetime.datetime.now().isoformat(),
         'ledger_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in ROOT.glob('ledger_part*.csv')}}
(ROOT/'root_verification.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'unverified_rows.json').write_text(json.dumps(gaps,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'counts':counts,'unverified_rows':len(gaps),'history_rows':len(hist),'history_ids':[r['条目ID'] for r in hist],'latest':latest,'delta_count':len(delta)},ensure_ascii=False))
