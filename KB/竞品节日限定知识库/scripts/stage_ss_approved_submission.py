"""Stage an explicit SS dispatch using the established exact-ID union workflow."""
import argparse,json,subprocess,sys
from pathlib import Path
from gallery_media_volumes import read,write
S=Path(__file__).resolve().parent;A=S.parent/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--source',type=Path,required=True);ap.add_argument('--title',required=True);ap.add_argument('--ids',nargs='+',required=True);ap.add_argument('--small',nargs='*',default=[]);ap.add_argument('--default-night',nargs='*',default=[]);ap.add_argument('--authority',required=True);a=ap.parse_args();e=a.evidence_dir
    assert e.is_dir() and not (e/'approved_scope.json').exists();rows={r['id']:r for r in read(a.source)['records']};assert len(a.ids)==len(set(a.ids)) and set(a.ids)<=set(rows)
    overlay=read(C/'native_appearance_overlays.json');assert all(not overlay.get(rows[i]['key'],{}).get('original_world_proof',{}).get('leader_approved') for i in a.ids)
    matrix=read(A/'核心四类_进度矩阵_20261120.json')['matrix'];current_A=sum(r['resource_gif_appearances'] for r in matrix if r['category']=='city');policy=read(A/'网页接库_批验收节奏_20261119.json')
    cfg=dict(title=a.title,evidence_dir=str(e),source_manifests=[str(a.source)],ids=a.ids,replacement_ids=[],quality_warning_ids=a.small,authority_label=a.authority,authority_text=a.authority+'\n精确批准ID：'+','.join(a.ids)+'；小主体：'+','.join(a.small)+'。保留源manifest、输入、宿主历史资格旗标与逐款限制；未批准的其他条目不接。',selection_note='Exact approved SS submission only; preserve original body/Shader/animation evidence, native-input qualification and bounded Night preview scope. No new render or world-environment equivalence claim.',expected_A=current_A+len(a.ids),expected_batches_since_full=policy['published_batches_since_full_regression']+1,full_regression=False,contact_name=a.title+'_首中帧',marker=a.title+'-current',upload_archive_path='D:/gamelab_cache/skin_gallery_storage_20261120/uploaded_archives/ss-approved-'+a.title+'-root.tar.gz',key_prefix='State_of_Survival-skin-',game='State of Survival',attach_adapter='ss_native',extra_acceptance_proofs=['verified-scope-local/verification.json','verified-scope-online/verification.json'],bounded_night_visibility_ids=a.default_night,display_note_by_id={i:'日间默认形态·夜间灯效未还原' for i in a.default_night})
    assert set(a.default_night)<=set(a.ids) and set(a.small)<=set(a.ids)
    write(e/'source-plan.json',cfg)
    tool='C:/ADHD_agent/KB/方法论/tools/gui_sop.py';subprocess.run([sys.executable,'-X','utf8',tool,'begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',str(e/'gui-evidence.json'),'--name',a.title+'精确批准接库','--view','half_covers','--view','half_mobile','--view','verified_default','--view','verified_login'],check=True)
    subprocess.run([sys.executable,'-X','utf8',str(S/'prepare_ss_manifest_union.py'),'--config',str(e/'source-plan.json')],check=True)
    for i in a.default_night:
        row=rows[i];ni=read(Path(row['source_native_input'])/'input.json');sr=next(v for v in read(ni['original_script_closure'])['records'] if str(v['id'])==i)
        print(json.dumps(dict(id=i,script_classes=sorted({str((v['namespace'],v['class'],v['assembly'])) for v in sr['original_scripts']})),ensure_ascii=False))
    print(json.dumps(dict(result='STAGED',approved=len(a.ids),expected_A=cfg['expected_A'],expected_batch=cfg['expected_batches_since_full'])))
if __name__=='__main__':main()
