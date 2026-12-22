"""Parameterize the verified immutable staging: frozen host, original source batch, and up to two groups."""
import argparse,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--version',required=True);ap.add_argument('--revision',required=True);ap.add_argument('--groups',required=True);ap.add_argument('--suffix',required=True);ap.add_argument('--allow-sorting',action='store_true');ap.add_argument('--allow-effects',action='store_true');a=ap.parse_args();groups=a.groups.split(',');assert len(groups)==2 and all(g.isascii() and g.isalnum() for g in groups);assert a.version.startswith('v') and a.version[1:].isdigit() and a.revision.replace('_','').isalnum() and a.suffix.isdigit();assert not a.allow_effects or a.allow_sorting
p=Path(__file__).with_name('ss_visibility10_stage_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig');pairs=[('认领_前段Visibility10_1338.json','认领_前段Visibility_'+a.revision+'.json'),('前段Visibility10','前段Visibility_'+a.revision),('outputs/v10','outputs/'+a.version),('宿主源码/v10_','宿主源码/'+a.version+'_'),('SsOriginalCapture_v10.apk','SsOriginalCapture_'+a.version+'.apk'),("[('N101',ids[:5]),('N102',ids[5:])]",repr([(groups[0],None),(groups[1],None)])),("('ss_visibility10_'+group+'_v10_1350')","('ss_visibility_'+group+'_'+"+repr(a.version+'_'+a.suffix)+')'),('Unapproved claimed original front157 only. Original speed; 365 samples60s of continuing emitters, no all-phase return claim. Original70s273 retained.','Unapproved claimed original front157 only. Original speed and finite original source intervals retained. Covers are excerpts; long LCM is an observation segment, no strict all-phase return claim.')]
for old,new in pairs:assert old in s,old;s=s.replace(old,new)
placeholder=repr([(groups[0],None),(groups[1],None)]);s=s.replace(placeholder,"[("+repr(groups[0])+",ids[:5]),("+repr(groups[1])+",ids[5:])]")
anchor="worker.write_text(s,encoding='utf-8')";assert s.count(anchor)==1
guard_anchor="receipt['df_before']=text('shell','df','-k','/data');"
guard_code=guard_anchor+"receipt['device_free_before_bytes']=int(receipt['df_before'].splitlines()[-1].split()[3])*1024;assert receipt['device_free_before_bytes']>=2*2**30,'Phone below2GiB free: no install, no cleanup';"
s=s.replace(anchor,"assert s.count("+repr(guard_anchor)+")==1;s=s.replace("+repr(guard_anchor)+","+repr(guard_code)+");"+anchor)
env={'__file__':str(p),'__name__':'__main__'}
if a.allow_sorting:
 A=p.parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';claim=json.loads((A/('认领_前段Visibility_'+a.revision+'.json')).read_text(encoding='utf-8-sig'));assert claim['family']==('effects' if a.allow_effects else 'sorting');env['expected_by_id']={r['id']:r for r in claim['records']}
 for old,new in [("expected=pr['component_counts']['MonoBehaviour'];assert len(row['unsupported_MonoBehaviour'])==expected","expected=expected_by_id[sid]['night_count'];assert len(row['unsupported_MonoBehaviour'])==expected+expected_by_id[sid]['sorter_count']"),("'expectedOriginalSorters':0,'originalEffects':[]","'expectedOriginalSorters':expected_by_id[sid]['sorter_count'],'originalSortingLayer':expected_by_id[sid]['sorter_layer'],'expectedOriginalNightTypes':expected_by_id[sid]['original_Night_types'],'originalEffects':[]")]:assert old in s,old;s=s.replace(old,new)
if a.allow_effects:
 audit=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/批量303')/('前段Visibility_'+a.revision)/'原VisualEffect字段绑定.json';bindings=json.loads(audit.read_text(encoding='utf-8-sig'));effects={r['id']:r['original_effects'] for r in bindings['records']};assert set(effects)==set(claim['ids']) and all(len(effects[r['id']])==r['effect_count'] for r in claim['records']);env['source_effects']=effects
 old="==expected+expected_by_id[sid]['sorter_count']";assert s.count(old)==1;s=s.replace(old,old+"+len(source_effects[sid])");old="'originalEffects':[]";assert s.count(old)==1;s=s.replace(old,"'originalEffects':source_effects[sid]")
exec(compile(s,str(p),'exec'),env)
if a.allow_effects:
 import hashlib
 for row in env['outputs']:
  out=Path('E:/CompetitorRender/SSCity_01a1f316_20261120/原生输入')/row['input'];q=out/'source_effect_binding_audit.json';q.write_bytes(audit.read_bytes());f=out/'input.json';identity=json.loads(f.read_text(encoding='utf-8-sig'));identity.update(original_effect_binding_audit=str(audit),original_effect_binding_audit_sha256=hashlib.sha256(q.read_bytes()).hexdigest(),original_effect_binding_audit_copy=q.name);f.write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8')
