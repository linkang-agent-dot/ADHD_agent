"""Freeze reviewed multi-rig source-run candidates with actual initial particle/renderer scope."""
import hashlib,json
from datetime import datetime
from pathlib import Path
from dw_multirig_batch_20261119 import ROOT,CACHE,OUT,REPORT,read,write,load,sha,sheet
report=read(REPORT);env=load(Path(report['source_bundle']).read_bytes());objects={o.path_id:o for o in env.objects};trees={}
def tree(i):
    if i not in trees:trees[i]=objects[i].read_typetree()
    return trees[i]
raw_models={r['model']:r for r in read(CACHE/'march_original_models.json')};records=[];audits=[]
for record in read(OUT/'candidate_manifest.json')['records']:
    queue=[(int(record['root_id']),'',True)];seen=set();nodes=[]
    while queue:
        gid,parent,parent_active=queue.pop(0)
        if gid in seen:continue
        seen.add(gid);go=tree(gid);path=(parent+'/'+go['m_Name']).lstrip('/');active=parent_active and bool(go['m_IsActive']);node={'path':path,'name':go['m_Name'],'source_initial_active_hierarchy':active,'particles':[],'renderers':[],'legacy_animations':[],'animators':[]}
        for ref in go['m_Component']:
            p=ref.get('component',ref)
            if p['m_FileID'] or not p['m_PathID']:continue
            obj=objects[int(p['m_PathID'])];kind=obj.type.name
            if kind not in ['Transform','RectTransform','ParticleSystem','ParticleSystemRenderer','SkinnedMeshRenderer','MeshRenderer','Animator','Animation']:continue
            data=tree(obj.path_id)
            if kind in ['Transform','RectTransform']:
                node['localScale']=data['m_LocalScale']
                if all(abs(data['m_LocalScale'][k])<1e-8 for k in 'xyz'):node['source_initial_active_hierarchy']=active=False
                for child in data['m_Children']:
                    if not child['m_FileID']:queue.append((tree(child['m_PathID'])['m_GameObject']['m_PathID'],path,active))
            elif kind=='ParticleSystem':node['particles'].append({'id':str(obj.path_id),'playOnAwake':data.get('playOnAwake'),'looping':data.get('looping'),'lengthInSec':data.get('lengthInSec'),'emission_enabled':data.get('EmissionModule',{}).get('enabled')})
            elif kind in ['MeshRenderer','SkinnedMeshRenderer','ParticleSystemRenderer']:node['renderers'].append({'id':str(obj.path_id),'type':kind,'enabled':data.get('m_Enabled'),'materials':data.get('m_Materials',[]),'mesh':data.get('m_Mesh')})
            elif kind=='Animator':node['animators'].append({'id':str(obj.path_id),'enabled':data.get('m_Enabled'),'avatar':data.get('m_Avatar'),'controller':data.get('m_Controller'),'applyRootMotion':data.get('m_ApplyRootMotion')})
            elif kind=='Animation':node['legacy_animations'].append({'id':str(obj.path_id),'playAutomatically':data.get('m_PlayAutomatically'),'clip':data.get('m_Animation'),'clips':data.get('m_Animations')})
        if node['particles'] or node['renderers'] or node['legacy_animations'] or node['animators']:nodes.append(node)
    omitted=raw_models[record['model']]['report'].get('omitted_renderers',[]);omissions=[]
    for r in omitted:
        pid=str(r.get('renderer','')).rsplit(':',1)[-1];exact=[n for n in nodes if any(x['id']==pid for x in n['renderers'])]
        omissions.append({**r,'source_nodes':exact or [n for n in nodes if n['name']==r.get('name')]})
    emitting=[]
    for n in nodes:
        if n['source_initial_active_hierarchy'] and any(p['playOnAwake'] and p['emission_enabled'] for p in n['particles']):emitting.append({'path':n['path'],'particle_renderer_enabled':any(r['type']=='ParticleSystemRenderer' and r['enabled'] for r in n['renderers']),'source_particles':n['particles']})
    summary={'model':record['model'],'name':record['name'],'source_particle_total':sum(len(n['particles']) for n in nodes),'initial_active_emitting_particle_nodes':emitting,'initial_emitting_and_renderer_enabled_count':sum(n['particle_renderer_enabled'] for n in emitting),'omitted_renderers':omissions,'extra_animators_unrestored':[a for a in record['source_animators'] if a['path']!=record['actor_path']],'legacy_animations_unrestored':record['source_other_animations'],'source_visibility_scope':'Source initial hierarchy/nonzero scale, playOnAwake, emission and renderer enabled only. Runtime toggles/other FX Animator/legacy idle remain unresolved; total PS count is not missing visible-FX count.'}
    audits.append({'model':record['model'],'source_nodes':nodes,'summary':summary})
    files=[Path(record['gif']),Path(record['evidence']),Path(record['contact_sheet']),Path(record['source_glb']),Path(record['source_glb']).parent/'original_walk_samples.json']
    record.update(source_visibility_summary=summary,source_report_omitted_renderers=omitted,source_particle_count=summary['source_particle_total'],frozen_files_sha256={str(p):sha(p) for p in files},review_owner='parent only',initial_candidate_not_for_gallery=False)
    records.append(record);print(record['name'],'visible_emitting_PS',summary['initial_emitting_and_renderer_enabled_count'],'otherFXAnimators',len(summary['extra_animators_unrestored']),'legacy',len(summary['legacy_animations_unrestored']),flush=True)
write(OUT/'visible_parts_audit.json',{'records':audits,'source_bundle':report['source_bundle'],'source_sha256':report['source_bundle_sha256']})
p=sheet(records);frozen_sheet=p.with_name('DW_多rig候选_3款冻结_首中帧_20261119.png');frozen_sheet.write_bytes(p.read_bytes())
write(OUT/'candidate_batch_3_review_20261119.json',{'frozen_at':datetime.now().astimezone().isoformat(),'records':records,'contact_sheet':str(frozen_sheet),'source_visibility_audit':str(OUT/'visible_parts_audit.json'),'source_basis_evidence':str(OUT/'world_basis_fit.json'),'complete_game_presentation_accepted':False,'review_owner':'parent only','web_data_modified':False,'scope':'Three source-basis verified original-world/all-skin original-run candidates. Extra source-visible FX/legacy animations remain explicitly unrendered.'})
write(ROOT/'美术资产/DW_多rig离线候选_20261119.json',{'manifest':str(OUT/'candidate_batch_3_review_20261119.json'),'contact_sheet':str(frozen_sheet),'staged':11,'candidates':len(records),'remaining_basis_unverified':8,'accepted_as_complete_game_effects':False})
