"""Read-only audit of forwarded Last War lighting media replacements; stdout stays small."""
import argparse,hashlib,json,re,shutil,sys,urllib.parse,urllib.request
from datetime import datetime
from pathlib import Path
from gallery_external_media import checked_media_path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产'
T=Path('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html');SITE='https://demo.tap4fun.com/gamelab-skin-library_c201/'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def payload(t):return json.loads(re.search(r'id="resource-data">(.*?)</script>',t,re.S).group(1))
def remote(url,digest):
 with urllib.request.urlopen(urllib.parse.urljoin(SITE,url),timeout=40) as f:
  status=f.status;size=0;h=hashlib.sha256()
  for b in iter(lambda:f.read(256*1024),b''):size+=len(b);h.update(b)
 got=h.hexdigest();assert status==200 and got==digest,(url,status,got,digest)
 return {'url':urllib.parse.urljoin(SITE,url),'http_status':status,'bytes':size,'sha256':got}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--ids',required=True);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--output-dir',type=Path,required=True);a=ap.parse_args()
 ids=a.ids.split(',');assert len(ids)==len(set(ids)) and all(re.fullmatch(r'\d+',v) for v in ids)
 assert a.manifest.is_file() and a.receipt.is_file() and a.output_dir.resolve().drive.upper()=='D:'
 a.output_dir.mkdir(parents=True,exist_ok=True);assert not (a.output_dir/'audit-result.json').exists()
 m=read(a.manifest);assert isinstance(m,dict) and isinstance(m['records'],list)
 chosen=[r for r in m['records'] if str(r['id']) in ids];assert len(chosen)==len(ids) and {str(r['id']) for r in chosen}==set(ids)
 before=sha(T);local=payload(T.read_text(encoding='utf-8'))
 with urllib.request.urlopen(SITE,timeout=40) as f:status=f.status;live=payload(f.read().decode('utf-8'))
 assert status==200 and live==local
 media=read(T.parent/'media-manifest.json');files={r['sha256']:r for r in media['files']}
 group=next(g for g in local['core_progress'] if g['game']=='Last War' and g['category']=='city');qualified=set(group['verified_ids']);rows=[]
 for row in chosen:
  sid=str(row['id']);key='last_war-skin-'+sid;assert key in qualified,(key,'not qualified')
  stub=next(r for r in local['records'] if r['id']==key);p=checked_media_path(T.parent,stub['detail_data_url']);assert sha(p)==stub['detail_data_sha256']
  record=read(p)['record'];world=record['original_world_proof'];light=world['lighting_media_replacement'];assert world['leader_approved']
  assert light['same_ID_and_configuration'] and light['source_shader_material_texture_changes'] is False and light['old_media_deleted'] is False
  assert record['image']['ref']==stub['image']['ref']==light['new_cover']['sha256']==row['cover']['sha256'],(sid,'cover mismatch')
  assert light['new_full']['sha256']==row['detail']['sha256'] and light['new_video']['sha256']==row['mp4']['sha256'],(sid,'full/video mismatch')
  extras={r['sha256'] for r in record['additional_preview_media']};assert row['detail']['sha256'] in extras and row['mp4']['sha256'] in extras
  assert row['old_cover']['sha256'] in extras,(sid,'prior cover not retained')
  for field in ['manifest','authority','prior_overlay']:
   evidence=light.get(field)
   if evidence:assert Path(evidence['path']).is_file() and sha(evidence['path'])==evidence['sha256'],(sid,field)
  assert light['manifest']['sha256']==sha(a.manifest),(sid,'forwarded source manifest mismatch')
  for field in ['cover','detail','mp4']:
   item=files[row[field]['sha256']];assert sha(checked_media_path(T.parent,item['url']))==row[field]['sha256'],(sid,field,'physical file mismatch')
  card=files[stub['card_data_sha256']];cover=files[row['cover']['sha256']]
  rows.append({'id':sid,'key':key,'name':record['name'],'qualified':True,'cover_detail_mp4_SHA_match':True,'old_cover_retained':True,'cover_sha256':row['cover']['sha256'],'detail_sha256':row['detail']['sha256'],'mp4_sha256':row['mp4']['sha256'],'quality_warning':record['image'].get('quality_warning',''),'published_metadata':str(p),'published_metadata_sha256':stub['detail_data_sha256'],'remote_card':remote(card.get('public_url',card['url']),stub['card_data_sha256']),'remote_cover':remote(cover.get('public_url',cover['url']),row['cover']['sha256']),'action':'KEEP_ALREADY_REPLACED'})
 formal=read(a.receipt);assert formal['result']=='PASS' and sha(T)==before
 result={'at':datetime.now().astimezone().isoformat(),'result':f'ALREADY_REPLACED_{len(rows)}_OF_{len(ids)}_EXACT_MEDIA_MATCH','ids':ids,'rows':rows,'source_manifest':{'path':str(a.manifest),'sha256':sha(a.manifest),'original_ready_unchanged':m.get('ready_for_gallery')},'original_receipt':{'path':str(a.receipt),'sha256':sha(a.receipt),'result':'PASS','accepted_at':formal.get('accepted_at')},'HTTP':status,'online_index_equal_local':True,'page_sha256':before,'new_admissions':0,'new_replacements':0,'publications':0,'new_browsers':0,'new_builds':0,'new_AWM_jobs':0,'source_media_overlay_qualified_writes':0,'new_E_writes':0,'free_GiB':{d:round(shutil.disk_usage(d+':/').free/2**30,3) for d in 'CDE'}}
 (a.output_dir/'audit-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 table='\n'.join('|'+r['id']+' '+r['name']+'|三媒体SHA匹配／旧封面保留／线上卡片与封面通过|'+(r['quality_warning'] or '—')+'|' for r in rows)
 text=f'''# LW受光替换重转单：已上线版本核对

{result['at']}：**{len(rows)}/{len(ids)}已经替换上线**，现役封面/详情GIF/MP4与本次指定manifest逐款SHA一致，三类本地实际媒体字节SHA通过。原manifest、批准和旧overlay冻结凭据SHA一致，旧封面仍在详情留档，同ID同配置、源Shader/材质/贴图未改的历史范围保留。现网索引与本地一致，{2*len(rows)}项线上卡片JSON/封面HTTP200与SHA新鲜核对通过。

|ID／名称|核对|现有标签|
|---|---|---|
{table}

原正式PASS上线时间：{formal.get('accepted_at')}，回执`{a.receipt}`。源manifest`{a.manifest}`原ready={m.get('ready_for_gallery')}，未改写历史。

本次新增0/替换0/发布0，未改源媒体/overlay/qualified，未开浏览器/构建/AWM/E新写入，不重复apply。缺旧原帧不追、不重渲；本次不需要读取原帧ZIP。[逐项机器证据](audit-result.json)。
'''
 (a.output_dir/'核对回执.md').write_text(text,encoding='utf-8')
 print(json.dumps({'result':result['result'],'matched':len(rows),'old_covers_retained':len(rows),'online_checks':len(rows)*2,'original_accepted_at':formal.get('accepted_at'),'new_replacements':0,'publications':0,'report':str(a.output_dir/'核对回执.md')},ensure_ascii=False))
if __name__=='__main__':main()
