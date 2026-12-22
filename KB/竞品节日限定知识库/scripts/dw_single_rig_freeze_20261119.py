"""Freeze thirteen source-basis candidates for parent review; never changes media or web data."""
import hashlib,json
from datetime import datetime
from pathlib import Path
from dw_single_rig_batch_20261119 import ROOT,OUT,read_json,write_json,batch_sheet
d=read_json(OUT/'candidate_manifest_source_basis.json');audit=read_json(OUT/'visible_parts_audit.json');by_model={r['model']:r for r in audit['rows']}
exclude={'WorldTroopSkin_Fish','WorldTroopSkin_PiJiuJie','WorldTroopSkin_VehicleAiXinChe'}
records=[];brief=[]
for row in d['records']:
    source=by_model[row['model']];emitting=[]
    for n in source['initial_active_particle_nodes']:
        if any(p.get('emission_enabled') and p.get('playOnAwake') for p in n['particles']):
            emitting.append({'path':n['path'],'particle_renderer_enabled':any(r['type']=='ParticleSystemRenderer' and r.get('enabled') for r in n['renderers']),'source_particles':n['particles']})
    summary={'model':row['model'],'name':row['name'],'source_particle_total':source['source_particle_total'],'initial_active_emitting_particle_nodes':emitting,'initial_emitting_and_renderer_enabled_count':sum(r['particle_renderer_enabled'] for r in emitting),'omitted_renderers':source['omissions'],'animated_translation_ranges':source['animated_translation_ranges'],'source_visibility_scope':'Initial source hierarchy, emission and renderer enable only; runtime toggles are not proved. Total PS count is not a visual missing-FX count.'}
    brief.append(summary)
    if row['model'] in exclude:continue
    files=[Path(row['gif']),Path(row['evidence']),Path(row['contact_sheet']),Path(row['source_glb']),Path(row['source_glb']).parent/'original_walk_samples.json']
    assert all(p.is_file() for p in files)
    frozen={**row,'source_visibility_summary':summary,'source_visibility_audit':str(OUT/'visible_parts_audit.json'),'source_visibility_audit_sha256':hashlib.sha256((OUT/'visible_parts_audit.json').read_bytes()).hexdigest(),'frozen_files_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'supersedes_initial_candidate':str(Path(row['source_glb']).parent/'candidate.json'),'initial_candidate_flag_explanation':'initial_candidate_not_for_gallery refers to the old +90deg candidate, not this source_basis revision; this revision awaits parent review.'}
    records.append(frozen)
assert len(records)==13
sheet=batch_sheet(records)
frozen_sheet=sheet.with_name('DW_单rig候选_13根可审_source_basis_20261119.png');frozen_sheet.write_bytes(sheet.read_bytes())
result={'frozen_at':datetime.now().astimezone().isoformat(),'records':records,'excluded_models':sorted(exclude),'contact_sheet':str(frozen_sheet),'source_basis_evidence':str(OUT/'basis_probe/world_basis_fit.json'),'source_visibility_audit':str(OUT/'visible_parts_audit.json'),'source_visibility_summary':str(OUT/'visible_parts_brief.json'),'complete_game_presentation_accepted':False,'review_owner':'parent only','web_data_modified':False,'scope':'Thirteen whole-body/exact-native-run candidates in corrected native world basis. Source-active body FX missing is explicitly itemized; no claim that these are exact Unity shader/full client effects.'}
write_json(OUT/'visible_parts_brief.json',{'rows':brief})
write_json(OUT/'candidate_batch_13_review_20261119.json',result)
kb=ROOT/'美术资产/DW_单rig离线候选_20261119.json';write_json(kb,{'manifest':str(OUT/'candidate_batch_13_review_20261119.json'),'contact_sheet':str(frozen_sheet),'candidate_count':13,'total_rendered_candidates':16,'accepted_as_complete_game_effects':False,'source_visibility_brief':str(OUT/'visible_parts_brief.json')})
print(json.dumps({'frozen_candidates':len(records),'contact_sheet':str(frozen_sheet),'manifest':str(OUT/'candidate_batch_13_review_20261119.json'),'source_visibility_brief':str(OUT/'visible_parts_brief.json')},ensure_ascii=False))
