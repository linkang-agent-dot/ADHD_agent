"""Fetch verified own export, freeze ten review candidates and actual decoded/native contact sheets."""
import argparse,hashlib,json,shutil,subprocess
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--batch',choices=['001','002'],required=True);a=ap.parse_args()
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
entry=read(E/'encode_jobs.json')[a.batch];source=Path(entry['input']);job=entry['job']
def command(args,**kw):return subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw)
state=json.loads(command([AWM,'status',job,'--json']).stdout);assert state['state']=='passed',state
verify=json.loads(command([AWM,'verify',job,'--json'],cwd=source).stdout);assert verify['matches']
fetch=E/'导出作业'/job;fetch.mkdir(parents=True,exist_ok=True);(fetch/'status.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');(fetch/'verify.json').write_text(json.dumps(verify,ensure_ascii=False,indent=2),encoding='utf-8')
result=command([AWM,'fetch',job,'--to',str(fetch)]);(fetch/'fetch.log').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
m=read(fetch/'out/manifest.json');ids=read(source/'input.json')['ids'];assert len(m['records'])+len(m['blocked'])==10 and not m['blocked'],m['blocked'];assert set(r['id'] for r in m['records'])==set(ids)
dest=D/('报审_原prefab状态_批'+a.batch);assert not dest.exists();dest.mkdir();(dest/'逐款JSON').mkdir();records=[]
for row in m['records']:
    r=json.loads(json.dumps(row));sid=r['id'];assert r['native_night_asset_requests']==0 and r['max_foreground_edge_pixels']==0 and r['max_exact_magenta_pixels']==0 and r['max_motion_pixels']>0 and r['native_engine_time_max_error_s']<.015
    assert r['cover']['bytes']<=3*2**20 and r['cover']['duration_ms']<=6000
    for field in ('cover','detail','mp4','original_frames'):
        p=fetch/'out'/r[field]['path'];assert p.is_file() and sha(p)==r[field]['sha256'] and p.stat().st_size==r[field]['bytes'];r[field]['path']=str(p)
    r.update(native_job=entry['source_job'],encode_job=job,encode_input_sha256=sha(source/'input.json'),leader_verdict='pending',qualified=False,self_visual_review='pending',ready_for_gallery=False,has_dynamic=True,dynamic_verdict='有动态',dynamic_evidence='原根PS/Animator源审计与原生全区间像素变化均通过；不以单帧或拼图造动效。')
    (dest/'逐款JSON'/f'{sid}.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');records.append(r)
for name,label in [('native_contact.png','原生区间接触表.png'),('cover_decoded_contact.png','封面GIF实际解码接触表.png')]:shutil.copyfile(fetch/'out'/name,dest/label)
manifest={'at':datetime.now().astimezone().isoformat(),'ids':ids,'records':records,'candidate_count':10,'self_visual_review':'pending','qualified_count':0,'ready_for_gallery':False,'leader_verdict':'pending','native_job':entry['source_job'],'encode_job':job,'source_input_matches':True,'encode_input_matches':True,'source_contact':str(dest/'原生区间接触表.png'),'decoded_cover_contact':str(dest/'封面GIF实际解码接触表.png'),'device_receipt':str(fetch/'out/device_receipt.json'),'source_scope':'Original prefab state and restored type0 high-detail Visibility branches. No complete world day/night, low-quality branch, dynamic resource-map or hotfix equivalence claim.'}
(dest/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(dest/'README.md').write_text('# SS 原prefab状态预览十款候选\n\n精确ID：'+','.join(ids)+'。\n\n封面原速≤6s／3MiB；原区间MP4／GIF／原PNG留详情。尚未逐款目视，不计合格、不ready。原Night保留，受限恢复范围与尚未恢复的世界昼夜等边界见上级README及manifest。\n',encoding='utf-8')
print(json.dumps({'review':str(dest),'ids':ids,'manifest_sha256':sha(dest/'manifest.json'),'candidate_count':10,'qualified_count':0},ensure_ascii=False))
