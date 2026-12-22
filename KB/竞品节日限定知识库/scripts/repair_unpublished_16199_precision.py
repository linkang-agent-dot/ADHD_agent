"""Repair only the new unpublished overlay; raw source audits are immutable."""
import copy,json
from pathlib import Path
from attach_lw_half_explicit_subset import web_safe_integers
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;E=R/'美术资产/网页验收_LW后半救回16199_20261120';O=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\native_appearance_overlays.json');key='last_war-skin-16199'
assert not (E/'deployment.json').exists() and json.loads((E/'approved_scope.json').read_text(encoding='utf-8'))['approved_keys']==[key]
before=json.loads((E/'overlay_before.json').read_text(encoding='utf-8'));raw=O.read_bytes();data=json.loads(raw)
assert {k for k in set(before)|set(data) if before.get(k)!=data.get(k)}=={key}
proof=data[key]['original_world_proof'];proof_before=copy.deepcopy(proof)
for item in proof['native_component_audits'].values():
 assert sha(item['snapshot'])==sha(item['source_path'])==item['sha256']
 item['audit']=web_safe_integers(item['audit']);item['audit_integer_encoding']='Integers beyond JavaScript safe range are exact decimal strings; original JSON bytes and SHA retained in the source snapshot.'
for media in data[key]['additional_preview_media']:
 if media['id'] in ['lw-half-full-16199','lw-half-video-16199']:media['source_evidence']=copy.deepcopy(proof)
backup=E/'unpublished_overlay_before_precision_fix.json';assert not backup.exists();backup.write_bytes(raw)
assert O.read_bytes()==raw
staged=O.with_suffix('.json.next');staged.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');staged.replace(O)
assert {k for k in set(before)|set(data) if before.get(k)!=data.get(k)}=={key}
(E/'proof_precision_fix.json').write_text(json.dumps({'result':'APPLIED_PENDING_FRESH_BROWSER','changed_key':key,'source_audit_bytes_unchanged':True,'original_overlay_backup':str(backup),'original_overlay_sha256':sha(backup),'new_overlay_sha256':sha(O),'encoding':'Unsafe integers encoded as decimal strings only in web projection.'},ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: only unpublished16199 proof projection changed; source bytes and every other overlay preserved')
