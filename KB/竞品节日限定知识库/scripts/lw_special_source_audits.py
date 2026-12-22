"""Freeze original managed playback/null-slot facts under exact batch approval."""
import json
from pathlib import Path

AS_IS_LABEL='原资源存在空材质槽·按原样展示'

def snapshot(info,row,e,checked,label):
    assert info['source_root_sha256']==row['original_source']['sha256']
    source=checked(info);raw=Path(source['path']).read_bytes();audit=json.loads(raw)
    assert str(audit.get('id',row['id']))==str(row['id'])
    if audit.get('source'):assert audit['source']['sha256']==info['source_root_sha256']
    dest=e/'inputs'/(label+'_'+row['id']+'_'+source['sha256']+'.json')
    if dest.exists():assert dest.read_bytes()==raw
    else:dest.write_bytes(raw)
    checked({'path':str(dest),'sha256':source['sha256']})
    return {'source':source,'snapshot':str(dest),'source_root_sha256':info['source_root_sha256'],'original_audit':audit}

def collect_null_slots(row,e,checked,authority):
    assert row['source_unassigned_material_as_is_approved'] is True and row['source_unassigned_material_diagnostic_only'] is False
    assert row['original_source_null_diagnostic_capture'] is True
    assert row['source_as_is_label']==AS_IS_LABEL
    proof=snapshot(row['source_unassigned_material_proof'],row,e,checked,'original_null_slots');audit=proof['original_audit']
    assert str(audit['root_path_id'])==str(row['source_world_root_path_id']) and audit['records']
    for renderer in audit['records']:
        assert renderer['nullSlots']
        for slot in renderer['nullSlots']:
            assert 0<=slot<renderer['slots']
            assert renderer['source_materials'][slot]['m_FileID']==renderer['source_materials'][slot]['m_PathID']==0
    return {**proof,'display_label':AS_IS_LABEL,'original_slots_preserved':True,'replacement_materials_added':False,
            'as_is_approved':True,'admission_authority':authority,'scope':'Exact approved roots only; original diagnostic/source flags retained, not an automatic material/G5 exception.'}
