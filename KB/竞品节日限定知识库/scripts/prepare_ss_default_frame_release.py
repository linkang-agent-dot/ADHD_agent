"""Freeze an explicit t=0 default-frame exception; snapshots use budgeted storage."""
import argparse,json,os,shutil,subprocess,sys
from pathlib import Path
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload
from gallery_build_headroom import requirements,E_ROOT,E_AUTHORITY
from verified_gallery_filter import A,S,C,T,read,write

def run(*args):
    p=subprocess.run(list(map(str,args)),capture_output=True,encoding='utf-8',errors='replace');assert p.returncode==0,p.stdout+p.stderr;print(p.stdout[-700:],flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);a=ap.parse_args()
    from attach_ss_approved_default_frame import SOURCE_SHA,LABEL
    assert sha(a.source)==SOURCE_SHA;title='SS霓虹梦园1564默认静图';e=A/('网页验收_'+title+'_20261121');assert not e.exists()
    data=load_gallery_payload(T);key='State_of_Survival-skin-29201564';assert not any(key in g['verified_ids'] for g in data['core_progress']);ss=next(g for g in data['core_progress'] if g['game']=='State of Survival' and g['category']=='city');policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0
    source=read(a.source)['records'][0];media=sum(source[f]['bytes'] for f in ['cover','original_native_full_png','mp4']);snapshots=(C/'native_appearance_overlays.json').stat().st_size+(A/'核心三类_has_dynamic_缓存扫描_20261119.json').stat().st_size
    budget=requirements(media,snapshots,'D');drive='D' if all(shutil.disk_usage(d+':/').free>n for d,n in budget.items()) else 'E';budget=requirements(media,snapshots,drive);assert all(shutil.disk_usage(d+':/').free>n for d,n in budget.items())
    parent=Path('D:/gamelab_cache/skin_gallery_storage_20261120') if drive=='D' else E_ROOT;parent.mkdir(parents=True,exist_ok=True);physical=parent/(title+'_验收');assert not physical.exists();physical.mkdir();[(physical/n).mkdir() for n in ['inputs','browser-temp','contacts']]
    run('cmd.exe','/d','/c','mklink','/J',e,physical);contact=A/'审查接触表/20261121'/title;run('cmd.exe','/d','/c','mklink','/J',contact,physical/'contacts');os.environ['TEMP']=os.environ['TMP']=str(physical/'browser-temp')
    authority='LEADER_DISPATCH 2026-11-21 04:30 leader linkang-25明确批准29201564霓虹梦园为合格A主城静图，仅原生t=0默认帧159×168，卡面“'+LABEL+'”，从施工中名单移出。原长区间诊断仍未通过，不把PNG计GIF，不改原manifest/ready或诊断qualified旗标。'
    cfg=dict(title=title,evidence_dir=str(e),game='State of Survival',key_prefix='State_of_Survival-skin-',ids=['29201564'],ss_keys=[key],source_manifests=[str(a.source)],replacement_ids=[],quality_warning_ids=[],excluded_ids=[],expected_A=sum(g['resource_gif_appearances'] for g in data['core_progress'] if g['category']=='city'),expected_D=12,expected_SS_verified=ss['verified_appearances']+1,expected_SS_verified_configurations=ss['verified_configurations']+1,expected_static_total=sum(g['verified_static_appearances'] for g in data['core_progress'])+1,expected_batches_since_full=1,full_regression=False,expected_remaining_pending=0,authority_text=authority,authority_label='LEADER_DISPATCH 2026-11-21 04:30 SS1564 default PNG',selection_note='精确单款默认静图获批，完整动态/世界环境未还原，低分辨原PNG保真；原诊断MP4仅详情参考。既有17条施工中不含1564，接库后分组待补减少1，其余不变。'+('沿11-20 22:43已授权私有E构建中间件放前后JSON快照，成品媒体仍D，旧E归档不动。' if drive=='E' else ''),attach_script='attach_ss_approved_default_frame.py',verifier_script='verify_ss_default_frame.py',close_script='close_lw_configured_batch.py',contact_name='../20261121/'+title+'/contact',marker='ss1564-default-frame-current-20261121',extra_acceptance_proofs=['verified-scope-local/verification.json','verified-scope-online/verification.json','abc-local/verification.json','abc-online/online-verification.json'],new_media_storage_drive='D',media_archive_mode='memory',new_E_intermediate_authority=E_AUTHORITY,upload_archive_path='D:/gamelab_cache/skin_gallery_storage_20261120/uploaded_archives/ss1564-default-frame-20261121.tar.gz')
    write(e/'source-plan.json',cfg);write(e/'construction_records_before.json',data['construction_records']);write(e/'inputs/queue-before.json',read(A/'网页接库_待接队列_20261119.json'))
    tool=Path('C:/ADHD_agent/KB/方法论/tools/gui_sop.py');run(sys.executable,'-X','utf8',tool,'begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',e/'gui-evidence.json','--name',title,'--view','default_card','--view','default_detail','--view','default_mobile','--view','default_counts','--view','default_login')
    run(sys.executable,'-X','utf8',S/'prepare_ss_manifest_union.py','--config',e/'source-plan.json')
    inspection=read(e/'inspection.json');inspection['targets']=list(dict.fromkeys(inspection['targets']+[str(S/n) for n in ['core_appearance_scope.py','attach_ss_approved_default_frame.py','verify_ss_default_frame.py','prepare_ss_default_frame_release.py','verify_abc_appearance_scope.py']]));write(e/'inspection.json',inspection)
    run(sys.executable,'-X','utf8',tool,'check','--manifest',e/'gui-evidence.json','--phase','inspect');run(sys.executable,'-X','utf8',S/'attach_ss_approved_default_frame.py','--evidence-dir',e)
    print(json.dumps({'result':'FROZEN_PREFLIGHT_PASS','evidence_dir':str(e),'snapshot_drive':drive,'new_GIF':0,'new_static':1},ensure_ascii=False))

if __name__=='__main__':main()
