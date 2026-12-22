"""Accept an explicit peer release before read-only source audit; never alter original assets."""
import argparse, hashlib, json, sys
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
A=ROOT/'美术资产/交付暂存/A主城_20261119'
OUT=A/'SS_01a1f6a7'
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['claim','audit']);a=ap.parse_args()
release=A/'SS_后半_01a1f32a/让渡Night20给01a1f6a7_1107.json'
r=read(release);ids=r['ids'];assert r['new_owner']=='01a1f6a7' and len(set(ids))==20 and r['never_recorded_and_not_in_any_registered_native_job']
if a.mode=='claim':
    scope=read(A/'SS_后半_01a1f32a/范围与进度.json')
    byid={v['id']:v for v in scope['records']}
    assert all(byid[s].get('delegated_to')=='01a1f6a7' and not byid[s].get('native_job') for s in ids)
    shared=A/'SS_01a1f316/分工_SS_20261120.md';old=shared.read_text(encoding='utf-8')
    marker='<!-- CLAIM_01a1f6a7_NIGHT20 -->'
    assert marker not in old
    note=marker+'\n# 认领确认：01a1f6a7 接 Night20\n\n精确 ID：'+','.join(ids)+'。\n\n依据下方 01a1f32a 11:06 释放回执，认领尚未录制、无在途的 20 根；先核原 Night 语义和原 DLC 依赖，再决定可录范围。交付 SS_01a1f6a7，现未启动原生任务。其他窗口不再生产这 20 根。\n\n---\n\n'
    assert shared.read_text(encoding='utf-8')==old
    shared.write_text(note+old,encoding='utf-8')
    write(OUT/'范围与进度.json',{'at':datetime.now().astimezone().isoformat(),'owner':'01a1f6a7','ids':ids,'count':20,'release':str(release),'release_sha256':sha(release),'native_jobs':[],'qualified_count':0,'ready':False,'records':[{'id':v['id'],'name':v['name'],'resource_key':v['resource_key'],'source_path':v['source_path'],'source_sha256':v['source_sha256'],'state':'source_audit_pending','qualified':False,'ready':False} for v in r['records']]})
    print(json.dumps({'claimed_ids':ids,'shared_claim_written':True},ensure_ascii=False));sys.exit()
claim=read(OUT/'范围与进度.json');assert set(ids)<=set(claim['ids'])
lib=Path('D:/gamelab_cache/tools/python-libs');assert lib.is_dir();sys.path.insert(0,str(lib));import UnityPy
rows=[]
for row in r['records']:
    p=Path(row['source_path']);assert p.is_file() and sha(p)==row['source_sha256']
    env=UnityPy.load(str(p));objects={o.path_id:o for o in env.objects}
    scripts=[]
    for attached in row['original_attached_scripts']:
        obj=objects[int(attached['path_id'])]
        scripts.append({'identity':attached,'original_tree':obj.read_typetree()})
    rows.append({'id':row['id'],'name':row['name'],'resource_key':row['resource_key'],'source_path':str(p),'sha256':sha(p),'original_index_member_CRC_verified':row['original_member_CRC_verified'],'component_counts':row['component_counts'],'scripts':scripts})
    print('AUDIT',row['id'],len(scripts),flush=True)
write(E/'来源证据/Night20_原序列化字段.json',{'at':datetime.now().astimezone().isoformat(),'source_assets_mutated':False,'release_sha256':sha(release),'records':rows})
print('DONE',str(E/'来源证据/Night20_原序列化字段.json'))
