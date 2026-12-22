"""Apply the exact 08:12 three-ID approval; preserve original null slots and raw diagnostic evidence."""
import hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path
root=Path(__file__).resolve().parent.parent;stage=root/'美术资产/交付暂存/A主城_20261119'
dispatch=Path('C:/ADHD_agent/CodexDispatch/delivered/01a1f32a-4bea-7b42-981d-5548556a8442__1120-081237__queued1120-0812.md')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
message=dispatch.read_text(encoding='utf-8-sig');assert 'leader linkang-25' in message and '放行 3 个' in message and '三份 manifest 置 ready=true' in message
ids={sid for group in re.findall(r'\*\*([0-9]{5}(?:、[0-9]{5})*)\*\*',message) for sid in group.split('、')};assert ids=={'10022','16023','16028'}
label='原资源存在空材质槽·按原样展示';assert label in message and '原资源空材质槽按原样展示合规' in message
mapping={'10022':'LastWar_第十三批1配置1外观_0757','16023':'LastWar原空槽诊断_QQ2_0808','16028':'LastWar原空槽诊断_RR2_0808'}
now=datetime.now().astimezone().isoformat();completed=[]
for sid,name in mapping.items():
    dest=stage/name;p=dest/'manifest.json';m=read(p);assert m['configuration_count']==1 and {r['id'] for r in m['records']}=={sid}
    receipt=dest/'leader验收_0812.json';assert not receipt.exists(),'Do not retimestamp an already applied receipt'
    app=m['appearances'][0]
    for key in ['cover','detail','mp4','original_frames']:assert sha(Path(app[key]['path']))==app[key]['sha256']
    assert app['max_foreground_edge_pixels']==app['max_exact_magenta_pixels']==0
    record=read(dest/'逐款JSON'/(sid+'.json'));assert record['cover']['sha256']==app['cover']['sha256']
    frozen_media={key:app[key]['sha256'] for key in ['cover','detail','mp4','original_frames']}
    value={'authority':'leader11-20 08:12','at':now,'source':str(dispatch),'dispatch_sha256':sha(dispatch),'message':message,'approved_id':sid,'all_explicit_approved_ids':sorted(ids),'approved_media_sha256':frozen_media,'exact_source_null_exception':sid in ['16023','16028'],'scope':'Exact current approved media and exact IDs only; raw slots, native states, source classes and original evidence remain unchanged.'}
    write(receipt,value)
    docs=[(p,m)]
    if sid=='10022':
        assert m['source_manifests'] and m['records'][0]['qualified']
        for source_manifest in m['source_manifests']:
            source=Path(source_manifest);doc=read(source);assert {r['id'] for r in doc['records']}=={sid} and doc['records'][0]['cover']['sha256']==frozen_media['cover'];docs.append((source,doc))
    else:
        assert app['source_unassigned_material_diagnostic_only'] and not app['qualified']
        diagnostic=read(dest/'诊断视觉核验.json');assert diagnostic['kind']=='diagnostic_only_not_qualified'
        runtime=diagnostic['frozen_runtime'];assert sha(Path(runtime['path']))==runtime['sha256']
        new_review={'at':now,'id':sid,'source_job':m['source_job'],'manual_review':diagnostic['manual_review']+'；leader08:12已明确原空槽按原样展示合规，原媒体和空槽保持。','prior_diagnostic_review':str(dest/'诊断视觉核验.json'),'source_resolution_receipt':str(receipt),'media_checks':frozen_media,'qualified':True,'leader_verdict':'通过：leader11-20 08:12','ready_for_gallery':True,'first_qualification_after_G5_resolution':True}
        write(dest/'视觉核验.json',new_review)
    for path,doc in docs:
        backup=path.with_name('manifest_0812放行前.json');assert not backup.exists();shutil.copyfile(path,backup)
        for row in doc['records']+doc['appearances']:
            assert row['id']==sid
            row.update(qualified=True,leader_verdict='通过：leader11-20 08:12',leader_acceptance_receipt=str(receipt),ready_for_gallery=True)
            if sid in ['16023','16028']:
                row.update(original_source_null_diagnostic_capture=True,source_unassigned_material_diagnostic_only=False,source_unassigned_material_as_is_approved=True,source_as_is_label=label,card_display_note=label,detail_display_note=label,gallery_warning=label,self_visual_review=new_review['manual_review'])
                row['cover_label']=row['cover_label'].replace('原空槽诊断·未合格；','')+'；'+label
                row['gap']=label+'；原槽/组件全程保留，未补材质、未隐藏对象；原URP全场景/后处理未重建，中性原通道预览；leader08:12通过。'
            elif 'gap' in row:row['gap']=row['gap'].replace('待leader审查。','leader08:12已通过。')
        for row in doc['records']:write(path.parent/'逐款JSON'/(sid+'.json'),row)
        doc.update(self_review='pass',leader_verdict='通过',ready_for_gallery=True);write(path,doc)
    completed.append({'id':sid,'manifest':str(p),'ready_for_gallery':read(p)['ready_for_gallery']})
print(json.dumps({'approved':completed,'original_null_slot_label':label,'raw_media_bytes_changed':False},ensure_ascii=False))
