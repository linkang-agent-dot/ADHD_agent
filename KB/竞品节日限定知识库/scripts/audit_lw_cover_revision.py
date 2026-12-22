"""Maintain current cover state after an approved replacement; initial154 audit stays immutable."""
import argparse,copy,json
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from core_appearance_scope import compliant
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
def read(p):assert p.is_file(),p;return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def update_current_block(path,marker,body):
    text=path.read_text(encoding='utf-8-sig');start='<!-- '+marker+' -->';end='<!-- /'+marker+' -->';block=start+'\n'+body+'\n'+end
    if start in text:
        assert text.count(start)==text.count(end)==1
        first,rest=text.split(start,1);_,last=rest.split(end,1);text=first+block+last
    else:
        heading,rest=text.split('\n',1);text=heading+'\n\n'+block+'\n'+rest
    path.write_text(text,encoding='utf-8')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');assert cfg['mode']=='cover_replacement';receipt=A/(cfg['title']+'_线上交付_20261120.json');r=read(receipt);assert r['result']=='PASS' and r['gui']['complete']['passed'] and r['new_A_B_C']==[0,0,0]
    baseline_path=A/'LW后半154_总收口_20261120.json';baseline=read(baseline_path);registry_path=A/'LW后半154_当前封面清单_20261120.json'
    registry=read(registry_path) if registry_path.exists() else {'rows':copy.deepcopy(baseline['verified_rows']),'revision_receipts':[],'baseline_total_receipt':str(baseline_path),'baseline_total_sha256':sha(baseline_path)}
    if registry_path.exists():(e/'inputs'/('previous_cover_registry_'+sha(registry_path)+'.json')).write_bytes(registry_path.read_bytes())
    before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');packet=read(e/'attachment.json');actions={v['key']:v for v in packet['actions']};records={v['key']:v for v in read(A/'八款游戏皮肤索引.json')['records']};current={v['key']:v for v in registry['rows']};assert len(current)==154 and set(actions).issubset(current)
    variants=[]
    for key,action in actions.items():
        old=before[key];new=after[key];prior=old['additional_preview_media'];assert new['additional_preview_media'][:len(prior)]==prior and len(new['additional_preview_media'])==len(prior)+1
        assert new['original_world_proof']==old['original_world_proof'] and new['native_resource_key']==old['native_resource_key']
        assert new['additional_preview_media'][-1]['sha256']==old['preview_image']['sha256']
        proof=new['cover_replacement_proof'];assert proof['retained_full_sha256']==action['detail']['sha256'] and proof['retained_video_sha256']==action['video']['sha256']
        assert current[key]['cover_sha256']==old['preview_image']['sha256']
        current[key].update(prior_cover_sha256=old['preview_image']['sha256'],cover_sha256=action['cover']['sha256'],cover_replacement_receipt=str(receipt),cover_replacement_source=proof)
        if not action['same_render_as_retained_full']:variants.append(key)
    for key,entry in current.items():
        row=records[key];assert compliant(row) and row['preview_image']['sha256']==entry['cover_sha256'] and row['native_resource_key']==entry['root']
    assert all(not compliant(records['last_war-skin-'+v['id']]) for v in baseline['blocked_records'])
    assert sha(C/'demo/index.html')==r['page_sha256']
    cumulative_revised=[k for k,v in current.items() if v.get('cover_replacement_source')];all_variants=[k for k in cumulative_revised if current[k]['cover_replacement_source']['same_render_as_retained_full'] is False]
    registry.update(result='PASS',at=datetime.now().astimezone().isoformat(),rows=list(current.values()),accepted=154,blocked=18,source_universe=172,current_page_sha256=r['page_sha256'],current_page_bytes=(C/'demo/index.html').stat().st_size,resource_gif_appearance_totals=r['resource_gif_appearance_totals'],last_cover_revision_receipt=str(receipt),last_changed_cover_keys=list(actions),retained_original_full_video_pairs=len(actions),retained_historical_covers=len(actions),cumulative_revised_cover_keys=cumulative_revised,cover_source_differs_from_retained_full=all_variants,last_different_source_render_keys=variants,incremental_proofs=r['proofs'],gui=r['gui'],gui_views=r['gui_views'])
    registry.update(last_site_receipt=str(receipt),last_site_receipt_sha256=sha(receipt),last_site_update_at=registry['at'])
    registry['revision_receipts'].append({'path':str(receipt),'sha256':sha(receipt),'changed_cover_count':len(actions),'new_appearances':0});write(registry_path,registry)
    n=len(actions);variant_ids='、'.join(k.rsplit('-',1)[-1] for k in variants) or '无';warning_ids='、'.join(cfg.get('quality_warning_ids',[])) or '无新增'
    doc=A/(cfg['title']+'_交付与接管_20261120.md');text=doc.read_text(encoding='utf-8');text+=f'\n封面专项复核：全部{n}款既有fullGIF/MP4条目及字节不变；各加1条原封面历史。与既有长版来自不同渲染的本批ID：{variant_ids}，来源在网页说明及cover_replacement_proof分别保留；未把新清单不同长版接入。待重取景标签：{warning_ids}，没有宣称问题已解决。\n\n154原总回执保留历史；当前封面以[154当前封面清单](LW后半154_当前封面清单_20261120.json)为准。后续换封面用replace_lw_approved_covers.py及audit_lw_cover_revision.py，不重跑写初始历史的audit_lw_half_final154.py。后半154/172与18阻塞计数不变。\n';doc.write_text(text,encoding='utf-8')
    for p,prefix in [(A/'原资源动态还原_接管.md',''),(R/'README.md','美术资产/'),(R/'进度.md','美术资产/')]:
        update_current_block(p,'lw-current-cover-registry',f'**当前封面版本：** 最新{cfg["title"]}共{n}款已换，累计{len(cumulative_revised)}款有独立封面更新；旧封面留历史，全部既有全长GIF/MP4保持。本批待重取景标签{warning_ids}保留；不同渲染来源分别记录。覆盖仍后半154/172、18阻塞不接，新增外观0。换封面时全站资源GIF A{r["resource_gif_appearance_totals"]["city"]}/B{r["resource_gif_appearance_totals"]["march_skin"]}/C{r["resource_gif_appearance_totals"]["march_fx"]}，最新总数见顶部当前批状态。[154当前封面清单]({prefix}{registry_path.name}) · [本批验收与接管]({prefix}{doc.name})，原总回执留历史。')
    p=A/'LW后半154_总收口与接管_20261120.md';text=p.read_text(encoding='utf-8');text+=f'\n后续封面更新：{cfg["authority_label"]}，本次{n}款，累计{len(cumulative_revised)}款；既有全长/视频不变，警告保留。当前封面以[154当前封面清单](LW后半154_当前封面清单_20261120.json)为准，154/172及18阻塞计数不变。\n';p.write_text(text,encoding='utf-8')
    print(json.dumps({'result':'PASS','replaced':len(actions),'accepted':154,'blocked':18,'new_appearances':0,'different_source_render_keys':variants,'registry':str(registry_path)},ensure_ascii=False))
if __name__=='__main__':main()
