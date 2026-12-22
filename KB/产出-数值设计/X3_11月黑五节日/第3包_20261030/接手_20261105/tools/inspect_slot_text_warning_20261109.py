from pathlib import Path
import json,csv,io,subprocess,os,collections
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');m=json.loads((O/'最终候选.json').read_text(encoding='utf-8'));env=dict(os.environ,GIT_OPTIONAL_LOCKS='0');path='gdconfig/tsv/i18n/Text__Text.tsv';result={};maps={}
for name,ref in [('base','3cc61def0df120be16d53b48fe50c54344d50e94'),('ours',m['parents'][0]),('target',m['parents'][1]),('merged',m['audit_candidate_commit'])]:
 text=subprocess.check_output(['git','-C',str(W),'show',ref+':'+path],env=env).decode('utf-8-sig');rows=list(csv.reader(io.StringIO(text,newline=''),delimiter='\t'));effective={}
 for r in rows[3:]:
  if not r:continue
  val=tuple((r+['']*19)[3:19])
  for key in r[0].split('|'):
   if key:effective[key]=val
 maps[name]=effective;result[name]={'keys':len(effective),'sample_rows':[r for r in rows[3:] if r and 'TXT_ItemObtain_ObtainName_101917' in r[0].split('|')]}
missing=object();bad=[]
for key in maps['base'].keys()|maps['ours'].keys()|maps['target'].keys()|maps['merged'].keys():
 b,a,t,v=[maps[n].get(key,missing) for n in ['base','ours','target','merged']]
 expected=t if a==b else a if t==b or a==t else missing
 if expected is missing and a is not missing and t is not missing:
  base=b if b is not missing else ('',)*16;exp=[]
  for bv,av,tv in zip(base,a,t):
   if av==bv:exp.append(tv)
   elif tv==bv or av==tv:exp.append(av)
   else:exp=None;break
  expected=tuple(exp) if exp is not None else missing
 if v!=expected:bad.append({'key':key,'base':None if b is missing else b,'ours':None if a is missing else a,'target':None if t is missing else t,'merged':None if v is missing else v})
result['three_way_semantic_mismatches']=bad;result['all_16_languages_effective_values_match_both_side_intents']=not bad
(O/'Text全量单key16语三方意图校验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'counts':{k:len(v) for k,v in maps.items()},'bad':len(bad),'sample_rows':{k:v['sample_rows'] for k,v in result.items() if isinstance(v,dict) and 'sample_rows' in v}},ensure_ascii=False),flush=True);assert not bad
