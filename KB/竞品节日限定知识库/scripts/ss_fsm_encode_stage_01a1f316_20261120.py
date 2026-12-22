"""Opt-in exact original-controller FSM validation in a new immutable encoding input."""
import argparse,json,hashlib,subprocess,sys,shutil
from pathlib import Path
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');A=R.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--source-input',required=True);ap.add_argument('--source-job',required=True);ap.add_argument('--revision',required=True);ap.add_argument('--ids',required=True);ap.add_argument('--controller-index',type=Path);a=ap.parse_args();ids=a.ids.split(',');assert set(ids)<=set(read(A/'本窗当前_范围与进度.json')['ids'])
subprocess.run([sys.executable,'-X','utf8',str(R/'ss_bulk_encode_stage_01a1f316_20261120.py'),'--source-input',a.source_input,'--source-job',a.source_job,'--revision',a.revision,'--python39'],check=True)
D=E/'导出输入'/a.revision;b=read(D/'batch.json');b['runs']=[r for r in b['runs'] if r['id'] in ids];assert [r['id'] for r in b['runs']]==ids;(D/'batch.json').write_text(json.dumps(b,ensure_ascii=False,indent=2),encoding='utf-8');m=read(D/'metadata.json');(D/'metadata.json').write_text(json.dumps({sid:m[sid] for sid in ids},ensure_ascii=False,indent=2),encoding='utf-8')
P=D/'source-controller-proof';P.mkdir();index=read(a.controller_index or E/'时钟分析/原控制器/index.json')
for sid in ids:
 entries=next((r['entries'] for r in index if r['id']==sid),[])
 if not entries:continue
 for entry in entries:
  source=Path(entry['tree']);assert sha(source)==entry['tree_sha256'];target=P/source.name;shutil.copyfile(source,target);entry['tree']=target.relative_to(D).as_posix()
 (P/(sid+'.json')).write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copyfile(R/'ss_original_fsm_clock_01a1f316_20261120.py',D/'ss_original_fsm_clock_01a1f316_20261120.py');p=D/'encode.py';code=p.read_text(encoding='utf-8-sig');anchor='from original_gif_codec import encode_original_gif';assert anchor in code;code=code.replace(anchor,anchor+'\nfrom ss_original_fsm_clock_01a1f316_20261120 import verify_original_fsm')
old="   if state['enabled'] and state['speed']>0 and state['length']>0:assert delta>=min(1,(len(times)-2)/cfg['fps']/state['length'])-.02,('Original Animator clock incomplete',state['path'],delta)";assert old in code
new="""   if state['enabled'] and state['speed']>0 and state['length']>0:
    pf=Path('source-controller-proof')/(sid+'.json')
    if pf.exists():animator_clocks[-1]['original_FSM_evidence']=verify_original_fsm(times,state,cfg,read(pf))
    else:assert delta>=min(1,(len(times)-2)/cfg['fps']/state['length'])-.02,('Original Animator clock incomplete',state['path'],delta)"""
code=code.replace(old,new);compile(code,str(p),'exec');p.write_text(code,encoding='utf-8');print(json.dumps({'input':str(D),'ids':ids,'all_original_pixels_timing_material_source_gates_retained':True},ensure_ascii=False))
