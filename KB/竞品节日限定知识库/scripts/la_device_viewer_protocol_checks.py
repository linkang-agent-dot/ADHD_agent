"""Offline regression checks for stale completion rejection; no AWM or adb calls."""
import argparse,importlib.util,json,os,subprocess,sys
from pathlib import Path
P=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
SOURCE=P/'viewer_prepared_source';sys.path.insert(0,str(SOURCE))
from viewer_runner import completion_state,Session
from manifest_parser import parse_manifest
checks=[
 ('no_run_id',None,{'run_id':'old','done':True,'ok':True},'pending'),
 ('stale_completion','new',{'run_id':'old','done':True,'ok':True},'pending'),
 ('not_finished','new',{'run_id':'new','done':False,'ok':True},'pending'),
 ('integer_is_not_done_bool','new',{'run_id':'new','done':1,'ok':True},'pending'),
 ('matching_success','new',{'run_id':'new','done':True,'ok':True},'passed'),
 ('matching_failure','new',{'run_id':'new','done':True,'ok':False},'failed'),
 ('missing_ok','new',{'run_id':'new','done':True},'invalid'),
 ('string_ok_is_not_bool','new',{'run_id':'new','done':True,'ok':'true'},'invalid')]
for name,run_id,completion,expected in checks:assert completion_state(completion,run_id)==expected,name
base=parse_manifest(P/'apk108/base.apk');abi=parse_manifest(P/'apk108/split_config.arm64_v8a.apk')
assert base['package']=='com.phs.global' and base['versionCode']==108 and base['launcher_activities']==['com.games37.sdk.AtlasPluginDemoActivity']
assert abi['native_abis']==['arm64-v8a']
guard=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('la_device_stage_viewer.py')),'--apk',str(P/'apk108/base.apk')],capture_output=True,encoding='utf-8',errors='replace')
assert guard.returncode==2 and 'Refusing package com.phs.global' in guard.stderr
test_dir=P/'viewer_offline_guard_check';test_dir.mkdir(exist_ok=True);old_cwd=Path.cwd();old_serial=os.environ.pop('ANDROID_SERIAL',None);old_job=os.environ.pop('AWM_JOB_ID',None);calls=[]
try:
 os.chdir(test_dir)
 session=Session(argparse.Namespace(apk=Path('not_provided.apk'),identity=Path('not_provided.json'),mode='probe',request=None,timeout=10))
 def forbidden_adb(*args,**kwargs):calls.append(args);raise AssertionError('No adb call is permitted in this offline scope guard check')
 session.call=forbidden_adb
 assert session.run()==1 and not calls and session.report['executed'] is False
finally:
 os.chdir(old_cwd)
 if old_serial is not None:os.environ['ANDROID_SERIAL']=old_serial
 if old_job is not None:os.environ['AWM_JOB_ID']=old_job
out={'verification_type':'offline_protocol_and_actual_APK_parser_checks','checks':[c[0] for c in checks]+['original_LA_APK_rejected_before_staging','missing_AWM_serial_prevents_all_adb_including_finally'],'actual_APK_parser':'Existing LA108 base/ARM64 split parsed; this is NOT a prepared viewer APK','device_or_awm_task_run':False,'result':'PASS'}
(P/'viewer_preparation_checks.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out))
