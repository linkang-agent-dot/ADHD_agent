"""Reuse proven staging with exact accepted-native-metadata request bindings; never guess a cover's sibling request."""
import argparse,hashlib,json,shutil,sys
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');D=R.parent/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['plan','stage','attach']);ap.add_argument('--label',required=True,choices=['回收请求10','回收尾2','补列一10','补列二10','补列三10','补列四10','原组件样本1','原组件样本1_r2','原组件PS1','回收补列9']);a=ap.parse_args()
audit=D/'13根原请求_旧PNG元数据绑定.json';overrides={}
for row in read(audit)['records']:
 candidates=[c for c in row['candidates'] if c['exact_metadata_binding'] and c['supported_by_current_APK']]
 if candidates:assert len(candidates)==1;overrides[row['id']]=candidates[0]
assert len(overrides)==12
if a.label=='回收补列9':
 audit=D/'补列9根原请求_旧PNG元数据绑定.json';overrides={r['id']:r['selected'] for r in read(audit)['records'] if r['selected']};assert 1<=len(overrides)<=9;ids=list(overrides)
elif a.label.startswith('原组件样本1') or a.label=='原组件PS1':
 ids=['15011' if a.label=='原组件PS1' else '16024'];row=next(r for r in read(E/'approved_scope.json')['records'] if r['id']==ids[0]);req=Path(row['approved_record']['cover']['path']).parent.parent/'原证据'/ids[0]/'capture_request.json';assert req.is_file();overrides={ids[0]:{'request':str(req),'request_sha256':sha(req)}};audit=E/('UnityProjectFullCold_1713/outputs_r2/source_preparation.json' if a.label.endswith('_r2') or a.label=='原组件PS1' else 'UnityProjectFullCold_1713/outputs/source_preparation.json')
elif a.label.startswith('补列'):
 audit=D/'筛外182_视觉补列候选.json';overrides={r['id']:{'request':r['request'],'request_sha256':r['request_sha256']} for r in read(audit)['records'] if r['current_APK_compatible']};assert len(overrides)==40
 start=['补列一10','补列二10','补列三10','补列四10'].index(a.label)*10;ids=list(overrides)[start:start+10]
else:ids=list(overrides)[:10] if a.label=='回收请求10' else list(overrides)[10:]
out=E/('冲刺准备_'+a.label);scope={r['id']:r for r in read(E/'approved_scope.json')['records']}
for sid in ids:assert sha(Path(overrides[sid]['request']))==overrides[sid]['request_sha256']
if a.mode=='plan':
 assert not out.exists();out.mkdir();records=[]
 for sid in ids:
  row=scope[sid];old=row['approved_record'];cfg=read(Path(overrides[sid]['request']));records.append({'id':sid,'name':row['name'],'old_capture_request':overrides[sid]['request'],'old_capture_request_sha256':overrides[sid]['request_sha256'],'old_approved_record_source':row['manifest'],'old_record':old,'camera':old['camera'],'source_bundles':cfg['bundles'],'original_scripts':cfg.get('originalScripts',[]),'exact_accepted_PNG_metadata_binding':a.label.startswith('回收'),'request_from_approved_media_evidence':not a.label.startswith('回收')})
 p={'at':datetime.now().astimezone().isoformat(),'selected_ids':ids,'records':records,'stage':str(out),'request_binding_audit':str(audit),'request_binding_audit_sha256':sha(audit),'original_width_height_preserved':True,'source_shader_material_texture_changes':False,'native_bulk_submitted':False}
 (out/'plan.json').write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'ids':ids,'plan':str(out/'plan.json')},ensure_ascii=False));raise SystemExit()
plan=read(out/'plan.json');assert plan['selected_ids']==ids
missing_old=[r['id'] for r in plan['records'] if not Path(r['old_record']['original_frames']['path']).is_file()]
assert not missing_old or a.label.startswith('原组件样本1'), 'Missing original PNG blocks media staging; only explicit host probes can run without comparisons'
oldbytes=sum(Path(r['old_record']['original_frames']['path']).stat().st_size if Path(r['old_record']['original_frames']['path']).is_file() else 0 for r in plan['records']);budget=oldbytes*3+512*2**20;assert shutil.disk_usage(E).free>budget
if missing_old:(out/'probe_reference_status.json').write_text(json.dumps({'missing_old_PNG_ids':missing_old,'native_host_semantics_probe_only':True,'media_comparison_delivery_blocked_until_original_PNG_restored':True},ensure_ascii=False,indent=2),encoding='utf-8')
p=R/'lw_light_stage_samples_01a1f6a7.py';s=p.read_text(encoding='utf-8-sig')
s=s.replace("ids=['16166','16216','16054']","ids="+repr(ids)).replace("base=E/'native_inputs'","base=E/"+repr('冲刺准备_'+a.label+'/native_inputs')).replace("E/'sample_stage.json'","E/"+repr('冲刺准备_'+a.label+'/sample_stage.json')).replace("assert shutil.disk_usage('D:/').free>=5*2**30","assert shutil.disk_usage(E).free>"+str(budget))
anchor="request=evidence/'capture_request.json';assert request.is_file(),request";assert anchor in s;s=s.replace(anchor,"request=Path(overrides[sid]['request']);assert request.is_file() and sha(request)==overrides[sid]['request_sha256'],request")
apk=E/('UnityProjectFullCold_1713/outputs_r2/LwCityOriginal.apk' if a.label in ['原组件样本1_r2','原组件PS1'] else 'UnityProjectFullCold_1713/outputs/LwCityOriginal.apk' if a.label=='原组件样本1' else 'UnityProjectCold/outputs/LwCityOriginal.apk');previous=sys.argv;sys.argv=[str(p)]+(['--attach-apk',str(apk)] if a.mode=='attach' else [])
try:exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'exact_recovered_request_stage','overrides':overrides})
except SystemExit as ex:
 if ex.code not in [None,0]:raise
finally:sys.argv=previous
if a.mode=='attach':
 assert read(D/'状态.json')['LW_color_approval']['status']=='approved';reg=out/'jobs.json';assert not reg.exists();reg.write_text('{"jobs": {}}',encoding='utf-8');print(json.dumps({'ids':ids,'stage_sha256':sha(out/'sample_stage.json'),'disk_budget_bytes':budget},ensure_ascii=False))
