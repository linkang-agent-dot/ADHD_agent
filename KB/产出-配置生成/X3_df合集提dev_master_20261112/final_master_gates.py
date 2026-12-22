import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('target',nargs='?',default='master',choices=['dev','master']);a=ap.parse_args()
WT=Path(fr'D:\x3p-wt-bf-df-sync-{a.target}-20261112')
TARGET='fc3f9aa1f5390641bba64041739cefe6532a0353' if a.target=='master' else json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))['tips']['dev']
sync_path=HERE/f'{a.target}_target_sync.json'
sync=json.loads(sync_path.read_text(encoding='utf-8')) if sync_path.exists() else None
if sync:TARGET=sync['target']
def git(*args):return subprocess.check_output(['git','-C',str(WT),*args]).decode().strip()
tip=git('rev-parse','HEAD');parents=git('show','-s','--format=%P','HEAD').split()
anchor='7fe935273cc87522606e827246fcf6ede783c3bf' if a.target=='master' else '2a6c000f227dcc61ccb3ea00c39f9e8bacb76c81'
if sync:anchor=sync['merge_commit']
anchor_parents=git('show','-s','--format=%P',anchor).split()
assert len(anchor_parents)==2 and anchor_parents[1]==TARGET
subprocess.run(['git','-C',str(WT),'merge-base','--is-ancestor',anchor,tip],check=True)
if tip!=anchor and a.target=='master' and not sync:
    extra=git('diff','--name-only',anchor,tip).splitlines()
    allowed=['client/Assets/Scripts/UI/Club/HeroClubQteAudio.cs','client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs']
    assert set(extra)<=set(allowed+['client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs']),extra
    for f in allowed:
        source=subprocess.check_output(['git','-C',str(WT),'show','f5fbe3c97a9d87e01510cbd493a0e4e86bb5dec7:'+f])
        assert (WT/f).read_bytes()==source,f
proto=json.loads((HERE/f'{a.target}_protocol_regeneration.json').read_text(encoding='utf-8'))
assert proto.get('official_compare_after')==[] and proto.get('canonical_idempotent') and proto.get('applied')
version='client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs'
assert hashlib.sha256((WT/version).read_bytes()).hexdigest()==proto['version_sha256']
for f in ['client/Assets/Scripts/UI/Club/HeroClubQteAudio.cs','client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs']:
    assert (WT/f).read_bytes()==subprocess.check_output(['git','-C',str(WT),'show','f5fbe3c97a9d87e01510cbd493a0e4e86bb5dec7:'+f])
audit=json.loads((HERE/('master_tsv_independent_audit_R2_fullproof.json' if a.target=='master' else 'dev_tsv_independent_audit_R1.json')).read_text(encoding='utf-8'))
for table in audit['tables']:
    assert hashlib.sha256((WT/table['path']).read_bytes()).hexdigest()==table['sha256'],table['path']
expected=set(json.loads((HERE/f'{a.target}_staged_files.json').read_text(encoding='utf-8'))['files'])
changed=set(git('diff','--name-only',TARGET,'HEAD').splitlines());assert changed==expected,(changed-expected,expected-changed)
results=[]
commands=[('DK_prebuild',[sys.executable,'.agents/skills/displaykey/scripts/displaykey_gate.py','--pre-build','--ref',tip]),
          ('pre_push_static',[sys.executable,'gdconfig/scripts/pre_push_check.py','--dry-run',tip,TARGET])]
for name,args in commands:
    log=HERE/(('master5479_' if a.target=='master' else 'dev_')+name+'.log')
    with log.open('wb') as f:p=subprocess.run(args,cwd=WT,stdout=f,stderr=subprocess.STDOUT)
    results.append({'gate':name,'command':args,'cwd':str(WT),'exit':p.returncode,'log':str(log)})
    print(name,'exit',p.returncode,'log',str(log),flush=True)
    if p.returncode:
        print(log.read_text(encoding='utf-8',errors='replace')[-5000:],flush=True)
        break
report={'tip':tip,'parents':parents,'anchor_three_way_merge':anchor,'anchor_parents':anchor_parents,'target':TARGET,'diff_files':len(changed),'tsv_R2_fingerprints_stable':True,'additional_source_mr':5479,'protocol_generated_and_idempotent':True,'gates':results}
(HERE/f'{a.target}_final_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
raise SystemExit(0 if len(results)==2 and all(x['exit']==0 for x in results) else 1)
