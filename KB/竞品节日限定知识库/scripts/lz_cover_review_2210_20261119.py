"""Finalize after human/model visual review; independently re-read delivered GIFs."""
import json,hashlib
from pathlib import Path
from datetime import datetime
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/LastZ_20261119'
OUT=ROOT/'封面轻量_2210'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 m=read(OUT/'manifest.json');assert m['count']==11;records=[]
 for r in m['records']:
  p=Path(r['gif']);assert sha(p)==r['gif_sha256'] and p.stat().st_size<=3*2**20
  ms=0;hashes=set()
  with Image.open(p) as im:
   assert im.size==(384,384)
   for i in range(im.n_frames):
    im.seek(i);frame=im.convert('RGB');ms+=im.info['duration'];hashes.add(hashlib.sha256(frame.tobytes()).hexdigest())
    w,h=frame.size;pixels=frame.load();edge=[pixels[x,0] for x in range(w)]+[pixels[x,h-1] for x in range(w)]+[pixels[0,y] for y in range(h)]+[pixels[w-1,y] for y in range(h)]
    assert len(set(edge))==1,(r['id'],i,'Subject/color reaches image edge')
  assert ms==round(r['duration_seconds']*1000) and ms<=6000 and len(hashes)>1
  assert r['body_cycles']==1 and r['complete_body_cycle'] and sha(Path(r['detail_original_gif']))==r['detail_original_gif_sha256']
  r.update(visual_review='PASS：22:12目视11款首/中帧主体完整、同名升级款独立正确、纯底干净；逐解码帧边界/时长/源周期及SHA校验通过。',self_review_pass=True,ready_for_leader_review=True,leader_accepted=False)
  write(OUT/r['id']/(r['id']+'.json'),r);records.append(r)
 frozen=read(ROOT/'交付冻结.json');assert len(frozen['records'])==15
 assert all(sha(Path(r['path']))==r['sha256'] for r in frozen['records'])
 m.update(records=records,visual_review='PASS',self_review_pass=True,ready_for_leader_review=True,leader_accepted=False,all_original_15_gif_frozen_sha_unchanged=True,reviewed_at=datetime.now().astimezone().isoformat())
 write(OUT/'manifest.json',m)
 (OUT/'自验回执.json').write_text(json.dumps({'at':m['reviewed_at'],'count':11,'gif_limits_pass':True,'complete_original_body_cycles':11,'source_sampling_and_decoded_timeline_pass':True,'all_decoded_frame_edges_clean':True,'visual_review':'11款首/中帧接触表已目视，主体完整、升级款绑定正确、背景干净','max_seconds':m['maximum_seconds'],'max_MiB':m['maximum_MiB'],'total_MiB':m['total_MiB'],'original_15_frozen_sha_unchanged':True,'leader_acceptance':'待leader','website_modified':False},ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({k:m[k] for k in ['count','maximum_seconds','maximum_MiB','total_MiB','all_original_15_gif_frozen_sha_unchanged','self_review_pass']},ensure_ascii=False))
if __name__=='__main__':main()
