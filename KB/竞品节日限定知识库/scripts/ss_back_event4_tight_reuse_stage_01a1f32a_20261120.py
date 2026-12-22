"""Re-encode four tight covers; copy prior full GIF/MP4/PNG ZIP byte-identically."""
import os,json,hashlib,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=E/'导出输入/ss_back_encode_own_event4_r11_pc39';out=E/'导出输入/ss_back_encode_own_event4_tight6';assert not out.exists();shutil.copytree(source,out,copy_function=os.link)
ids=['29201038','29201247','29201455','29201658'];proofs={sid:read(E/'封面选窗诊断'/sid/'20261120-084912-888537.json') for sid in ids};assert all(p['best']['start_native_frame']==0 and p['linear_display_gain']>1.3 for p in proofs.values())
(out/'original_tight_window_proofs.json').write_text(json.dumps(proofs,ensure_ascii=False,indent=2),encoding='utf-8')
p=out/'original_gif_codec.py';temp=p.with_suffix('.py.new');shutil.copyfile(E/'导出输入/ss_back_encode_own_zero1363_palettefixed/original_gif_codec.py',temp);os.replace(temp,p)
p=out/'encode.py';s=p.read_text(encoding='utf-8');old="detail=relative(encode_original_gif(dest/'detail.gif',cropped,cfg['fps'],durations_seconds=durations))";assert s.count(old)==1
s=s.replace(old,"prior=Path('prior/out');pr=read(prior/sid/'record.json');assert pr['id']==sid and pr['capture_request_sha256']==sha(Path('requests')/(sid+'-cycle.json')) and pr['original_native_probe_sha256']==sha(folder/'probe.json') and pr['frames']==len(times) and tuple(pr['crop_union_all_native_frames'])==crop\n  detail=dict(pr['detail']);shutil.copyfile(prior/detail['path'],dest/'detail.gif');assert sha(dest/'detail.gif')==detail['sha256'];detail['path']=(dest/'detail.gif').relative_to(out).as_posix()")
old="start=max(choices,key=lambda s:sum(areas[s:s+count]))";assert s.count(old)==1;s=s.replace(old,"start=min(choices,key=lambda s:max(max(b[2] for b in boxes[s:s+count])-min(b[0] for b in boxes[s:s+count]),max(b[3] for b in boxes[s:s+count])-min(b[1] for b in boxes[s:s+count])))")
lines=s.splitlines();v=[i for i,l in enumerate(lines) if l.startswith("  video=dest/'detail.mp4';")];assert len(v)==1;lines[v[0]]="  video=dest/'detail.mp4';shutil.copyfile(prior/pr['mp4']['path'],video);assert sha(video)==pr['mp4']['sha256']"
start=next(i for i,l in enumerate(lines) if l=="  archive_path=dest/'native_frames.zip'");end=next(i for i,l in enumerate(lines) if l.startswith("  for filename in ('probe.json'"));lines[start:end]=["  archive_path=dest/'native_frames.zip';shutil.copyfile(prior/pr['original_frames']['path'],archive_path);assert sha(archive_path)==pr['original_frames']['sha256']"]
s='\n'.join(lines)+'\n';old="(dest/'record.json').write_text";assert s.count(old)==1
new="""cp=read(Path('original_tight_window_proofs.json'))[sid];assert cp['native_job']==read(Path('source_job.json'))['job'] and start==cp['best']['start_native_frame'] and sha(folder/'frames.jsonl')==cp['frames_jsonl_sha256'] and sha(folder/'probe.json')==cp['probe_sha256']
  record.update(original_cover_refit=cp,cover_selection='Tightest full original foreground6s window; no pixel erased or speed changed',cover_refit_proof_sha256=sha(Path('original_tight_window_proofs.json')),full_details_reused_byte_identically={'source_encode_job':'20261120-090634-58ccce','detail_sha256':pr['detail']['sha256'],'mp4_sha256':pr['mp4']['sha256'],'original_frames_sha256':pr['original_frames']['sha256']})
  record['display_note']+='；封面原0–6秒全前景紧窗，详情沿用原完整区间字节'
  (dest/'record.json').write_text"""
s=s.replace(old,new);compile(s,str(p),'exec');temp=p.with_suffix('.py.new');temp.write_text(s,encoding='utf-8');os.replace(temp,p)
t=D/'后处理接管_原批own_event4_tight6.json';assert not t.exists();t.write_text(json.dumps(dict(original_batch='own_event4_tight6',native_job='20261120-084912-888537',native_input=str(E/'原生输入/ss_back_event4_r11'),ids=ids,postprocessing_owner='01a1f32a',policy='Tight original0–6s covers. All prior full GIF/MP4/PNG ZIP copied with SHA checks, not reencoded or recaptured. Source receiver/fallback provenance unchanged; actual new GIF review required.'),ensure_ascii=False,indent=2),encoding='utf-8');print(out)
