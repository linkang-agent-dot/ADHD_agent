"""Record protected-file outcomes and the final main baseline without staging."""
from pathlib import Path
import collections,datetime,hashlib,json,os,subprocess
S=Path(__file__).parent;O=S.parent;R=Path(r'C:\x3-project')
B=Path(r'D:\X3MainPatch_01a1a18e_20261105_1648')
def sha(p):
 if not p.is_file():return None
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(4194304),b''):h.update(block)
 return h.hexdigest()
def g(*a):return subprocess.check_output(['git','-C',str(R),*a],env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
j=json.loads((S/'transaction/live-journal.json').read_text(encoding='utf-8'))
assert json.loads(Path(j['owner_file']).read_text(encoding='utf-8-sig'))['current_owner']=='01a1a18e'
m=json.loads((B/'files-sha256.json').read_text(encoding='utf-8'))
intents={}
for name in ['W_source_intents_resolved.json','W_other_intents_resolved.json']:
 for row in json.loads((O/name).read_text(encoding='utf-8'))['rows']:
  assert row['path'] not in intents
  intents[row['path']]=row['disposition']
assert len(intents)==1318
rows=[]
for old in m['files']:
 p=old['path'];actual=sha(R/p)
 outcome='original_bytes_active' if actual==old['sha256'] else ('different_active_bytes_original_in_patch' if actual else 'original_path_absent_original_in_patch')
 rows.append({'path':p,'original_sha256':old['sha256'],'final_sha256':actual,'outcome':outcome,'original_reviewed_intent':intents.get(p,'new io.tsv preserved from user-owned interval'),'original_protected_in_patch':True})
assert len(rows)==1319 and len({r['path'] for r in rows})==1319
assert next(r for r in rows if r['path']=='io.tsv')['outcome']=='original_bytes_active'
scene_changes=[]
for p,expected in j['scene_sha256'].items():
 if sha(R/p)!=expected:scene_changes.append(p)
assert not scene_changes,scene_changes
status=g('status','--porcelain=v1','-z','-uall','--no-renames')
assert not any(line[3:].decode().lower().endswith('.unity') for line in status.split(b'\0') if line)
(S/'final_status.nul').write_bytes(status)
(S/'final_status.txt').write_text('\n'.join(x.decode('utf-8') for x in status.split(b'\0') if x)+'\n',encoding='utf-8')
head=g('rev-parse','HEAD').decode().strip()
assert head=='01f37379e9e256ea1e4baa1d6255284238cca7d7'
result={'at':datetime.datetime.now().astimezone().isoformat(),'head':head,'parents':g('show','-s','--format=%P',head).decode().split(),'branch':g('branch','--show-current').decode().strip(),'target':'3632a379b6e160a12cc19377ee3330d533cc080b','original_count':len(rows),'outcome_counts':dict(collections.Counter(r['outcome'] for r in rows)),'status_rows':sum(bool(x) for x in status.split(b'\0')),'status_sha256':hashlib.sha256(status).hexdigest(),'scene_count':len(j['scene_sha256']),'scene_changes':scene_changes,'rows':rows}
(S/'final_environment_snapshot.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False))
