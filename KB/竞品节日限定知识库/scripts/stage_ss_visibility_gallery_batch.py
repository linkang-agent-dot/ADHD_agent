"""Stage the explicitly approved original-prefab Visibility20 gallery batch."""
import json,subprocess,sys
from pathlib import Path
S=Path(__file__).resolve().parent;A=S.parent/'美术资产'
def main():
    e=A/'网页验收_SS原prefab状态20_20261120';assert e.is_dir()
    b=A/'交付暂存/A主城_20261119/SS_01a1f6a7'
    ids='29200821 29200822 29200823 29200824 29200858 29200859 29200875 29200879 29200689 29200420 29200860 29200861 29200869 29200870 29200687 29200421 29200422 29200209 29200210 29201159'.split()
    warnings='29200824 29200879 29200689 29200861 29201159'.split()
    manifests=[str(b/n/'manifest.json') for n in ['报审_原prefab状态_首10','报审_原prefab状态_第二10']]
    rows=[r for p in manifests for r in json.loads(Path(p).read_text(encoding='utf-8-sig'))['records']]
    assert {r['id'] for r in rows}==set(ids)
    assert {r['id'] for r in rows if '主体偏小·待重取景' in r['warnings']}==set(warnings)
    cfg=dict(title='SS原prefab状态20',evidence_dir=str(e),source_manifests=manifests,ids=ids,
        replacement_ids=[],quality_warning_ids=warnings,authority_label='LEADER_DISPATCH 2026-11-20 13:47 original-prefab SS exact20 ONLY',
        authority_text='leader linkang-25 2026-11-20 13:47看过两张封面接触表，明确批准首10与第二10，共精确20个ID：'+','.join(ids)+'。小主体提示按manifest保留'+','.join(warnings)+'。原prefab启用状态、受限Visibility预览口径保留，不扩及世界昼夜/低配/热更等价，不修改源候选qualified/ready/host_variant批准字段。',
        selection_note='Exact20 approved original-prefab-state captures. Preserve five SMALL SUBJECT warnings. Limited original high-detail Visibility lifecycle only; no full world day/night, low-quality or patch equivalence asserted. Original frozen manifests, input flags, APK/runtime and capture metadata retained. No new rendering or source changes.',
        expected_A=418,expected_batches_since_full=1,full_regression=False,contact_name='SS原prefab状态20_首中帧',marker='ss-original-prefab20-current',
        upload_archive_path='E:/KB_归档/竞品图库_已上传tar_20261120/ss-prefab20-volume-root-20261120.tar.gz',key_prefix='State_of_Survival-skin-',game='State of Survival',attach_adapter='ss_native',ss_source_variant='original_prefab_visibility',
        visibility_source_base='E:/CompetitorRender/SS_01a1f6a7_20261120',
        extra_acceptance_proofs=['verified-scope-local/verification.json','verified-scope-online/verification.json'],
        display_note_by_id={i:'原prefab启用状态预览·世界昼夜/低配表现未验证' for i in ids})
    p=e/'source-plan.json';p.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
    tool=Path('C:/ADHD_agent/KB/方法论/tools/gui_sop.py')
    subprocess.run([sys.executable,'-X','utf8',str(tool),'begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',str(e/'gui-evidence.json'),'--name','SS原prefab状态20精确批准接库','--view','half_covers','--view','half_mobile','--view','verified_default','--view','construction_partial','--view','verified_login'],check=True)
    subprocess.run([sys.executable,'-X','utf8',str(S/'prepare_ss_manifest_union.py'),'--config',str(p)],check=True)
    ip=e/'inspection.json';d=json.loads(ip.read_text(encoding='utf-8'))
    d['targets'] += [str(S/'attach_ss_visibility_batch.py')]
    ip.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'result':'STAGED','evidence_dir':str(e),'ids':ids,'warnings':warnings}))
if __name__=='__main__':main()
