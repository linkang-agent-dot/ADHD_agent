"""Audit a precisely forwarded SS batch against already-published media, without republishing.

Only bounded scalar summaries go to stdout. Detailed IDs, hashes and HTTP proofs stay in
the explicitly supplied evidence directory. Old ready/approval files are never changed.
"""
import argparse,hashlib,json,re,shutil,sys,urllib.parse,urllib.request
from datetime import datetime
from pathlib import Path
from gallery_external_media import checked_media_path

R=Path(__file__).resolve().parent.parent;A=R/'美术资产'
T=Path('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')
SITE='https://demo.tap4fun.com/gamelab-skin-library_c201/'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def payload(s):return json.loads(re.search(r'id="resource-data">(.*?)</script>',s,re.S).group(1))
def remote_hash(url,expected):
 with urllib.request.urlopen(urllib.parse.urljoin(SITE,url),timeout=40) as f:
  status=f.status;size=0;h=hashlib.sha256()
  for b in iter(lambda:f.read(256*1024),b''):size+=len(b);h.update(b)
 digest=h.hexdigest();assert status==200 and digest==expected,(url,status,digest,expected)
 return {'url':urllib.parse.urljoin(SITE,url),'http_status':status,'bytes':size,'sha256':digest}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--ids',required=True);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--output-dir',type=Path,required=True);ap.add_argument('--small-subject-id',action='append',default=[]);a=ap.parse_args()
 ids=a.ids.split(',');assert len(ids)==len(set(ids)) and all(re.fullmatch(r'\d+',x) for x in ids)
 assert a.manifest.is_file() and a.receipt.is_file();assert a.output_dir.resolve().drive.upper()=='D:'
 a.output_dir.mkdir(parents=True,exist_ok=True);assert not (a.output_dir/'audit-result.json').exists()
 local=payload(T.read_text(encoding='utf-8'));before_sha=sha(T)
 with urllib.request.urlopen(SITE,timeout=40) as f:status=f.status;remote=payload(f.read().decode('utf-8'))
 assert status==200 and remote==local,'Online and local baseline differ; review before any write'
 m=read(a.manifest);assert isinstance(m,dict) and isinstance(m['records'],list)
 assert set(m['ids'])==set(ids) and len(m['records'])==len(ids)
 media=read(T.parent/'media-manifest.json');files={r['sha256']:r for r in media['files']}
 ss=next(r for r in local['core_progress'] if r['game']=='State of Survival' and r['category']=='city');qualified=set(ss['verified_ids']);rows=[]
 for sid in ids:
  key='State_of_Survival-skin-'+sid;source=next(r for r in m['records'] if r['id']==sid)
  stub=next(r for r in local['records'] if r['id']==key);assert key in qualified,(sid,'not currently qualified')
  detail_path=checked_media_path(T.parent,stub['detail_data_url']);assert sha(detail_path)==stub['detail_data_sha256']
  record=read(detail_path)['record'];proof=record['original_world_proof'];assert proof['leader_approved']
  assert record['image']['ref']==stub['image']['ref']==source['cover']['sha256'],(sid,'cover version differs')
  additional={x['sha256'] for x in record['additional_preview_media']}
  assert source['detail']['sha256'] in additional and source['mp4']['sha256'] in additional,(sid,'detail/video version differs')
  for field in ['source_manifest','approval','original_submission_manifest']:
   evidence=proof.get(field)
   if evidence:assert Path(evidence['path']).is_file() and sha(evidence['path'])==evidence['sha256'],(sid,field)
  assert proof['original_submission_manifest']['sha256']==sha(a.manifest),(sid,'forwarded manifest differs from retained approval input')
  warning=record['image'].get('quality_warning','')
  card=files[stub['card_data_sha256']];card_path=checked_media_path(T.parent,card['url']);assert sha(card_path)==stub['card_data_sha256']
  if sid in a.small_subject_id:assert warning=='主体偏小·待重取景' and warning in record['image']['description'] and warning in card_path.read_text(encoding='utf-8')
  cover=files[source['cover']['sha256']];cover_path=checked_media_path(T.parent,cover['url']);assert sha(cover_path)==source['cover']['sha256']
  rows.append({'id':sid,'key':key,'name':record['name'],'qualified':True,'cover_detail_mp4_match':True,'cover_sha256':source['cover']['sha256'],'detail_sha256':source['detail']['sha256'],'mp4_sha256':source['mp4']['sha256'],'quality_warning':warning,'published_detail_source':str(detail_path),'published_detail_sha256':stub['detail_data_sha256'],'remote_card':remote_hash(card.get('public_url',card['url']),stub['card_data_sha256']),'remote_cover':remote_hash(cover.get('public_url',cover['url']),source['cover']['sha256']),'action':'KEEP_ALREADY_PUBLISHED'})
 formal=read(a.receipt);assert formal['result']=='PASS';assert sha(T)==before_sha
 result={'at':datetime.now().astimezone().isoformat(),'result':f'ALREADY_PUBLISHED_{len(rows)}_OF_{len(ids)}_EXACT_MEDIA_MATCH','ids':ids,'rows':rows,'original_acceptance_receipt':{'path':str(a.receipt),'sha256':sha(a.receipt),'accepted_at':formal.get('accepted_at'),'result':'PASS'},'source_manifest':{'path':str(a.manifest),'sha256':sha(a.manifest),'original_ready_unchanged':m.get('ready_for_gallery')},'page_sha256':before_sha,'online_index_equal_local':True,'SS_verified_configurations':ss['verified_configurations'],'SS_source_configurations':ss['source_configurations'],'new_admissions':0,'new_publications':0,'overlay_qualified_or_source_writes':0,'new_browsers':0,'new_builds':0,'new_AWM_jobs':0,'new_E_writes':0,'free_GiB':{d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in 'CDE'}}
 (a.output_dir/'audit-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 table='\n'.join('|'+r['id']+' '+r['name']+'|三类媒体匹配；线上卡片/封面HTTP200与SHA通过|'+(r['quality_warning'] or '—')+'|' for r in rows)
 report=f'''# SS精确重转批次：已上线版本核对

{result['at']}：**{len(rows)}/{len(ids)}已上线，当前封面、详情GIF、MP4与指定manifest逐款SHA相同。** 原批准与源manifest留存SHA通过；现网索引与本地一致，{2*len(rows)}项线上卡片/封面HTTP和SHA新鲜核对通过。既有标签保留。

|ID／名称|核对|标签|
|---|---|---|
{table}

原正式PASS上线时间：{formal.get('accepted_at')}。原回执：`{a.receipt}`；原manifest：`{a.manifest}`。历史源ready字段={m.get('ready_for_gallery')}，未改写；正式批准仍由原留存凭据绑定。

本次新增0/新发布0，未改overlay/qualified/源媒体，无浏览器/构建/AWM/E新写入。SS仍{ss['verified_configurations']}/{ss['source_configurations']}配置。空间C/D/E={result['free_GiB']['C']}/{result['free_GiB']['D']}/{result['free_GiB']['E']}GiB。只做此次精确批次幂等核对，不重跑昨日GUI，不重复发布计数。

[逐项机器凭据](audit-result.json)。新媒体版本需新的SHA绑定；当前这份已上线旧版不重复apply。
'''
 (a.output_dir/'核对回执.md').write_text(report,encoding='utf-8')
 print(json.dumps({'result':result['result'],'matched':len(rows),'online_checks':2*len(rows),'original_accepted_at':formal.get('accepted_at'),'new_admissions':0,'new_publications':0,'report':str(a.output_dir/'核对回执.md')},ensure_ascii=False))
if __name__=='__main__':main()
