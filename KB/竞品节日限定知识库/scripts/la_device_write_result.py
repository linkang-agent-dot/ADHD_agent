"""Write an honest handoff for the verified installation stage, not skin completion."""
import hashlib,json
from pathlib import Path
from PIL import Image
P=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示')
def main():
    job=json.loads((P/'installation_job.json').read_text(encoding='utf-8-sig'))
    verify=json.loads((P/'installation_verify.json').read_text(encoding='utf-8-sig'))
    identity=json.loads((P/'apk_identity_108.json').read_text(encoding='utf-8'))
    downloads=json.loads((P/'apk108/download_manifest.json').read_text(encoding='utf-8'))
    inventory=json.loads((P/'device_after_session.json').read_text(encoding='utf-8-sig'))
    device=next(d for d in inventory if d['serial']=='5a6cd7d3')
    assert job['state']=='passed' and job['exitCode']==0 and verify['matches'] is True
    assert identity['package']=='com.phs.global' and identity['versionCode']==108
    assert device['status']=='ready' and not device.get('job')
    images=[]
    for name,role in [('after_google_cancel.png','startup version and loading; no appearance proof'),('tutorial_step6.png','mandatory introduction guide; no appearance proof'),('after_intro_2116.png','next hospital introduction; no appearance proof')]:
        path=P/name
        with Image.open(path) as im:size=im.size;im.verify()
        images.append({'path':str(path),'role':role,'size':size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    result={'stage':'original_108_splits_installed_and_launched','target_showcases_complete':0,'in_game_presentation_accepted':False,
        'package':identity['package'],'versionName':identity['versionName'],'versionCode':identity['versionCode'],
        'startup_display_version':'1.0.789','startup_display_app_version':'1.0.108.108',
        'apk_files':downloads['files'],'job':job['id'],'job_state':job['state'],'input_matches':verify['matches'],'source_fingerprint':verify['jobFingerprint'],
        'device':{'serial':'5a6cd7d3','model':'OnePlus CPH2551','status_after_task':device['status'],'job_after_task':device.get('job'),'new_la_application_retained':True,'recording_started':False},
        'targets':[{'skinId':i,'name':n,'preview_obtained':False,'reason':'Only mandatory new-install introduction reached; actual skin preview not entered'} for i,n in [('1005','诡奇小屋'),('1002','黑鸦堡垒'),('1013','幻想之城'),('1017','惊魂号')]],
        'preview_entry_gate':{'CastleSkin_function_id':183,'AuraSkin_function_id':184,'building_id':1001,'minimum_level_skin_aura':3,'Appearance_function_id':210,'minimum_level_appearance':4,'additional_gate':'UnlockSystemManager.HasPlayedUnlockSystem(idType)','condition_type':20103,'condition_type_name':'BuildingLevelToTargetLevel'},
        'images':images,
        'limits':['No target-skin GIF/recording obtained. Tutorial screenshots are not cosmetic previews.','Root apk/base.apk is 1.0.104 and must not be treated as the 1.0.108 split set.','Remote out directory retained old inventory outputs: only files explicitly written by the installation script and unique live screenshot names are fresh installation evidence.','Google Play sign-in was cancelled; existing Google account was not selected. No purchases or other application data changes were made.','No Unity Editor job was submitted by this device task.']}
    KB.mkdir(parents=True,exist_ok=True);(KB/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'stage':result['stage'],'accepted_showcases':0,'job':job['id'],'input_matches':True,'device_status':device['status'],'bytes':sum(f['size'] for f in downloads['files'])},ensure_ascii=False))
if __name__=='__main__':main()
