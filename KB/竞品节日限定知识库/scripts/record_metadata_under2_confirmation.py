"""Record stricter queued dispatch without replacing original acceptance proofs."""
import json,subprocess,sys
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
S=Path(__file__).resolve().parent;R=S.parent;A=R/'美术资产';E=A/'网页元数据分片_20261120'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 p=E/'shard-under2-online/verification.json';d=read(p)
 assert d['result']=='PASS' and d['online'] and d['first_screen_limit_seconds']==2
 assert all(v['cold_first_screen_seconds']<2 and v['main_resource_body_bytes']<8_000_000 for v in d['performance'])
 assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
 check=subprocess.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py','check','--manifest',str(E/'gui-evidence.json'),'--phase','finish'],capture_output=True,encoding='utf-8');assert check.returncode==0,check.stdout+check.stderr
 parent=A/'图库元数据分片_线上交付_20261120.json';old=read(parent);assert old['result']=='PASS' and old['gui_complete']['passed']
 target=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html');assert sha(target)==old['page_sha256']
 for v in d['views']:assert v['tested_targets'][str(target)]==old['page_sha256']
 receipt=A/'图库元数据分片_2秒复核_20261120.json'
 result={'result':'PASS','at':datetime.now().astimezone().isoformat(),'authority':'LEADER_DISPATCH 2026-11-20 03:23 queued follow-up; shard before any new batch; body<8MB and cold first screen<2s','proof':str(p),'proof_sha256':sha(p),'parent_receipt':str(parent),'parent_receipt_sha256':sha(parent),'page_sha256':old['page_sha256'],'body_target_bytes':8_000_000,'first_screen_target_seconds':2,'performance':d['performance'],'gui_finish':json.loads(check.stdout),'prior_gui_complete':old['gui_complete'],'no_new_batch_attached':True,'approved_pending_keys':0,'scope':d['limits']};write(receipt,result)
 policy=A/'网页接库_批验收节奏_20261119.json';v=read(policy);v['media_delivery_exception'].update(body_target_bytes=8_000_000,first_screen_target_seconds=2,strict_acceptance_receipt=str(receipt));write(policy,v)
 note='**03:23补发口径已复核：** 主体2.65MB <8MB；线上隔离浏览器冷首屏桌面0.322秒、390px 0.245秒，均严格按<2秒断言通过。原10组全站回归与GUI85状态记录保留；已批待接0，分片前未再接新批。[更严格口径回执](美术资产/图库元数据分片_2秒复核_20261120.json)。'
 for path in [R/'README.md',R/'进度.md',A/'原资源动态还原_接管.md',A/'图库元数据分片_交付与接管_20261120.md']:
  text=path.read_text(encoding='utf-8-sig');assert '<!-- metadata-under2 -->' not in text
  line=note.replace('(美术资产/','(') if path.parent==A else note
  first,sep,rest=text.partition('\n');path.write_text(first+'\n\n<!-- metadata-under2 -->\n'+line+'\n<!-- /metadata-under2 -->\n'+rest,encoding='utf-8')
 path=A/'外显预览_审查合格标准.md';text=path.read_text(encoding='utf-8-sig');oldline='硬门槛仍为主体<20MB、冷首屏<10秒，目标主体<8MB。'
 assert text.count(oldline)==1
 text=text.replace(oldline,'本次分片按11-20 03:23派送验收：**主体<8MB、冷首屏<2秒**；下文<20MB/<10秒是全图库历史通用上限，不能替代本次目标。')
 path.write_text(text,encoding='utf-8')
 print(json.dumps({'result':'PASS','receipt':str(receipt),'performance':d['performance'],'pending':0},ensure_ascii=False))
if __name__=='__main__':main()
