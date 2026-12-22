"""Reconcile a completed default-frame admission without modifying its formal receipt."""
import argparse,json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload
from verified_gallery_filter import A,C,T,read,write
from close_lw_configured_batch import prepend
from attach_ss_approved_default_frame import LABEL,SOURCE_SHA

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');path=A/(cfg['title']+'_线上交付_20261120.json');r=read(path);packet=read(e/'attachment.json');key=packet['keys'][0]
    assert r['result']=='PASS' and r['gui']['finish']['passed'] and r['gui']['complete']['passed'] and r['page_sha256']==sha(T)
    assert r['new_verified_static_appearances']==1 and r['production_new_assets']==0 and r['new_A_B_C']==[0,0,0]
    before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');assert {k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}=={key}
    old={v['key']:v for v in read(e/'dynamic_audit_before.json')['records']};new={v['key']:v for v in read(A/'核心三类_has_dynamic_缓存扫描_20261119.json')['records']};assert {k for k in old if old[k]!=new[k]}=={key}
    assert all(sha(p)==h for p,h in packet['source_SHA'].items());proof=after[key]['original_world_proof'];assert proof['source_manifest']['sha256']==SOURCE_SHA and proof['original_submission_record']['ready_for_gallery'] is False and proof['original_submission_record']['source_diagnostic_record_remains_unqualified']
    data=load_gallery_payload(T);assert data['construction_records']==read(e/'construction_records_before.json');assert key not in {v['key'] for v in data['construction_records']}
    ss=next(g for g in data['core_progress'] if g['game']=='State of Survival' and g['category']=='city');assert ss['verified_appearances']==cfg['expected_SS_verified'] and ss['verified_configurations']==cfg['expected_SS_verified_configurations'];assert ss['verified_static_appearances']==19
    result={'result':'PASS','formal_receipt':str(path),'formal_receipt_sha256':sha(path),'formal_receipt_unmodified':True,'new_A_static':1,'new_A_GIF':0,'SS_appearances':ss['verified_appearances'],'SS_qualified_configurations':ss['verified_configurations'],'SS_source_configurations':ss['source_configurations'],'SS_pending_configurations':ss['eligible_source_configurations']-ss['verified_configurations'],'SS_static':19,'construction_records_unchanged':True,'construction_total':len(data['construction_records']),'new_production_assets':0,'root_AWM_jobs':0,'root_renders':0,'root_deletes':0,'snapshot_storage':read(e/'snapshot-storage-relocation.json') if (e/'snapshot-storage-relocation.json').exists() else None}
    write(e/'source-publication-integrity.json',result)
    note=f'**默认静图收口（{datetime.now():%m-%d %H:%M}）：** 29201564霓虹梦园仅原生t=0默认PNG获批，159×168原尺寸，卡面/详情“{LABEL}”；原has_dynamic是保留，原诊断长区间未通过且MP4仅详情证据。新增A静图1、GIF0；SS{ss["verified_appearances"]}外观/{ss["verified_configurations"]}合格配置/{ss["source_configurations"]}来源，分组待补{result["SS_pending_configurations"]}，原17条施工中保持。原source/ready及诊断旗标不改。local/online、ABC、既有增量、复制/下载/390px/登录/默认已验筛选与GUI PASS。[实际回执]({path.name}) · [来源收口]({e.name}/source-publication-integrity.json)。'
    for p in [A/'原资源动态还原_接管.md',A/'State of Survival_原资源接库_接管_20261120.md']:prepend(p,cfg['marker']+'-static-source-handback',note)
    with (A/(cfg['title']+'_交付与接管_20261120.md')).open('a',encoding='utf-8') as f:
        f.write('\n\n'+note+'\n\n复用链：prepare_ss_default_frame_release → attach_ss_approved_default_frame → build_reviewed_gallery_batch → run_default_stills_lighting_acceptance → finish_ss_default_frame_release。原单69dc与派生union分别核SHA，批准PNG按原帧ZIP帧0字节和裁切可见像素核对；approved_native_default_frame_v1绑定批准PNG SHA，保持has_dynamic是，绝不把t=0静图说成观测全程静止。其他动态主城未批准时仍要求GIF，B/C/D不扩范围。快照因预算改用已授权E私有构建根，D预检原地保留；只重指本窗新KB junction，未删除原文件/搬动旧归档，成品媒体仍D。\n')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':main()
