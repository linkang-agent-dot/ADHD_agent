"""Advance the current half-series registry after an accepted mixed-source batch.

Only cfg.half_new_ids leave the prior blocked set. Front-series additions in the
same site delivery never change the half-series denominator or accepted count.
"""
import argparse,copy,json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from core_appearance_scope import compliant,verified_motion
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def key_for(row):return row.get('key') or 'last_war-skin-'+str(row['id'])
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json')
    receipt=ART/(cfg['title']+'_线上交付_20261120.json');r=read(receipt)
    assert r['result']=='PASS' and r['gui']['complete']['passed']
    scope=read(e/'approved_scope.json');keys={'last_war-skin-'+i for i in cfg['half_new_ids']}
    assert keys and keys<set(scope['approved_keys']) and set(r['keys'])==set(scope['approved_keys'])
    registry=ART/'LW后半154_当前封面清单_20261120.json';reg=read(registry);oldpath=Path(reg['coverage_receipt']);old=read(oldpath)
    assert set(old['approved_keys'])=={v['key'] for v in reg['rows']}
    blocked={key_for(v) for v in old['blocked_records']};assert keys<=blocked and not keys&set(old['approved_keys'])
    inputs=e/'inputs';rs=inputs/('half_registry_before_'+sha(registry)+'.json');cs=inputs/('half_coverage_before_'+sha(oldpath)+'.json')
    rs.write_bytes(registry.read_bytes());cs.write_bytes(oldpath.read_bytes())
    rows={v['key']:v for v in reg['rows']};records={v['key']:v for v in read(ART/'八款游戏皮肤索引.json')['records']}
    packet=read(e/'attachment.json');actions={v['key']:v for v in packet['actions']}
    for key in keys:
        v=records[key];action=actions[key];proof=v['original_world_proof']
        assert compliant(v) and verified_motion(v) and proof['leader_approved']
        assert proof['source_manifest']['sha256']==scope['source_manifest_snapshot_SHA']
        assert v['preview_image']['sha256']==action['cover']['sha256']
        rows[key]={'key':key,'name':v['name'],'root':action['root'],'cover_sha256':action['cover']['sha256'],'source_manifest_sha256':scope['source_manifest_snapshot_SHA'],'quality_warning':action['quality_warning'],'approval_receipt':str(receipt),'approval_receipt_sha256':sha(receipt)}
    for key,v in rows.items():assert records[key]['preview_image']['sha256']==v['cover_sha256'] and records[key]['native_resource_key']==v['root']
    approved=sorted(rows);remaining=[v for v in old['blocked_records'] if key_for(v) not in keys]
    assert len(approved)+len(remaining)==old['source_universe'] and not set(approved)&{key_for(v) for v in remaining}
    n=len(approved);coverage=ART/('LW后半'+str(n)+'_当前覆盖_20261120.json');now=datetime.now().astimezone().isoformat()
    assert not coverage.exists(),'Do not replay registry advancement'
    reg.update(rows=list(rows.values()),accepted=n,blocked=len(remaining),coverage_receipt=str(coverage),coverage_updated_at=now,legacy_filename_note=f'Filename154 retained for writer compatibility; current rows{n}. Read coverage_receipt for current gaps.')
    reg['revision_receipts'].append({'path':str(receipt),'sha256':sha(receipt),'changed_cover_count':0,'new_appearances':len(keys)})
    write(registry,reg)
    out=copy.deepcopy(old)
    for field in ['only_five_overlay_keys_changed','both_existing_full_and_video_pairs_unchanged','historical_covers_added']:out.pop(field,None)
    out.update(at=now,accepted_configurations=n,accepted_appearances=n,excluded_blocked=len(remaining),approved_keys=approved,blocked_records=remaining,newly_accepted_keys=sorted(keys),changed_cover_keys=[],cleared_warning_keys=[],retained_warning_keys=[k for k,v in rows.items() if v['quality_warning']],prior_coverage_snapshot=str(cs),prior_coverage_snapshot_sha256=sha(cs),prior_registry_snapshot=str(rs),prior_registry_snapshot_sha256=sha(rs),current_cover_registry=str(registry),current_cover_registry_sha256=sha(registry),last_delivery=str(receipt),last_delivery_sha256=sha(receipt),last_site_receipt=str(receipt),last_site_receipt_sha256=sha(receipt),page_sha256=r['page_sha256'],resource_gif_appearance_totals=r['resource_gif_appearance_totals'],site_batch_keys=r['keys'],last_site_update_at=now)
    write(coverage,out)
    note=f'**LW后半当前{n}/{old["source_universe"]}，剩{len(remaining)}阻塞。** 本批后半新增'+ '、'.join(cfg['half_new_ids'])+f'；同批前半6款单列，不计入后半。16035/16218保留主体偏小·待重取景。当前覆盖见[{n}覆盖与缺口]({coverage.name})；旧158/14为历史。'
    doc=ART/(cfg['title']+'_交付与接管_20261120.md');doc.write_text(doc.read_text(encoding='utf-8')+'\n\n'+note+'\n原始报审manifest和旧覆盖快照不改写；当前封面登记沿用历史154文件名，后续写者读取coverage_receipt。\n',encoding='utf-8')
    for p in [ART/'原资源动态还原_接管.md',ROOT/'README.md',ROOT/'进度.md']:
        text=p.read_text(encoding='utf-8-sig');head,rest=text.split('\n',1);marker='lw-half'+str(n)+'-current';assert marker not in text
        body=note if p.parent==ART else note.replace(']('+coverage.name,'](美术资产/'+coverage.name)
        p.write_text(head+'\n\n<!-- '+marker+' -->\n'+body+'\n<!-- /'+marker+' -->\n'+rest,encoding='utf-8')
    print(json.dumps({'result':'PASS','accepted':n,'blocked':len(remaining),'half_new':len(keys),'front_new':len(scope['approved_keys'])-len(keys),'coverage':str(coverage)},ensure_ascii=False))
if __name__=='__main__':main()
