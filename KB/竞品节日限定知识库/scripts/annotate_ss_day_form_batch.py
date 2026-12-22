"""Append an explicitly requested card note to the approved Visibility20, metadata only."""
import argparse,copy,json,re,subprocess,sys
from pathlib import Path
from gallery_external_media import sha,MediaStore,checked_media_path
from gallery_media_volumes import read,write
S=Path(__file__).resolve().parent;A=S.parent/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117')
OLD=A/'网页验收_SS原prefab状态20_20261120';NOTE='日间默认形态·夜间灯效未还原'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--phase',choices=['stage','apply','repair-routes'],required=True);a=ap.parse_args();e=a.evidence_dir
    if a.phase=='repair-routes':
        manifest=read(C/'demo/media-manifest.json')
        for path in [C/'demo/index.html',C/'八款游戏_皮肤资源.html']:
            text=path.read_text(encoding='utf-8');data=json.loads(re.search(r'id="resource-data">(.*?)</script>',text,re.S).group(1))
            (e/('before-route-fix-'+path.name)).write_bytes(path.read_bytes())
            data['media_delivery'].update(routes=manifest['volume_routes'],volumes=manifest['volumes'])
            encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')
            path.write_text(re.sub(r'(id="resource-data">).*?(</script>)',lambda m:m[1]+encoded+m[2],text,count=1,flags=re.S),encoding='utf-8',newline='')
        write(e/'routing-repair.json',dict(result='PASS',all_manifest_volume_routes_in_page=True,media_manifest_sha256=sha(C/'demo/media-manifest.json'),page_sha256=sha(C/'demo/index.html'),new_media=0));print('PASS existing manifest routes projected into both pages');return
    if a.phase=='stage':
        cfg=read(OLD/'source-plan.json');old_receipt=read(A/'SS原prefab状态20_线上交付_20261120.json');assert old_receipt['result']=='PASS'
        overlay=read(C/'native_appearance_overlays.json');keys=old_receipt['keys'];assert set(keys)=={'State_of_Survival-skin-'+i for i in cfg['ids']}
        notes={i:overlay['State_of_Survival-skin-'+i]['preview_image']['display_note']+' · '+NOTE for i in cfg['ids']}
        cfg.update(title='SS日间默认形态20',evidence_dir=str(e),authority_label='LEADER_DISPATCH 2026-11-20 13:50 SS approved20 day-form card note ONLY',
            authority_text='leader linkang-25补充：刚批准的20款原prefab默认日间形态，夜间灯光元素未还原；照接，卡面统一加注「'+NOTE+'」，其余标签不变。精确ID沿用本批已验20：'+','.join(cfg['ids']),
            selection_note='Card-note-only amendment of the approved20; preserve all existing labels, media, source proof, counts and nonlisted keys.',expected_batches_since_full=2,
            contact_name='SS日间默认形态20_首中帧',marker='ss-day-form20-current',upload_archive_path='E:/KB_归档/竞品图库_已上传tar_20261120/ss-dayform20-volume-root-20261120.tar.gz',
            attach_adapter='card_annotation',mode='annotation',annotation_only=True,display_note_by_id=notes,extra_acceptance_proofs=['verified-scope-local/verification.json','verified-scope-online/verification.json'])
        cfg.pop('ss_source_variant',None);write(e/'source-plan.json',cfg)
        tool='C:/ADHD_agent/KB/方法论/tools/gui_sop.py';subprocess.run([sys.executable,'-X','utf8',tool,'begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',str(e/'gui-evidence.json'),'--name','SS20日间默认形态卡面注释','--view','half_covers','--view','half_mobile','--view','verified_default','--view','verified_login'],check=True)
        subprocess.run([sys.executable,'-X','utf8',str(S/'prepare_ss_manifest_union.py'),'--config',str(e/'source-plan.json')],check=True)
        p=e/'inspection.json';d=read(p);d['targets'].append(str(Path(__file__).resolve()));write(p,d)
        print('STAGED exact approved20 annotation');return
    cfg=read(e/'batch.json');keys={'State_of_Survival-skin-'+i for i in cfg['ids']};repair=(e/'attachment.json').exists();assert not (e/'index-upload-response.json').exists()
    op=C/'native_appearance_overlays.json';ip=A/'八款游戏皮肤索引.json';raw_o=op.read_bytes();raw_i=ip.read_bytes();overlay=json.loads(raw_o);catalog=json.loads(raw_i)
    manifest=read(C/'demo/media-manifest.json')
    if not (e/'inputs/media-manifest-before.json').exists():write(e/'inputs/media-manifest-before.json',manifest)
    before_o=copy.deepcopy(overlay);before_i=copy.deepcopy(catalog);index={r['key']:r for r in catalog['records']}
    packet=copy.deepcopy(read(OLD/'attachment.json'));assert set(packet['keys'])==keys
    for key in keys:
        note=cfg['display_note_by_id'][key.rsplit('-',1)[-1]]
        assert (NOTE in overlay[key]['preview_image']['display_note'])==repair
        overlay[key]['preview_image']['display_note']=note;index[key]['preview_image']['display_note']=note
        for image in [overlay[key]['preview_image'],index[key]['preview_image']]:
            assert NOTE not in image['description'];image['description']+=' · '+NOTE
    assert {k for k in overlay if overlay[k]!=before_o[k]}==keys
    assert {r['key'] for r in catalog['records'] if r!=next(x for x in before_i['records'] if x['key']==r['key'])}==keys
    page=C/'demo/index.html';source=C/'八款游戏_皮肤资源.html';data=json.loads(re.search(r'id="resource-data">(.*?)</script>',page.read_text(encoding='utf-8'),re.S).group(1));old_progress=copy.deepcopy(data['core_progress'])
    store=MediaStore();store.rows={r['sha256']:copy.deepcopy(r) for r in manifest['files']}
    for stub in data['records']:
        if stub['id'] not in keys:continue
        for kind in ['card','detail']:
            old=checked_media_path(page.parent,stub[kind+'_data_url']);assert sha(old)==stub[kind+'_data_sha256'];record=read(old);image=record['record']['image'];prior=copy.deepcopy(record)
            image['display_note']=cfg['display_note_by_id'][stub['id'].rsplit('-',1)[-1]]
            if kind=='detail':image['description']+=' · '+NOTE
            expected=copy.deepcopy(prior);expected['record']['image']['display_note']=image['display_note']
            if kind=='detail':expected['record']['image']['description']+=' · '+NOTE
            assert record==expected
            new=store.metadata(kind+'_'+stub['id'],record);stub[kind+'_data_url']=new['url'];stub[kind+'_data_sha256']=new['sha256']
    export=store.metadata('source_index',dict(schema='gallery_source_index_v2',updated_at=data['updated_at'],records=data['records'],core_progress=data['core_progress']));data['metadata_delivery']['index_download']=export
    after_manifest=store.write_manifest();assert data['core_progress']==old_progress
    data['media_delivery'].update(routes=after_manifest['volume_routes'],volumes=after_manifest['volumes'])
    assert {r['sha256']:r for r in manifest['files'] if r['mime']!='application/json'}=={r['sha256']:r for r in after_manifest['files'] if r['mime']!='application/json'}
    encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')
    assert op.read_bytes()==raw_o and ip.read_bytes()==raw_i
    (e/('overlay_cardnote_only_before_repair.json' if repair else 'overlay_before.json')).write_bytes(raw_o);(e/('catalog_cardnote_only_before_repair.json' if repair else 'catalog_before.json')).write_bytes(raw_i)
    for path in [page,source]:
        text=path.read_text(encoding='utf-8');(e/(('cardnote-only-before-' if repair else 'before-')+path.name)).write_bytes(path.read_bytes());path.write_text(re.sub(r'(id="resource-data">).*?(</script>)',lambda m:m[1]+encoded+m[2],text,count=1,flags=re.S),encoding='utf-8',newline='')
    write(op,overlay);write(ip,catalog);packet.update(new_A_B_C=[0,0,0],annotation_only=True,immutable_manifest=str(e/'approved_scope.json'))
    for action in packet['actions']:action['display_note']=cfg['display_note_by_id'][action['key'].rsplit('-',1)[-1]]
    write(e/'attachment.json',packet);write(e/'build-steps.json',dict(result='PASS',phase='metadata-only annotation',new_binary_media=0,changed_keys=sorted(keys),counts_unchanged=True))
    write(e/'annotation-integrity.json',dict(result='PASS',keys=sorted(keys),label=NOTE,changed_fields=['preview_image.display_note','preview_image.description','card/detail record.image.display_note','detail record.image.description'],media_unchanged=True,core_progress_unchanged=True,source_manifest_unchanged=True))
    print('PASS metadata-only annotation20; media and counts unchanged')
if __name__=='__main__':main()
