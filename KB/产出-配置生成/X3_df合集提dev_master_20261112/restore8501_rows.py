import argparse,csv,hashlib,io,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent/'restore8501';SOURCE=json.loads((HERE/'source_view.json').read_text(encoding='utf-8'));PATH=SOURCE['file'];IDS={'850101','850102','850103'}
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['df','dev','master']);a=ap.parse_args();t=a.target
WT=Path(SOURCE['wt']) if t=='df' else Path(fr'D:\x3p-wt-bf-df-sync-{t}-20261112');branch=SOURCE['branch'] if t=='df' else f'feature/bf-df-sync-{t}-20261112'
def git(*args):return subprocess.check_output(['git','-C',str(WT),*args])
def sha(x):return hashlib.sha256(x).hexdigest()
assert git('branch','--show-current').decode().strip()==branch
assert not git('status','--porcelain').strip()
before=git('show','HEAD:'+PATH);assert (WT/PATH).read_bytes()==before
before_lines=before.splitlines(keepends=True);assert not any(r.split(b'\t',1)[0].decode() in IDS for r in before_lines)
csv.field_size_limit(2147483647)
metadata=list(csv.reader(io.StringIO(before.decode('utf-8')),delimiter='\t'))[:6]
assert {'ID','ContentID','ChangeItem','NeedItem','Limit'}<=set(metadata[5]),metadata[5]
source_rows={r.split(b'\t',1)[0].decode():r for r in (HERE/'master_three_rows.tsv').read_bytes().splitlines(keepends=True)}
# Confirm two layers: live AO Content8501 -> shop rows -> existing Item keys.
ao=list(csv.reader(io.StringIO(git('show','HEAD:gdconfig/tsv/ActvOnline__ActvOnline.tsv').decode('utf-8')),delimiter='\t'));aoh=ao[5];ao_rows={r[0]:dict(zip(aoh,r)) for r in ao[6:] if r and r[0]}
assert all(ao_rows[k]['ContentID']=='8501' and ao_rows[k]['IsOn']=='1' for k in ['108501','108502'])
items=list(csv.reader(io.StringIO(git('show','HEAD:gdconfig/tsv/Item__Item.tsv').decode('utf-8')),delimiter='\t'));item_ids={r[0] for r in items[6:] if r}
for raw in source_rows.values():
    row=dict(zip(metadata[5],raw.decode().rstrip('\n').split('\t')))
    assert row['ContentID']=='8501' and row['ChangeItem'] in item_ids and row['NeedItem'] in item_ids
args=[sys.executable,r'C:\ADHD_agent\KB\方法论\tools\x3_row_sync_branch.py','--src-repo',str(WT),'--base',SOURCE['df_base'],'--head',SOURCE['source_view_head'],'--dst-repo',str(WT),'--files',PATH]
for mode in ['dry','apply']:
    with (HERE/f'{t}_rowsync_{mode}.log').open('wb') as f:p=subprocess.run(args+(['--dry-run'] if mode=='dry' else []),stdout=f,stderr=subprocess.STDOUT)
    assert p.returncode==0,(t,mode,p.returncode)
after=(WT/PATH).read_bytes();after_lines=after.splitlines(keepends=True)
recovered={}
for k in IDS:
    hit=[r for r in after_lines if r.split(b'\t',1)[0].decode()==k];assert len(hit)==1 and hit[0]==source_rows[k],k;recovered[k]=sha(hit[0])
filtered=b''.join(r for r in after_lines if r.split(b'\t',1)[0].decode() not in IDS)
assert filtered==before,'unrelated table bytes changed'
assert git('diff','--numstat').decode().startswith('3\t0\t'+PATH)
assert git('diff','--name-only').decode().splitlines()==[PATH]
(HERE/f'{t}_before.tsv').write_bytes(before)
report={'target':t,'wt':str(WT),'branch':branch,'before_tip':git('rev-parse','HEAD').decode().strip(),'before_table_sha256':sha(before),'after_table_sha256':sha(after),'added_ids':sorted(IDS),'deleted_rows':0,'changed_existing_rows':0,'all_other_bytes_unchanged':True,'restored_master_row_sha256':recovered,'two_layer_references':'108501/108502 IsOn1 Content8501 -> 3 exchange rows -> ChangeItem/NeedItem exist in Item','source_view':SOURCE['source_view_head'],'source_master':SOURCE['source_master'],'official_rowsync_exit':[0,0]}
(HERE/f'{t}_table_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False),flush=True)
