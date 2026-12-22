import argparse,hashlib,json,re,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('target',nargs='?',default='master',choices=['master','dev']);a=ap.parse_args()
SRC=HERE/f'non_tsv_{a.target}/final'
INV=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
WT=fr'D:\x3p-wt-bf-df-sync-{a.target}-20261112'
guids={};duplicates=[];lfs=[]
for p in SRC.rglob('*'):
    if not p.is_file():continue
    rel=p.relative_to(SRC).as_posix();b=p.read_bytes()
    if p.suffix=='.meta':
        m=re.search(rb'^guid: ([0-9a-f]{32})$',b,re.M)
        if m:
            g=m[1].decode()
            if g in guids and guids[g].lower()!=rel.lower():duplicates.append([g,guids[g],rel])
            guids[g]=rel
    if b.startswith(b'version https://git-lfs.github.com/spec/v1'):
        oid=re.search(rb'oid sha256:([0-9a-f]+)',b)[1].decode();size=int(re.search(rb'size (\d+)',b)[1])
        obj=Path(r'C:\x3-project\.git\lfs\objects')/oid[:2]/oid[2:4]/oid
        present=obj.is_file() and obj.stat().st_size==size
        valid=present and hashlib.sha256(obj.read_bytes()).hexdigest()==oid
        lfs.append({'file':rel,'oid':oid,'size':size,'present':present,'sha256_ok':valid})
patterns=HERE/f'{a.target}_promoted_guids.txt';patterns.write_text(''.join('guid: '+g+'\n' for g in guids),encoding='utf-8')
collisions=[]
refs={b:subprocess.check_output(['git','-C',WT,'rev-parse','origin/'+b]).decode().strip() for b in ['dev','master','dev_festival']}
for branch,ref in refs.items():
    proc=subprocess.run(['git','-C',WT,'grep','-F','-f',str(patterns),ref,'--','client/Assets/*.meta','client/Assets/**/*.meta'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    assert proc.returncode in (0,1),proc.stderr.decode('utf-8','replace')
    for line in proc.stdout.decode('utf-8','replace').splitlines():
        m=re.match(r'[^:]+:(.*):guid: ([0-9a-f]{32})$',line)
        if m and m[1].lower()!=guids[m[2]].lower():collisions.append({'branch':branch,'guid':m[2],'target_path':m[1],'source_path':guids[m[2]]})
report={'target':a.target,'refs':refs,'guid_count':len(guids),'internal_duplicates':duplicates,'cross_branch_collisions':collisions,'lfs_count':len(lfs),'lfs_bytes':sum(x['size'] for x in lfs),'lfs':lfs}
(HERE/('resource_preflight.json' if a.target=='master' else 'dev_resource_preflight.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'guids':len(guids),'internal_duplicates':duplicates,'cross_branch_collisions':collisions,'lfs_count':len(lfs),'lfs_missing_or_bad':[x['file'] for x in lfs if not x['sha256_ok']]},ensure_ascii=False))
raise SystemExit(1 if duplicates or collisions or any(not x['sha256_ok'] for x in lfs) else 0)
