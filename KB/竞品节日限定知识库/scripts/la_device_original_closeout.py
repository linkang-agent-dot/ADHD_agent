import hashlib,json,subprocess
from datetime import datetime,timezone
from pathlib import Path
kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示\原客户端续取证');cache=Path(r'D:\gamelab_cache\la_device_presentation_20261117\original_continue')
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe';job='20261117-160702-bb326a'
submission=json.loads((cache/(job+'_submission.json')).read_text(encoding='utf-8'))
verify=json.loads(subprocess.check_output([awm,'verify',job,'--json'],cwd=submission['source'],text=True,encoding='utf-8'));assert verify['matches'] is True
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(d for d in devices if d['serial']=='5a6cd7d3');assert device['status']=='ready' and not device.get('job')
unique=[]
for folder in (cache/'results').iterdir():
    p=folder/'out'/folder.name/'screen.png'
    if p.is_file():unique.append({'job':folder.name,'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
report={'at_utc':datetime.now(timezone.utc).isoformat(),'device':device,'retained_package':'com.phs.global','version':'1.0.108/code108','guest_progress_retained':True,'normal_free_progress':'Treated mayor and two ordinary patients; built first and second wards; last observed task build third ward (cost40 copper; holding44).','clinic_star_visible':False,'church_level_visible':False,'main_hud_avatar_visible':False,'target_skin_client_previews_obtained':0,'last_observed_job':'20261117-160639-325220','unseen_next_screen_job':job,'unseen_job_action_passed':True,'input_verify':verify,'blocked_reason':'D drive full, fetch failed writing duplicated historical out PNG; no more action after unseen screen.','unique_original_screens':unique,'duplicate_plan':str(kb/'重复回收缓存_保留删除清单.json'),'deletion_performed':False,'game_log_collected':False,'recording_started':False,'purchases_login_gm_save_edits':False,'next_step':'After authorized space recovery, first fetch or screenshot current screen without input, then continue original guest. New short tasks use unique output tag only.'}
receipt=kb/'设备归还receipt.json';receipt.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(str(receipt))
subprocess.run(['python','-X','utf8',str(Path(__file__).with_name('la_device_original_lease.py')),'--release','--receipt',str(receipt)],check=True)
