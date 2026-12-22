"""Evaluate native observed motion without manufacturing an animated deliverable."""
import hashlib,json
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
J=E/'原生作业/20261120-043253-cc067e';D=A/'原Shader动态核查2_1235';assert not D.exists();D.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
receipt=read(J/'out/receipt.json');status=read(J/'job_status.json');verify=read(J/'source_verify.json')
assert status['state']=='passed' and verify['matches'] and receipt['uninstall']=='Success' and not receipt['viewer_present_after']
records=[];sheet=Image.new('RGB',(5*280,2*310),(85,97,111));draw=ImageDraw.Draw(sheet)
for row,sid in enumerate(['29201164','29201165']):
 p=J/'out'/sid/'cycle';probe=read(p/'probe.json');frames=sorted((p/'frames').glob('frame_*.png'))
 assert probe['phase']=='done' and not probe['error'] and not probe['missingScripts'] and len(frames)==probe['frames']==180
 assert probe['particles']==probe['animators']==0 and not probe['loadErrors']
 first=Image.open(frames[0]).convert('RGB');hashes=set();different=0;maximum_difference_pixels=0
 for frame in frames:
  im=Image.open(frame).convert('RGB');assert im.size==(768,768);hashes.add(hashlib.sha256(im.tobytes()).hexdigest())
  diff=ImageChops.difference(first,im);n=sum(any(pixel) for pixel in diff.getdata());different+=bool(n);maximum_difference_pixels=max(maximum_difference_pixels,n)
 for col,index in enumerate([0,45,90,135,179]):
  im=Image.open(frames[index]).convert('RGB');im.thumbnail((280,280));sheet.paste(im,(col*280,row*310+28));draw.text((col*280+5,row*310+5),sid+'  '+str(index)+'/180',fill='white')
 rec={'id':sid,'source_job':status['id'],'native_input_matches':True,'seconds':15,'fps':12,'frames':180,'distinct_RGB_frames':len(hashes),'frames_different_from_first':different,'maximum_pixels_different_from_first':maximum_difference_pixels,'particles':0,'animators':0,'missingScripts':0,'loaded_original_bundles':probe['loaded'],'probe':str(p/'probe.json'),'probe_sha256':sha(p/'probe.json'),'native_frames':str(p/'frames'),'ready':False,'qualified_count':0,'observation':'Pending source/native interpretation; see RGB counts. No dynamic qualification or whole-client static claim.'}
 records.append(rec);(D/(sid+'.json')).write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf-8')
contact=D/'原生五点接触表.png';sheet.save(contact)
report={'at':datetime.now().astimezone().isoformat(),'ids':[r['id'] for r in records],'records':records,'source_audit':str(E/'来源证据/Shader待核2_1236/原材质与Shader.json'),'full_original_PPtr_closure':str(E/'批量303/Shader动态待核2/批001/十根原对象引用闭包.json'),'official_DLC_download_receipt':str(E/'下载输入/ss_shader2_1228/out/download_manifest.json'),'source_job':status['id'],'tool_uninstalled':True,'device_return_receipt':str(J/'out/receipt.json'),'source_pixels_modified':False,'GIF_count':0,'qualified_count':0,'contact_sheet':str(contact),'scope':'15-second original-source neutral native preview only; not original full-client world environment, not proof of all possible runtime effects.'}
out=D/'manifest.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'manifest':str(out),'SHA256':sha(out),'records':records},ensure_ascii=False))
