"""Validate an explicitly approved original clip without changing its source flags."""
import json
from pathlib import Path
from gallery_external_media import sha

LABEL='原片段手动触发展示·非地图默认自动循环'

def collect(row,evidence_dir,checked):
    info=row['manual_original_state_proof'];name=info['selected_state']
    assert row['manual_original_state_display'] is True and info['display_label']==LABEL
    source=checked({'path':info['source_fields'],'sha256':info['source_fields_sha256']})
    authority=checked({'path':info['authority'],'sha256':info['authority_sha256']})
    raw=Path(source['path']).read_bytes();data=json.loads(raw)
    assert str(data['id'])==str(row['id']) and data['source']['sha256']==row['original_source']['sha256']
    candidates=[]
    for script in data['scripts']:
        fields=script['fields'];states={s['name']:s for s in fields['m_States']}
        if name not in states:continue
        assert fields['m_Enabled']==1
        assert fields['m_PlayAutomatically']==0 or not states.get('Default',{}).get('clip',{}).get('m_PathID')
        assert name==next(v for v in ['idle','show','act'] if v in states and states[v]['clip']['m_PathID'])
        assert states[name]['clip']==info['source_clip_reference'] and states[name]['clip']['m_PathID']!=0
        candidates.append(script)
    assert candidates,'Selected original named clip must match an enabled serialized component'
    snapshot=evidence_dir/'inputs'/('manual_state_source_'+source['sha256']+'.json')
    if snapshot.exists():assert snapshot.read_bytes()==raw
    else:snapshot.write_bytes(raw)
    assert sha(snapshot)==source['sha256']
    return {'display_label':LABEL,'selected_state':name,'source_fields':source,'source_fields_snapshot':str(snapshot),
            'source_clip_reference':info['source_clip_reference'],'original_serialized_components':candidates,
            'source_prefab_sha256':row['original_source']['sha256'],'authority':authority,
            'source_flags_modified':False,'default_map_autoplay_asserted':False,'priority':'idle > show > act'}
