"""Read-only Reward group continuity and DisplayOrder regression audit."""
import argparse,collections,json
from pathlib import Path
from audit_bundle_tsv import Batch,snapshot,unpack
def issues(s):
 headers=s['meta'][5];di=headers.index('DisplayOrder')-1;groups=collections.defaultdict(list)
 for k,p in s['rows'].items():
  r=unpack(p);groups[r[0]].append((int(k),r[di] if di<len(r) else ''))
 out={}
 for g,rs in groups.items():
  ids=sorted(i for i,d in rs);d=[d for i,d in rs if d!=''];dup=[x for x,n in collections.Counter(d).items() if n>1];continuous=ids[-1]-ids[0]+1==len(ids)
  if not continuous or dup:out[g]={'rows':len(rs),'id_span':[ids[0],ids[-1]],'continuous':continuous,'duplicate_display_orders':dup}
 return out,len(groups)
p=argparse.ArgumentParser();p.add_argument('--wt',type=Path,required=True);p.add_argument('--target',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
batch=Batch(Path(r'C:\x3-project'));path='gdconfig/tsv/Reward__Reward.tsv'
try:b=snapshot(batch.get(a.target,path))
finally:batch.close()
c=snapshot((a.wt/path).read_bytes());bi,bn=issues(b);ci,cn=issues(c)
new={g:v for g,v in ci.items() if g not in bi or v!=bi[g]}
result={'status':'PASS' if not new else 'FAIL','target':a.target,'wt':str(a.wt),'baseline_groups':bn,'actual_groups':cn,'baseline_issues':bi,'actual_issues':ci,'new_or_changed_issues':new,'note':'Existing identical baseline issues are not introduced by this bundle. Whole-key/cell and group-multiset conservation must also pass the corresponding audit_bundle_tsv report for this WT and target.'}
a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:result[k] for k in ('status','baseline_groups','actual_groups','new_or_changed_issues')},ensure_ascii=False));raise SystemExit(bool(new))
