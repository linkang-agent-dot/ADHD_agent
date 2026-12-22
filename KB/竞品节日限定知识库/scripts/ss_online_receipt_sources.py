"""Resolve exact SS publication bindings from legacy and combined night receipts."""
import hashlib,json
from pathlib import Path

PREFIX='State_of_Survival-skin-'
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def resolve_receipt(path):
    path=Path(path);receipt=read(path)
    keys={k for k in receipt.get('keys',[]) if k.startswith(PREFIX)}
    if receipt.get('result')!='PASS' or not keys:return None
    policy_path=Path(receipt['approved_scope'])
    assert sha(policy_path)==receipt['approved_scope_sha256'],policy_path
    policy=read(policy_path)
    assert set(receipt['keys'])<=set(policy['approved_keys'])
    sources=[]
    if 'source_manifest_snapshot' in policy:
        sources.append((keys,Path(policy['source_manifest_snapshot']),policy['source_manifest_snapshot_SHA'],None))
    elif policy.get('sources'):
        for source in policy['sources']:
            selected=keys&{source['key_prefix']+str(sid) for sid in source['ids']}
            if selected:sources.append((selected,Path(source['path']),source['sha256'],source['key_prefix']))
    else:
        assert policy.get('source_admissions'),('Unsupported publication policy',policy_path)
        for admission in policy['source_admissions']:
            selected=keys&set(admission.get('keys',[]))
            if not selected:continue
            if admission.get('frozen_manifest'):
                source=Path(admission['frozen_manifest']);expected=admission['source_manifest_sha256']
            else:
                nested=read(Path(admission['scope_resolution']))
                source=Path(nested['source_manifest_snapshot']);expected=nested['source_manifest_snapshot_SHA']
            sources.append((selected,source,expected,None))
    bindings={};source_proofs=[]
    for selected,source,expected,prefix in sources:
        assert sha(source)==expected,source
        rows={}
        for original in read(source)['records']:
            row=dict(original);row['id']=str(row['id']);key=row.get('key')
            if key is None:
                assert prefix==PREFIX,('Missing explicit source key prefix',source)
                key=prefix+str(row['id']);row['key']=key
            rows[key]=row
        assert selected<=rows.keys()
        assert not selected&bindings.keys(),('Ambiguous source bindings',selected)
        for key in selected:
            assert str(rows[key]['id'])==key.rsplit('-',1)[1]
            bindings[key]={'row':rows[key],'source_manifest':str(source),'source_manifest_sha256':expected}
        source_proofs.append({'path':str(source),'sha256':expected,'keys':sorted(selected)})
    assert bindings.keys()==keys,('Unresolved SS keys',keys-bindings.keys())
    proof={'path':str(path),'sha256':sha(path),'keys':sorted(keys),'approved_scope':str(policy_path),'approved_scope_sha256':sha(policy_path),'source_manifests':source_proofs}
    return receipt,policy,bindings,proof
