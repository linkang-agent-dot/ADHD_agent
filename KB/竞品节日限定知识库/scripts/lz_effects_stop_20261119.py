"""Apply the user-forwarded 18:18 leader stop to all twelve affected entries."""
import json,hashlib
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/LastZ_20261119'
IDS=['50002','50003','50004','50006','50007','50008','50010','50011','50012','50014','50015','50016']
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
DECISION={'authority':'用户转发leader linkang-25 2026-11-19 18:18指令，后到消息优先','stop_scope':'Last Z全部12款地痕、50016原41粒子、Last Z真机线到此为止','offline_equivalence':'离线无法等价（Trail 依赖服务器行军速度 / PS 宿主）','native_client':'真机加载失败（job 20261119-100740-393aa6）','source_resource_missing':False,'further_rendering_stopped':True,'further_runtime_retries_stopped':True,'particle_work_stopped':True,'candidate_policy':'已有0.9基准直线仅作历史参考，不视为原地痕通过，不再扩做或返工'}
def mark(r):
 if r['id'] not in IDS:return r
 r.update(leader_effects_stop=DECISION,offline_equivalence_status=DECISION['offline_equivalence'],native_client_status=DECISION['native_client'],effects_further_work='已按leader止步，不再耗时',complete_game_presentation_accepted=False)
 if 'leader_accepted' in r:r['leader_accepted']=False
 if r['id']=='50016':r['effects_gap_label']='主体可审 / 原粒子41个待补 / 离线无法等价'
 else:r['effects_gap_label']='主体原run通过 / 轮胎地痕离线无法等价'
 if 'candidate_status' in r or r.get('trail_reference'):r['candidate_status']='历史基准直线参考；补渲线已停止，未验为等价'
 return r
def main():
 frozen=read(ROOT/'交付冻结.json');assert all(sha(Path(r['path']))==r['sha256'] for r in frozen['records'])
 edited=[]
 for skin in IDS:
  p=ROOT/skin/(skin+'.json');r=mark(read(p));write(p,r);edited.append(str(p))
  p=ROOT/'地痕补渲_基准直线'/skin/(skin+'.json')
  if p.is_file():write(p,mark(read(p)));edited.append(str(p))
 for sub in ['', '地痕补渲_基准直线']:
  p=ROOT/sub/'交付清单.json';d=read(p);d['records']=[mark(r) for r in d['records']];d['leader_effects_stop']=DECISION;write(p,d)
 p=ROOT/'50016_粒子本轮卡点.json';d=read(p);d.update(leader_effects_stop=DECISION,status='原资源齐；离线无法等价，leader已止步',required_next='本线终止，保留证据，不再补渲或真机重试');write(p,d)
 p=ROOT/'地痕补渲_基准直线/验收结果.json';d=read(p);d.update(leader_effects_stop=DECISION,status='历史基准直线参考检查通过；不构成原地痕等价通过，后到leader已止步');write(p,d)
 for p in [ROOT/'README.md',ROOT/'地痕补渲_基准直线/README.md',ROOT/'续做_地痕候选_最新交接.md']:
  text=p.read_text(encoding='utf-8')
  notice='> 最新状态：已收到leader 18:18止步指令。12款地痕、50016原41粒子和Last Z真机线全部停止；标“离线无法等价（Trail 依赖服务器行军速度 / PS 宿主）”“真机加载失败（job 20261119-100740-393aa6）”。下文基准直线为历史参考，不能当作原地痕已通过；不再补渲、返工或重试。'
  if notice not in text:
   lines=text.splitlines();lines[1:1]=['',notice];p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
 assert all(read(ROOT/s/(s+'.json'))['leader_effects_stop']['further_rendering_stopped'] for s in IDS)
 assert all(sha(Path(r['path']))==r['sha256'] for r in frozen['records'])
 receipt={'applied_at':datetime.now().astimezone().isoformat(),'decision':DECISION,'ids':IDS,'individual_jsons_updated':edited,'original_15_gif_sha_unchanged':True,'web_modified':False,'lastz_active_work':False}
 write(ROOT/'leader止步_1818.json',receipt);print('LASTZ_STOP_APPLIED',len(IDS),'original entries +',len(edited)-len(IDS),'reference entries; original15 GIF SHA unchanged')
if __name__=='__main__':main()
