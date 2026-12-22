"""Verify exact field/row scope for the current sea-skin WIP score patch."""
import argparse,csv,io,json,subprocess,sys
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--base',required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    def git(*a):return subprocess.check_output(['git',*a],cwd=args.repo).decode('utf-8-sig')
    def load(text):
        rows=list(csv.reader(io.StringIO(text),delimiter='\t'))
        i=next(i for i,r in enumerate(rows) if r and r[0]=='ID');header=rows[i]
        values={}
        for row in rows[i+1:]:
            if not row or not row[0].isdigit():continue
            if row[0] in values:raise ValueError('duplicate ID '+row[0])
            values[row[0]]=row
        return header,values
    expected={'ActvOnline__ActvOnline.tsv':({'106031':{1}},set()),
        'ActvScore__ActvScore.tsv':({'6031':{1,2}},set()),
        'ActvScore__ActvScoreGroup.tsv':({}, {'603101','603102'}),
        'Reward__Reward.tsv':({}, {'16190441','16190442'}),
        'Rank__RankCfg.tsv':({'2099':{14}},set()),
        'RuleTips__RuleTips.tsv':({'16088':{3}},set())}
    # Resolve the configured column; no dependence on translated/blank comments.
    header,_=load((args.repo/'gdconfig/tsv/Rank__RankCfg.tsv').read_text(encoding='utf-8-sig'))
    expected['Rank__RankCfg.tsv']=({'2099':{header.index('RankCondition')}},set())
    proof=[]
    for name,(allowed,added) in expected.items():
        rel='gdconfig/tsv/'+name;hb,before=load(git('show',args.base+':'+rel))
        ha,after=load((args.repo/rel).read_text(encoding='utf-8-sig'))
        assert ha==hb,name
        assert set(after)-set(before)==added and not set(before)-set(after),(name,'ID scope')
        diffs={}
        for key in before:
            if before[key]==after[key]:continue
            assert len(before[key])==len(after[key]),(name,key,'width changed')
            diffs[key]={i for i,(a,b) in enumerate(zip(before[key],after[key])) if a!=b}
        assert diffs==allowed,(name,diffs,allowed)
        proof.append({'table':name,'changed_columns_zero_based':{k:sorted(v) for k,v in diffs.items()},
            'added':sorted(added),'other_existing_rows_unchanged':True})
    rel='gdconfig/tsv/i18n/Text__Text.tsv';before=git('show',args.base+':'+rel)
    after=(args.repo/rel).read_bytes().decode('utf-8-sig')
    # Use raw decoding above; subprocess and file readers must not normalize CRLF.
    raw=subprocess.check_output(['git','show',args.base+':'+rel],cwd=args.repo).decode('utf-8-sig')
    prefix='TXT_RuleTips_Content_16088\t'
    old=next(l for l in raw.splitlines(keepends=True) if l.startswith(prefix))
    new=next(l for l in after.splitlines(keepends=True) if l.startswith(prefix))
    assert old.count('1500')==16 and new==old.replace('1500','2400')
    assert after==raw.replace(old,new,1),'unrelated Text change'
    proof.append({'table':'i18n/Text__Text.tsv','single_key':prefix.rstrip('\t'),
        '16_existing_translations_only_numeric_literal_changed':True})
    import siren_stage_candidate as candidate
    graph=candidate.audit(args.repo/'gdconfig/tsv',rank_min=2400);assert graph['pass']
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps({'base':args.base,'exact_scope':proof,'graph':graph,'pass':True},ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS: exact seven-table scope, one existing i18n key,',len(graph['checks']),'reference checks')

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
