from dw_single_rig_batch_20261119 import OUT,read_json,write_json,load_bundle
rows=[]
for r in read_json(OUT/'prepared.json')['records']:
    if r['model'] not in ['WorldTroopSkin_Fish','WorldTroopSkin_PiJiuJie']:continue
    env,objects=load_bundle(r['source_clip_bundle']['path']);t=objects[int(r['source_clip_id'])].read_typetree()
    rows.append({'model':r['model'],'clip_id':r['source_clip_id'],'wrap_mode':t.get('m_WrapMode'),'legacy':t.get('m_Legacy'),'clip_settings':t.get('m_AnimationClipSettings'),'muscle_flags':{k:v for k,v in t.get('m_MuscleClip',{}).items() if k not in ['m_Clip','m_DeltaPose','m_ValueArrayDelta','m_IndexArray']},'keys':list(t)})
write_json(OUT/'track_r2/original_clip_contract.json',rows)
print(__import__('json').dumps(rows,ensure_ascii=False)[:5000])
