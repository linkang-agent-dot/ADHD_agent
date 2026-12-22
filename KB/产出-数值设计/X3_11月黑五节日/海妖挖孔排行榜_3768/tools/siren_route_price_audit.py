"""Replay saved shopping paths against a fresh source snapshot, read-only.

This audits attainable conditional mean scenarios, not optimal cost or chance
of success. It does not certify activity binding, ROI or production rollout.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import siren_path_search as search

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',required=True)
    ap.add_argument('--search',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    saved=json.loads(args.search.read_text(encoding='utf-8'))
    reference=Path(__file__).with_name('siren_path_replay.py')
    ns=search.load_module(reference);inp=ns['Inputs'](args.repo)
    head=ns['git'](inp.repo,'rev-parse','HEAD')
    outputs=[]
    for seed in saved['results']:
        for endpoint in ['early','late']:
            s=search.verify_route(ns,inp,seed['budget'],endpoint,seed['purchase_checks'])
            if endpoint==seed['endpoint']:
                assert abs(s.score-seed['score_proxy'])<1e-7
                assert s.spent/100==seed['spent_usd']
            outputs.append({'budget':seed['budget'],'seed':seed['endpoint'],
                'endpoint':endpoint,'spent_usd':s.spent/100,'points':s.points,
                'score_proxy':s.score,'sources':dict(s.sources),'super_purchased':s.super,
                'bp_levels':s.bp_claimed,'purchase_checks':s.logs})
    assert ns['git'](inp.repo,'rev-parse','HEAD')==head
    for name,h in inp.hashes.items():
        assert hashlib.sha256((inp.tsv/name).read_bytes()).hexdigest()==h,name
    targets={50:650,100:1200,200:2400}
    summary=[]
    for budget in sorted({r['budget'] for r in outputs}):
        rows=[r for r in outputs if r['budget']==budget];low=min(r['score_proxy'] for r in rows)
        target=targets.get(budget)
        summary.append({'budget':budget,'min_conditional_proxy':low,
            'max_conditional_proxy':max(r['score_proxy'] for r in rows),
            'target':target,'attainable_in_all_replayed_scenarios':target is None or low+1e-7>=target})
    assert all(r['attainable_in_all_replayed_scenarios'] for r in summary)
    result={'head':head,'source_sha256':inp.hashes,'reference_sha256':hashlib.sha256(reference.read_bytes()).hexdigest(),
        'changed_tables_since_search':[n for n,h in inp.hashes.items() if saved['source_sha256'].get(n)!=h],
        'summary':summary,'cross_replays':len(outputs),'outputs':outputs,
        'status':'CONDITIONAL_MEAN_WIP_NOT_RELEASED','not_optimal':True,'not_statistical_bound':True,
        'unverified':['same-period activity binding and whitelist','random boards/tools/hints','full ROI and both-skin stat exposure','runtime of new qualification scores']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'head':head,'summary':summary,'cross_replays':len(outputs),'changed_tables':result['changed_tables_since_search']},ensure_ascii=False))

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
