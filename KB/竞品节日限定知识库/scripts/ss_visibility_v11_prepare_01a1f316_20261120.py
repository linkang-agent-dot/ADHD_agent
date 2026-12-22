"""Audit next ten exact original AnimationEvents, then extend only the private host ID allowlist."""
import hashlib,json,re,shutil,sys
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';B=E/'批量303/前段Visibility_N201_1440';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
from ss_scope_guard_01a1f316_20261120 import validate_ids
ids=read(A/'认领_前段Visibility_N201_1440.json')['ids'];validate_ids(ids);assert len(ids)==10 and shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage('E:/').free>=1*2**30
frozen=read(E/'宿主源码/v10_冻结宿主.json')
for name,h in frozen['source_files'].items():assert sha(P/name)==h,('private host changed since V10 freeze',name)
graph=read(B/'原根与闭包/十根原对象引用闭包.json');assert set(ids)=={r['id'] for r in graph['records']} and all(r['all_original_PPtrs_resolved'] for r in graph['records']);assert max(r['seconds'] for r in read(B/'原区间计划.json')['records'])<=180
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
logical=read(B/'全部原逻辑源.json');bycab={n['name'].lower():r for r in logical['records'] for n in r['nodes'] if n['flags']&4};cache={};events=[]
for row in graph['records']:
 for clip in row['original_clips']:
  cab=clip['cab'].lower()
  if cab not in cache:cache[cab]=UnityPy.load(bycab[cab]['path'])
  obj=next(o for o in cache[cab].objects if str(o.assets_file.name).lower()==cab and str(o.path_id)==clip['path_id']);ev=obj.read_typetree().get('m_Events',[]);events.append({'id':row['id'],'clip':clip['name'],'event_count':len(ev),'events':ev})
(B/'原AnimationEvents构建前审计.json').write_text(json.dumps({'records':events,'all_empty':all(not r['events'] for r in events)},ensure_ascii=False,indent=2),encoding='utf-8');assert all(not r['events'] for r in events),('source events require original receivers',events)
D=P/'outputs/v11';assert not D.exists();p=P/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8');matches=list(re.finditer(r'new string\[\]\{(?:"292\d{5}",?)+\}\.Contains\(cfg.skinId\)',s));assert len(matches)==1
old=matches[0].group();prior=re.findall(r'292\d{5}',old);assert not set(prior)&set(ids);s=s.replace(old,'new string[]{'+','.join('"'+sid+'"' for sid in prior+ids)+'}.Contains(cfg.skinId)');p.write_text(s,encoding='utf-8')
p=P/'Assets/Editor/SsNativeBuild.cs';s=p.read_text(encoding='utf-8');assert s.count('outputs/v10/')==2 and s.count('bundleVersion="1.0"')==1 and s.count('bundleVersionCode=11')==1;s=s.replace('outputs/v10/','outputs/v11/').replace('SsOriginalCapture_v10.apk','SsOriginalCapture_v11.apk').replace('bundleVersion="1.0"','bundleVersion="1.1"').replace('bundleVersionCode=11','bundleVersionCode=12');p.write_text(s,encoding='utf-8')
D.mkdir();(D/'android-prepared.json').write_text(json.dumps({'runtime_version':'v11','scope_ids':ids,'asset_free':True,'ready':False}),encoding='utf-8');s=(E/'build_ss_host_v10.ps1').read_text(encoding='utf-8-sig').replace('outputs/v10','outputs/v11');s=s.replace("$ErrorActionPreference = 'Stop'","$ErrorActionPreference = 'Stop'\nif ((Get-PSDrive D).Free -lt 5GB) { throw 'D free space is below5GiB; no build started' }");(E/'build_ss_host_v11.ps1').write_text(s,encoding='utf-8-sig')
proof={'scope_ids':ids,'NightElement_exact_V10_bytes_unchanged':True,'NightElement_SHA256':sha(P/'Assets/NightElement.cs'),'host_capture_max_seconds':180,'only_host_change':'Add exact newly claimed IDs to private preview allowlist and increment application version; original Night lifecycle, max180s, resources, material/clock/edge gates unchanged.','source_files':{str(p.relative_to(P)):sha(p) for p in (P/'Assets').rglob('*') if p.is_file() and p.suffix in ('.cs','.asmdef','.xml')},'source_AnimationEvents_audit':str(B/'原AnimationEvents构建前审计.json'),'ready':False,'full_world_Night_equivalence':False};assert proof['NightElement_SHA256']==frozen['NightElement_source_unchanged'];(D/'semantic-source.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'launcher':str(E/'build_ss_host_v11.ps1'),'claimed_ids':ids,'original_AnimationEvents_all_empty':True,'NightElement_unchanged':True},ensure_ascii=False))
