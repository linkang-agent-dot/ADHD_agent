"""Defer known host/check conflicts before native work; replace with ready original-compatible IDs."""
import json,sys,shutil,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');D=R.parent/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356';OUT=E/'冲刺准备_第三10';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));stage=read(OUT/'sample_stage.json');assert not (OUT/'jobs.json').exists(),'Only modify our own unsubmitted preparation';blocked=[]
for row in stage['records']:
 reason=[];old=row['old_record'];cfg=read(Path(row['input'])/'requests'/(row['id']+'-cycle.json'))
 if '空材质槽' in old.get('gallery_warning',''):reason.append('原Mesh空材质槽已批按原样，但当前97ef宿主仍拒绝Mesh空槽；待V29兼容宿主，不补槽不改材质')
 if row['id']=='16027':reason.append('原V18帧149有已批原霓虹RGB255/0/255两点；当前编码门禁要求零点，待新版本逐像素复核，不涂点/不自动继承旧版资格')
 if reason:blocked.append({'id':row['id'],'reason':'；'.join(reason)})
assert len(blocked)==2 and {x['id'] for x in blocked}=={'16023','16027'}
p=R/'lw_light_sprint_next10_01a1f6a7.py';s=p.read_text(encoding='utf-8-sig');planpath=D/'第三10_换入2计划.json';s=s.replace("OUT=E/'冲刺准备_第一10'","OUT=E/'冲刺准备_第三10_换入2计划'").replace("samples={'16166','16216','16054'}","samples={'16166','16216','16054'}|{sid for ownplan in E.glob('冲刺准备_*/plan.json') for sid in read(ownplan)['selected_ids']}").replace('selected=plans[:10]','selected=plans[:2]').replace('assert len(selected)==10','assert len(selected)==2').replace("D/'下一10_离线兼容计划.json'","D/"+repr(planpath.name));s=s[:s.index("\ns=read(D/'状态.json');")];exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'isolated_replacement_selector'});extras=read(planpath)
p=R/'lw_light_stage_samples_01a1f6a7.py';s=p.read_text(encoding='utf-8-sig');s=s.replace("ids=['16166','16216','16054']","ids=read(Path("+repr(str(planpath))+"))['selected_ids']").replace("base=E/'native_inputs'","base=E/'冲刺准备_第三10/native_inputs'").replace("E/'sample_stage.json'","E/'冲刺准备_第三10/extension_stage.json'").replace("assert shutil.disk_usage('D:/').free>=5*2**30","assert shutil.disk_usage(E).free>512*2**20")
prior=sys.argv
try:
 sys.argv=[str(p)];exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'isolated_replacement_staging'})
 sys.argv=[str(p),'--attach-apk',str(E/'UnityProjectCold/outputs/LwCityOriginal.apk')]
 try:exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'isolated_replacement_attach'})
 except SystemExit as ex:
  if ex.code not in [None,0]:raise
finally:sys.argv=prior
oldbytes=(OUT/'sample_stage.json').read_bytes();(OUT/'sample_stage_原预备10_不运行.json').write_bytes(oldbytes);extension=read(OUT/'extension_stage.json');excluded={r['id'] for r in blocked};records=[r for r in stage['records'] if r['id'] not in excluded]+extension['records'];assert len(records)==10;stage.update(ids=[r['id'] for r in records],records=records,preflight_deferred=blocked,preflight_replaced_at=datetime.now().astimezone().isoformat());(OUT/'sample_stage.json').write_text(json.dumps(stage,ensure_ascii=False,indent=2),encoding='utf-8');originalplan=read(OUT/'plan.json');(OUT/'plan_原预备10_历史.json').write_bytes((OUT/'plan.json').read_bytes());originalplan.update(selected_ids=stage['ids'],records=[r for r in originalplan['records'] if r['id'] not in excluded]+extras['records'],preflight_deferred=blocked);(OUT/'plan.json').write_text(json.dumps(originalplan,ensure_ascii=False,indent=2),encoding='utf-8');(D/'计划_第三10_当前.json').write_text(json.dumps(originalplan,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'jobs.json').write_text('{"jobs":{}}',encoding='utf-8');print(json.dumps({'active_ids':stage['ids'],'deferred':blocked,'replacements':extras['selected_ids'],'original_prep_preserved':True},ensure_ascii=False))
