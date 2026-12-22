"""Apply the user's late 18:03 leader acceptance without re-encoding GIFs."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/LastZ_20261119'
S4=ROOT/'S4恐龙3款'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 p=S4/'交付清单.json';d=read(p);accepted={}
 for r in d['records']:
  assert r['id'] in ['40005','40006','40007'] and str(r['type_gain'])=='10'
  gif=Path(r['gif']);assert hashlib.sha256(gif.read_bytes()).hexdigest()==r['gif_sha256']
  r.update(qualification='leader验收通过；非默认 B 行军皮肤；是否在售未证',body_original_run_accepted=True,leader_accepted_at='2026-11-19T18:03:00+08:00',library_accepted=True,skin_category='非默认 B 行军皮肤',on_sale_status='未证')
  write(S4/r['id']/(r['id']+'.json'),r);accepted[r['id']]=r['gif_sha256']
 d.update(leader_review='passed',leader_accepted_at='2026-11-19T18:03:00+08:00',skin_category='非默认 B 行军皮肤',nondefault_B_count=3,on_sale_status='未证');write(p,d)
 write(S4/'leader验收_1803.json',{'authority':'用户授权leader linkang-25，18:03派送原文','ids':list(accepted),'body_original_run_accepted':True,'library_accepted':True,'classification':'type_gain=10，非默认 B 行军皮肤','current_sale':'未证','gif_sha256':accepted,'next_step':'11款轮胎地痕补渲','website_modified':False})
 p=S4/'README.md';text=p.read_text(encoding='utf-8').replace('待leader验收后由夜班接库。','leader于2026-11-19 18:03已验收通过，计3款非默认 B 行军皮肤；是否在售未证。由夜班接库。')
 p.write_text(text,encoding='utf-8')
 print('S4_ACCEPTED_1803',len(accepted),'GIF_BYTES_UNCHANGED')
if __name__=='__main__':main()
