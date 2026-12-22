"""Verify exact original shared files plus live old services, then release own reservation."""
from pathlib import Path
import json,sys,subprocess,os,datetime,concurrent.futures,psutil
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project')
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from x3_gm import send_cmds
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
verified=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/x3_controlled_integration.py','verify','--repo',str(M),'--out',str(P)],capture_output=True,env=env);(D/'共享文件最终还原校验.log').write_bytes(verified.stdout+verified.stderr);assert verified.returncode==0
editor=json.loads((D/'共享Editor还原_脱敏验收.json').read_text(encoding='utf-8'));assert editor['messageVersion']==2654 and all(editor['preferenceMatches'].values()) and all(editor['bootMatches'].values()) and not editor['play'] and not editor['sceneDirty']
live=[]
for p in psutil.process_iter(['pid','name','exe','cmdline']):
 try:
  x=p.info
  if x['exe'] and Path(x['exe']).is_relative_to(M/'server') and any((x['name'] or '').startswith(n) for n in ['CenterServer','GameServer','MapServer']):live.append(x)
 except(psutil.NoSuchProcess,psutil.AccessDenied):pass
assert len(live)==3
def query(port):
 reply=send_cmds(['!dump GameCommon.VersionControl.MESSAGE_VERSION'],wait=8,port=port);assert '2654' in reply,reply;return {'console_port':port,'protocol':2654,'response':reply}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:services=list(pool.map(query,[23065,26080,26081]))
now=datetime.datetime.now().astimezone().isoformat();base=json.loads((P/'baseline.json').read_text(encoding='utf-8'))
receipt={'at':now,'shared_repo':str(M),'exact_source_resource_config_and_original_dirty_files_restored':True,'porcelain_count':base['status_count'],'HEAD':base['head'],'staged_delta_empty_and_original_index_cache_preserved':True,'raw_index_metadata_refreshed_readonly_audited':True,'original_raw_index_byte_identity_not_claimed':True,'index_refresh_history':base.get('index_metadata_refreshes',[]),'editor':editor,'local_services':services,'local_processes':[{'pid':p['pid'],'name':p['name'],'cmdline':p['cmdline']} for p in live],'own_five_QA_activities_removed_before_shutdown':json.loads((D/'QA活动撤场_客户端读回.json').read_text(encoding='utf-8')),'client_original_sources_recompiled_no_DLL_swap':True,'server_original_bin_and_runtime_hotfix_restored':True,'new_ignored_build_byproducts_not_deleted':True,'restored_transaction':str(P/'restored.json')}
path=D/'共享环境交回_最终回执.json';path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
profile=json.loads((D/'runtime_profile.json').read_text(encoding='utf-8'));owner=Path(profile['owner_file']);o=json.loads(owner.read_text(encoding='utf-8-sig'));assert o['current_owner']==profile['session']
o.update(at=now,state='released_after_slot_v5_qa',current_owner='',recording=False,live_written=False,handoff_to='leader',last_observation=editor,slot_v5_release_receipt=str(path),slot_v5_pending=['leader验收录屏与最终文件；分支仍有待提交merge，未推未合','BP原始积分等级显示待适配；正式到期回收与跨服结算未做运行验收'])
owner.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8');print('Shared Unity/3080 restored and own reservation released:',path,flush=True)
