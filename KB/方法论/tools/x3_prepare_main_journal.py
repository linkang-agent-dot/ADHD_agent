"""Create a source rollback journal from a fresh patch freeze and reviewed trees.

Reads the main working tree; writes only --out and private indexes. It never
stashes, merges, edits source, stops servers, or contacts Unity. Ownership and
the complete patch baseline must match before it runs.
"""
import argparse,datetime,hashlib,json,os,re,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from x3_restore_inflight import Reader,file_sha

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ['patch-bundle','candidate-repo','merge-tree','candidate-tree','target','runtime-profile','out','run-id']:ap.add_argument('--'+name,required=True)
 a=ap.parse_args();bundle=Path(a.patch_bundle).resolve();out=Path(a.out).resolve();out.mkdir(parents=True,exist_ok=True)
 m=json.loads((bundle/'files-sha256.json').read_text(encoding='utf-8'));profile=json.loads(Path(a.runtime_profile).read_text(encoding='utf-8'));repo=Path(profile['repo']).resolve();candidate=Path(a.candidate_repo).resolve()
 assert repo==Path(r'C:\x3-project') and not out.is_relative_to(repo)
 assert json.loads(Path(profile['owner_file']).read_text(encoding='utf-8-sig'))['current_owner'] in [profile['session'],profile['session'][:8]],'Unity/main still belongs to another owner'
 env=dict(os.environ,GIT_OPTIONAL_LOCKS='0');prefix=['git','-C',str(repo)]
 def git(*args,private_env=None,input=None):return subprocess.check_output(prefix+list(args),env=private_env or env,input=input)
 assert git('rev-parse','HEAD').decode().strip()==m['HEAD']
 assert git('branch','--show-current').decode().strip()==m['branch']
 assert git('status','--porcelain=v1','-z','-uall')==(bundle/'git-state/porcelain.nul').read_bytes(),'baseline status drift'
 gitdir=Path(git('rev-parse','--absolute-git-dir').decode().strip());assert file_sha(gitdir/'index')==m['original_index_sha256'],'baseline index drift'
 snapshot={r['path']:r for r in m['files']}
 for p,r in snapshot.items():assert file_sha(repo/p)==r['sha256'],'baseline content drift: '+p
 common=Path(git('rev-parse','--path-format=absolute','--git-common-dir').decode().strip())
 storage_raw=subprocess.run(prefix+['config','--path','--get','lfs.storage'],env=env,capture_output=True)
 storage=Path(storage_raw.stdout.decode().strip()) if storage_raw.returncode==0 else common/'lfs'
 if not storage.is_absolute():storage=common/storage
 R=Reader(prefix,env)
 def material(raw):
  if raw and raw.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
   d=dict(line.split(' ',1) for line in raw.decode().splitlines());oid=d['oid'][7:];p=storage/'objects'/oid[:2]/oid[2:4]/oid
   assert p.is_file(),'missing cached LFS object before maintenance: '+oid
   raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==oid and len(raw)==int(d['size'])
  return raw
 def sha(raw):return hashlib.sha256(raw).hexdigest() if raw is not None else None
 refs=list(dict.fromkeys([m['HEAD'],a.target,a.merge_tree,a.candidate_tree]))
 paths=set(snapshot)
 for ref in (a.merge_tree,a.candidate_tree):paths.update(p.decode() for p in git('diff','--no-renames','--name-only','-z',m['HEAD'],ref).split(b'\0') if p)
 paths.update('.githooks/'+n for n in ['post-checkout','post-commit','post-merge','pre-push'])
 fold={}
 for p in paths:
  assert not p.lower().endswith('.unity') and '\\' not in p and ':' not in p and '..' not in Path(p).parts,p
  assert p.casefold() not in fold,(p,fold.get(p.casefold()));fold[p.casefold()]=p
 rows=[]
 for p in sorted(paths):
  file=repo/p;assert not file.is_dir(),p;before=file_sha(file);original=R.get(m['HEAD']+':'+p);transform=None
  if before is not None and p not in snapshot:
   data=material(original);assert data is not None,'unprotected local file: '+p
   if sha(data)!=before:
    data=data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n');assert sha(data)==before,'unreconstructable clean preimage: '+p;transform='crlf'
  allowed={before}
  for ref in refs:
   data=material(R.get(ref+':'+p));allowed.add(sha(data))
   if data is not None and b'\x00' not in data:allowed.add(sha(data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')))
  row={'path':p,'before_exists':before is not None,'before_sha256':before,'allowed_after_sha256':sorted(allowed,key=lambda x:x or '')}
  if transform:row['before_transform']=transform
  rows.append(row)
 R.close()
 # Generate the expected stage identity without touching the real index.
 stages=[]
 for n,tree in enumerate([m['HEAD'],a.merge_tree]):
  penv=dict(env,GIT_INDEX_FILE=str(out/('expected-'+str(n)+'.index')))
  git('read-tree',tree,private_env=penv);stages.append(sha(git('ls-files','--stage','-z',private_env=penv)))
 metadata={}
 for name in ['MERGE_HEAD','MERGE_MSG','MERGE_MODE','AUTO_MERGE','ORIG_HEAD']:
  p=gitdir/name;before=file_sha(p)
  assert name=='ORIG_HEAD' or before is None,'existing transaction: '+name
  known=[before,None]
  if name=='MERGE_HEAD':known.append(sha((a.target+'\n').encode()))
  if name=='MERGE_MODE':known.extend(sha(v) for v in [b'no-ff',b'no-ff\n'])
  if name=='ORIG_HEAD':known.append(sha((m['HEAD']+'\n').encode()))
  metadata[name]={'before_exists':before is not None,'before_sha256':before,'allowed_after_sha256':list(dict.fromkeys(known))}
 # A normal git merge/commit command's completed intermediate stage/metadata
 # hashes must be appended by its transaction runner before further mutations.
 runtime={phase:[{'argv':['python','-X','utf8',str(Path(__file__).with_name('x3_main_maintenance_runtime.py')),'--profile',str(Path(a.runtime_profile).resolve()),'--phase',phase],'cwd':str(repo)}] for phase in ['stop','build','start','verify']}
 scenes={p.decode():file_sha(repo/p.decode()) for p in git('ls-files','-z','--','*.unity').split(b'\0') if p}
 journal={'run_id':a.run_id,'repo':str(repo),'original_head':m['HEAD'],'branch':m['branch'],'owner_file':profile['owner_file'],'session':profile['session'],'allowed_heads':[m['HEAD']],'allowed_stage_sha256':stages,'paths':rows,'transaction_metadata':metadata,'runtime':runtime,'lfs_storage':str(storage),'scene_sha256':scenes,'prepared_at':datetime.datetime.now().astimezone().isoformat(),'target':a.target,'reviewed_merge_tree':a.merge_tree,'reviewed_candidate_tree':a.candidate_tree,'requires_transaction_registration':True}
 path=out/'live-journal.json';assert not path.exists(),'do not overwrite an active journal'
 path.write_text(json.dumps(journal,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'journal':str(path),'files':len(rows),'stages':len(stages),'source_writes':False},ensure_ascii=False))

if __name__=='__main__':main()
