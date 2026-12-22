"""Adopt existing explicit cross-window approval and share cached source indexes; no new rendering or recount."""
import copy,json,hashlib
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
peer=A.parent/'SS_01a1f6a7/leader已批20_1347/manifest.json';m=read(peer);assert m['count']==20 and len(m['records'])==20 and m['ready_for_gallery'] and m['leader_verdict']=='approved' and '13:47' in m['authority'];assert sha(Path(m['source_summary']))==m['source_summary_sha256']
agg=A/'leader已批_汇总';old=read(agg/'manifest.json');assert old['leader_accepted_count']==30;ids=set(old['ids'])|set(m['ids']);assert len(ids)==50 and not set(old['ids'])&set(m['ids']);at=datetime.now().astimezone().isoformat();records=copy.deepcopy(m['records'])
for r in records:
 assert r['ready_for_gallery'] and r['leader_verdict']=='approved_by_explicit_dispatch13:47';r.update(source_original_leader_verdict=r['leader_verdict'],leader_verdict='通过',approval_source_manifest=str(peer),approval_source_manifest_sha256=sha(peer));r.setdefault('combined_media_sha256',hashlib.sha256(''.join(r[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest())
history=agg/'历史_30款_0921';assert not history.exists();history.mkdir();(history/'manifest.json').write_bytes((agg/'manifest.json').read_bytes())
new=copy.deepcopy(old);new.update(at=at,ids=old['ids']+m['ids'],records=old['records']+records,configuration_count=50,appearance_count=50,leader_accepted_count=50,latest_approval_authority=m['authority'],new_A_B_C=[0,0,0],newly_ingested_other_window_already_approved_count=20);new['approval_sources'].append({'manifest':str(peer),'sha256':sha(peer)});write(agg/'manifest.json',new)
(agg/'README.md').write_text('# SS现有证据：已批50全部完成\n\n首10＋LZ00110＋主城0912十款＋协作窗13:47正式已批20。按原批准版本汇总，不再编码/报审/重计这些ID；同ID本窗其他版本不继承ready。原受限Visibility/非完整世界Night、零面积空槽精确例外与小主体警告全部保留，不能泛化。源正式回执均未修改；历史30汇总保留。批准新增A/B/C=0，未改网页。\n',encoding='utf-8')
base=read(A/'当前执行分工_1110.json');own=set(read(A/'最终口径_0921.json')['own_ids']);other=set(base['delegated_01a1f6a7_all_ids'])-ids;main=set(read(A/'分工对齐_0952.json')['other111_ids'])-set(base['delegated_01a1f6a7_all_ids']);allids={r['id'] for r in read(A/'加载映射总账.json')['records']};parts=[ids,own,main,other];assert [len(p) for p in parts]==[50,153,91,20] and set.union(*parts)==allids and all(not parts[i]&parts[j] for i in range(4) for j in range(i+1,4))
closed={'at':at,'completed_ids':sorted(ids),'completed_count':50,'approved_manifest':str(agg/'manifest.json'),'approved_manifest_sha256':sha(agg/'manifest.json'),'source_approvals':new['approval_sources'],'partition_completed_own_main_other':[50,153,91,20],'new_A_B_C':[0,0,0],'original0921_policy_kept_as_historical_baseline':True};write(A/'已批闭集_最新.json',closed)
root=read(A/'manifest.json');root.update(global_completed_ids=sorted(ids),global_completed_count=50,leader_accepted_count=50,approved_manifest=str(agg/'manifest.json'),approved_manifest_sha256=sha(agg/'manifest.json'));write(A/'manifest.json',root)
statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile);assert len(state['qualified_events'])==252;state.update(SS_global_completed_count=50,SS_leader_approved_count=50,SS_leader_approved_ids=sorted(ids),SS_leader_approved_manifest=str(agg/'manifest.json'));write(statefile,state)
# Only existing paths; these indexes are not a claim that every remaining20 CAB is complete.
paths=[]
for relative in ['批量303/前段Visibility10/全部原逻辑源.json','批量303/Visibility2/全部原逻辑源.json','批量303/原脚本4/全部原逻辑源.json','批量303/Shader动态待核2/全部原逻辑源.json','批量303/新原生2/全部原逻辑源.json']:
 p=E/relative
 if p.is_file():v=read(p);paths.append({'path':str(p),'logical_count':len(v['records']),'kind':'already-unwrapped original logical sources'})
p=E/'批量303/前段Visibility10/必要物理源定位.json'
if p.is_file():paths.append({'path':str(p),'physical_count':len(read(p)['records']),'kind':'verified cached original physical/VFS locators for exact member extraction'})
source_receipt={'at':at,'to':'01a1f6a7','paths':paths,'existing_files_only':True,'other_window_files_modified':False,'APK_downloaded':False,'all_remaining20_PPtrs_complete_not_claimed':True,'note':'Use exact CAB/PPtr and index CRC. Latest2809 view reuses old2783 plus this claimed10; missingCAB is not permission to substitute a near root. D<5 no new build/rental; no cleanup performed.'};write(A/'给6a7_已缓存逻辑源入口_1418.json',source_receipt)
shared=A/'分工_SS_20261120.md';s=shared.read_text(encoding='utf-8-sig');shared.write_text('最新已读正式批准：6a7的13:47二十款已批完成，合并[全局已批50闭集](已批闭集_最新.json)，不重计；剩未批LZ153/主城91/6a7前窗让渡20，归属无交叉。给6a7补CAB可读[现成缓存清单](给6a7_已缓存逻辑源入口_1418.json)，无需动本窗工程。D盘低于5，仅收尾在途，未删文件。\n\n'+s,encoding='utf-8')
print(json.dumps({'completed50':True,'source_peer_formal_SHA256':sha(peer),'partition':[50,153,91,20],'own_scope_unchanged':153,'production_events_unchanged':252,'source_index_paths':paths},ensure_ascii=False))
