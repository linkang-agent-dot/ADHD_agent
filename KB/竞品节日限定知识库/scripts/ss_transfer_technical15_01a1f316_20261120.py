"""Apply the exact leader22:00 technical handoff; preserve historical media/ledgers."""
import json,hashlib,sys
from pathlib import Path
from datetime import datetime
from collections import Counter
R=Path(__file__).resolve().parent.parent
A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
O=E/'交付暂存/冲刺_1356补达'
T=O/'技术15_正式让渡01a1f6a7_2200'
IDS='29200052 29200076 29200227 29200494 29200526 29200597 29200598 29200600 29200643 29200647 29200648 29200713 29200940 29201288 29201669'.split()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,j):p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
at=datetime.now().astimezone().isoformat()
authority=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120/leader2200_用户转交原文.md')
assert authority.is_file() and '最难的 15 款' in authority.read_text(encoding='utf-8-sig')
overlay=A/'技术15_让渡01a1f6a7_2200_执行覆盖.json'
assert not overlay.exists(),'Already transferred; do not replay this one-time mutation'
scope=read(A/'本窗当前_范围与进度.json')
assert len(scope['ids'])==109 and set(IDS)<=set(scope['ids']) and not set(IDS)&set(scope['self_verified_ids'])
pending=read(O/'待续31/manifest.json')
records=[r for r in pending['records'] if r['id'] in IDS];assert len(records)==15
T.mkdir(exist_ok=True)
profiles=0
for row in records:
    source=Path(row['source_file']);assert source.is_file() and sha(source)==row['source_sha256']
    row['source_verified_at']=at
    if row.get('source_profile'):
        profile=Path(row['source_profile']);assert profile.is_file() and sha(profile)==row['source_profile_sha256'];profiles+=1
    else:row['profile_not_separately_indexed']=True
    row['original_detail_record']=str(O/'待续31/逐款JSON'/f"{row['id']}.json")
    row['owner']='01a1f6a7'
registry=A/'批量原生作业.json'
write(T/'旧作业登记快照.json',read(registry))
write(T/'逐款原源与失败证据.json',{'at':at,'ids':IDS,'records':records,'native_registration_snapshot':str(T/'旧作业登记快照.json'),'native_registration_sha256':sha(T/'旧作业登记快照.json'),'original_registry_sha256':sha(registry),'registration_not_capture_or_uninstall_proof':True,'sources_verified':15,'profiles_verified':profiles,'missing_profile_fields':[r['id'] for r in records if r.get('profile_not_separately_indexed')]})
# Re-read the two original hierarchies. Full event/PPtr closure is explicitly pending.
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
u=[]
for sid in ['29200647','29200648']:
    row=next(r for r in records if r['id']==sid);profile=read(Path(row['source_profile']))
    env=UnityPy.load(row['source_file']);objects={ob.path_id:ob for ob in env.objects}
    transforms={pid:ob.read_typetree() for pid,ob in objects.items() if ob.type.name=='Transform'}
    go_to_tr={tr['m_GameObject']['m_PathID']:pid for pid,tr in transforms.items()}
    for script in profile['scripts']:
        if not script['class'].startswith('U2D'):continue
        pid=go_to_tr[script['source_fields']['m_GameObject']['m_PathID']];chain=[]
        while pid:
            tr=transforms[pid];go=objects[tr['m_GameObject']['m_PathID']].read_typetree()
            chain.append({'name':go['m_Name'],'activeSelf':go['m_IsActive']})
            assert tr['m_Father']['m_FileID']==0;pid=tr['m_Father']['m_PathID']
        chain.reverse();assert not all(x['activeSelf'] for x in chain)
        u.append({'id':sid,'class':script['class'],'component_path_id':script['component_path_id'],'original_fields':script['source_fields'],'hierarchy':chain,'effective_original_active':False})
write(T/'U2D两候选_原结构与字段.json',{'at':at,'ids':['29200647','29200648'],'records':u,'clip_events_and_activation_bindings_audited':False,'object_dependency_closure_audited':False,'R14b_ready_not_asserted':True,'source_changed':False,'main_requested_minimum5_not_met':True})
receipt={'at':at,'active':True,'authority':'Leader22:00 exact instruction, forwarded by receiving-window user; source read before handoff','authority_source':str(authority),'authority_source_sha256':sha(authority),'from':'01a1f316','to':'01a1f6a7','transferred_unapproved_ids':IDS,'handoff':str(T/'README.md'),'source_evidence':str(T/'逐款原源与失败证据.json'),'source_evidence_sha256':sha(T/'逐款原源与失败证据.json'),'superseded_f788_unconfirmed_preclaim_ids':'29200052 29200227 29200598 29200600 29200643 29200647 29200648'.split(),'no_other_confirmed_owner_takeover':True,'new_A_B_C':[0,0,0],'new_AWM_jobs':0,'approval_or_media_changed':False}
intro='精确15：'+', '.join(IDS)+'。\n\n'
body='按已读取并SHA绑定的leader22:00原文正式让渡给01a1f6a7；LZ不再生产/编码/报审。接收窗读本页后在共享分工顶部写接收回执。7个f788仅旧未确认预认领，本次最新改派覆盖其提案；没有已确认他窗作业被取消。\n\n'
body+='原源与失败证据见逐款原源与失败证据.json；15原根及12个已有独立profile均本轮核对SHA，940/1288/1669没有独立profile索引字段，保留各自原记录/evidence，不捏造。旧作业登记快照用于定位输入/回执，登记job不等于成功录制或已卸载。原管线入口：'+str(A/'方法与接管_当前.md')+'。冻结宿主只读复用，不能宣称一个宿主已覆盖15款。\n\n'
body+='647/648原p_building_name父节点禁用、U2D组件启用，原结构/字段已fresh重读；完整clip事件/激活绑定及对象闭包尚未验，不宣称R14b直接可录。主城剩5与这两根共7，不足10；两根已在本次15内，不能另行重复交主城拼批。\n\n'
body+='新负责人按22:00本任务新产物D、D<5GiB停；LZ旧E源/媒体不改。主体可辨即出；静态交静图，单款>30分钟施工中；原洋红/空材质不补假。同款已有两次失败不能让渡后清零自动重试。device10–20款/job，夜间窗并发2/账号6、10job/h，编码本机。网页只夜班写。\n\n'
counts='当前161已批＋LZ94(78待leader/16动态未证原静帧)＋主城44＋技术协作15＝314。本次0新增/0新AWM，旧109/31只留历史。\n'
(T/'README.md').write_text('# SS技术15正式交接\n\ngoal：周日24点前先交完整可辨的原主体预览，失败根限时处理。\n\n'+intro+body+counts,encoding='utf-8')
left=[r for r in pending['records'] if r['id'] not in IDS];assert len(left)==16
folder=O/'当前待续16_技术15让渡后';folder.mkdir(exist_ok=True)
new={'at':at,'ids':[r['id'] for r in left],'records':left,'remaining_count':16,'own_unapproved_count':94,'own_leader_pending_count':78,'global_completed_count':161,'counts':dict(Counter(r['blocker'] for r in left)),'transfer_receipt':str(overlay),'new_A_B_C':[0,0,0]}
write(folder/'manifest.json',new)
# Commit current ownership and guard overlay together; old baselines remain immutable.
write(overlay,receipt);write(T/'让渡回执.json',receipt)
scope.update(at=at,ids=[i for i in scope['ids'] if i not in IDS],count=94,remaining_count=16,latest_assignment_override=str(overlay),technical_helper_count=15)
write(A/'本窗当前_范围与进度.json',scope)
pointer=read(A/'当前剩余.json');pointer.update(at=at,manifest=str(folder/'manifest.json'),sha256=sha(folder/'manifest.json'),remaining=16,own_unapproved_count=94,counts=new['counts'],technical_helper_count=15);write(A/'当前剩余.json',pointer)
for name in ['当前待审索引.json','manifest.json']:
    current=read(A/name);current.update(at=at,own_unapproved_count=94,remaining_count=16,technical_helper_count=15)
    if name=='manifest.json':current['scope_count']=94
    write(A/name,current)
statep=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statep)
state['checkpoint_at']=at;state['phase']='SS技术15按leader22:00正式让渡；本窗78待审＋16原静帧待定类，0新AWM'
state['sprint'].update(production_remaining=16,pending_leader=78,needs_staff=False,needs_staff_reason='',eta='78候选已可审；16原静帧已交、动态未证待定类；技术15已让渡01a1f6a7，不再列本窗待制',technical_helper_count=15)
write(statep,state)
head='<!-- LZ_TRANSFER_TECH15_2200 -->\n\n# 最新正式让渡：leader22:00 → 01a1f6a7\n\n'+intro+'LZ已让渡并从队列/guard排除，不再碰这15；接收窗请读[交接README]('+str(T/'README.md')+')后写回执。执行覆盖：技术15_让渡01a1f6a7_2200_执行覆盖.json。f788未确认7根提案由本次最新改派覆盖；主城请求的647/648亦在这15内，不另重复拼批，完整事件/闭包仍待验。\n\n'+counts+'\n'
shared=A/'分工_SS_20261120.md';old=shared.read_text(encoding='utf-8-sig');assert '<!-- LZ_TRANSFER_TECH15_2200 -->' not in old
shared.write_text(head+old,encoding='utf-8')
for p in [A/'方法与接管_当前.md',O/'README.md']:
    p.write_text(head+'---\n\n'+p.read_text(encoding='utf-8-sig'),encoding='utf-8')
print(json.dumps({'handoff':str(T/'README.md'),'LZ_active':94,'LZ_remaining':16,'pending':78,'sources_verified':15,'profiles_verified':profiles,'new_AWM':0},ensure_ascii=False))
