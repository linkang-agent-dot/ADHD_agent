"""Text-only closure status; approved, alias and static records remain unchanged."""
import json,os,subprocess,sys
from pathlib import Path
from datetime import datetime
from gallery_external_media import sha
from gallery_test_support import load_gallery_payload
from construction_status_reviews import REGISTRY
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';S=R/'scripts';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');STORE=Path('D:/gamelab_cache/skin_gallery_storage_20261120')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def run(*args):
 r=subprocess.run(list(map(str,args)),capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;print(r.stdout[-650:],flush=True)
def main():
 title='SS施工中收口追加3';physical=STORE/(title+'_验收');e=A/('网页验收_'+title+'_20261121');assert not physical.exists() and not e.exists();physical.mkdir();[(physical/n).mkdir() for n in ['inputs','browser-temp']];run('cmd.exe','/d','/c','mklink','/J',e,physical);os.environ['TEMP']=os.environ['TMP']=str(physical/'browser-temp')
 src=Path('D:/CompetitorRender/SSCity_01a1f316_20261120/收口_施工中3_0300/施工中3_夜班映射.json');assert sha(src)=='f76b74252f86870c50d4e88b3c01d451886de9e68d8e04b202df7019a884c376';raw=read(src);assert raw['ids']==['29201248','29201659','29201474'];snap=e/'inputs/mapping.json';snap.write_bytes(src.read_bytes());assert sha(snap)==sha(src)
 old=load_gallery_payload(C/'demo/index.html')['construction_records'];assert len(old)==12;write(e/'old-construction-records.json',old);write(e/'registry-before.json',read(REGISTRY));registry=read(REGISTRY);refs=registry.get('mappings') or [registry['mapping']];assert not any(v['sha256']==sha(src) for v in refs)
 reference=dict(path=str(snap),sha256=sha(src),original_path=str(src),format='closed_workline_reason_v1',display_reason_overrides={'29201474':'主体不可见'});registry['mappings']=[*refs,reference];write(e/'registry-proposed.json',registry)
 policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==1 and datetime.now().astimezone()<datetime.fromisoformat(policy['next_full_web_regression_due_at']);cfg=dict(title=title,marker='ss-closed-workline-add3-20261121',construction_groups=True,expected_construction_count=15,expected_construction_keys=[v['key'] for v in old]+[v['key'] for v in raw['records']],new_construction_ids=raw['ids'],full_regression=False,expected_A=537,source_thread_id='01a1f316-d2da-7420-be35-e7b1cfa90582');write(e/'interface-batch.json',cfg);write(e/'batch.json',dict(expected_A=537,contact_name=title,verifier_script='verify_construction_status.py'))
 authority=e/'inputs/leader_dispatch.md';authority.write_text('用户转交source thread01a1f316：leader03:00已裁定本线结束。仅显示施工中+短原因；1248/1659主体像素糊，重取景未取得合格替代版；1474主体不可见。不挂退回封面/参考图，不计合格；其他已批/静图16/149别名不动，不再渲染。应用后回传实际显示及线上验收回执。\n',encoding='utf-8')
 run(sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',e/'gui-evidence.json','--name',title,'--view','construction_items_desktop','--view','construction_items_mobile','--view','construction_status_download')
 run(sys.executable,'-X','utf8',S/'construction_status_batch.py','--evidence-dir',e,'--phase','inspect');inspection=read(e/'inspection.json');inspection['references']+=[str(authority),str(src)];inspection['targets']+=[str(authority),str(S/'prepare_closed_workline_construction.py')];write(e/'inspection.json',inspection);run(sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',e/'gui-evidence.json','--phase','inspect')
 write(REGISTRY,registry);run(sys.executable,'-X','utf8',S/'construction_status_batch.py','--evidence-dir',e,'--phase','build');print('CONSTRUCTION_BUILT',e)
if __name__=='__main__':main()
