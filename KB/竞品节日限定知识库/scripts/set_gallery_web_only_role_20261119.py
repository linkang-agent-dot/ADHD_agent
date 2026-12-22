"""Apply the explicit web-only reassignment; no device, rendering or site changes."""
import json,re
from datetime import datetime,timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CASE=ART/'LA_真机展示/原客户端续取证'
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def edit(p,transform):
    p=Path(p);before=p.read_text(encoding='utf-8');after=transform(before)
    assert p.read_text(encoding='utf-8')==before,'Concurrent edit: '+str(p)
    if after!=before:p.write_text(after,encoding='utf-8')
def prepend(p,marker,body):
    def transform(text):
        block=f'<!-- {marker} -->\n{body}\n<!-- /{marker} -->\n'
        if '<!-- '+marker+' -->' in text:return re.sub(r'<!-- '+marker+r' -->.*?<!-- /'+marker+r' -->\n',lambda _:block,text,count=1,flags=re.S)
        head,tail=text.split('\n',1);return head+'\n\n'+block+'\n'+tail
    edit(p,transform)
now=datetime.now().astimezone();pub=load(ART/'已批增量4_线上交付_20261119.json')
assert (ART/'交付暂存/DW_移交_20261119/交接快照.json').is_file()
policy={'at':now.isoformat(),'authority':'LEADER_DISPATCH 2026-11-19 18:15，本轮收到后生效，覆盖早期渲染安排','root_session':'01a1ef08-691e-78f2-a20e-5c4421016f27','root_role':'web_only','root_responsibilities':['网页','接库','批验收'],'root_render_allowed':False,'root_device_production_allowed':False,'DW_remaining_and_AWM_producer':'01a1f316','DW_handoff':'交付暂存/DW_移交_20261119/README.md','batch_acceptance':'仅本批新增/改动key的online check-copy和GUI；共享布局或交互改动仍覆盖所有受影响页','full_web_regression_every_batches':3,'full_web_regression_every_hours':2,'full_web_regression_trigger':'任一条件先到即跑','last_full_web_regression_at':pub['at'],'last_full_web_regression_page_sha256':pub['page_sha256'],'full_web_regression_proofs':pub['proofs'],'published_batches_since_full_regression':0,'next_full_web_regression_due_at':(datetime.fromisoformat(pub['at'])+timedelta(hours=2)).isoformat(),'hourly_report_format':'本小时接库上线A/B/C各几款＋待接已批批次/keys；待审候选另列，不报合格完成','unchanged_dispatch_audits_count_as_new_batches':False}
policy_path=ART/'网页接库_批验收节奏_20261119.json'
if policy_path.is_file():
    prior_policy=load(policy_path)
    for field in ['last_full_web_regression_at','last_full_web_regression_page_sha256','full_web_regression_proofs','published_batches_since_full_regression','next_full_web_regression_due_at']:
        if field in prior_policy:policy[field]=prior_policy[field]
save(policy_path,policy)
lw_path=ART/'交付暂存/A主城_20261119/LastWar原DLC_首批10配置6外观/manifest.json';lw=load(lw_path)
assert lw['ready_for_gallery'] is False,'Producer approval changed: refresh queue before reporting zero pending approved batches'
dw_path=ART/'交付暂存/DW_20261119/01a1f316_夜班/补网格_r2_清单.json';dw=load(dw_path);assert isinstance(dw,list) and len(dw)==4
queue={'observed_at':now.isoformat(),'scope':'本轮已读正式暂存；已批待接与自检/待leader审查分开','approved_pending_batches':0,'approved_pending_keys':0,'completed_in_order':[{'delivery':'DW批2十根','state':'已上线；DW全33根已齐'},{'delivery':'Last Z18','state':'已上线；默认15与非默认B3分账'},{'delivery':'P&S主城61','state':'已上线静图61'},{'delivery':'增量4','state':'已全验上线；LA12节选/LZ11近似详情/LW2静图'}],'awaiting_review':[{'manifest':str(lw_path),'game':'Last War','category':'A','configurations':lw['configuration_count'],'appearances':lw['appearance_count'],'self_qualified_configurations':lw['self_qualified_configurations'],'self_qualified_appearances':lw['self_qualified_appearances'],'ready_for_gallery':False,'keys':[r['key'] for r in lw['records']],'note':'首批尚待leader；单款自检失败不计合格，修订状态按生产者最新manifest'},{'manifest':str(dw_path),'game':'Dark War','category':'B','keys':[r['records'][0]['key'] for r in dw],'configurations':4,'appearances':4,'complete_appearance_approved':False,'note':'r2补11独立网格，仍缺原PS，仅候选，未作为完整合格批接库'}],'awaiting_review_batches':2,'paused_source':'交付暂存/C行军特效_20261119/README.md；C合格0，本线已暂停，不自动重开','web_or_media_modified':False}
save(ART/'网页接库_待接队列_20261119.json',queue)
role='''## 当前分工：专职网页接库（11-19 18:15改派）

**本窗口01a1ef08只做网页＋接库＋批验收，不再渲染，不再租机制作。** DW剩余制作、多rig余项及AWM补特效整体交Last Z窗口01a1f316；[DW交接：路径、60文件冻结SHA、缺口与方法链](交付暂存/DW_移交_20261119/README.md)。此前三窗分工按本段修订，交接不重置任一窗口的真机试机额度。

批验仅覆盖本批新增／改动key的online check-copy＋GUI；全站网页回归每3批或2小时一次，先到先跑。共享布局／交互改动仍验证全部受影响页。[验收节奏与基线](网页接库_批验收节奏_20261119.json)。最近一次全站基线是增量4的六组通过证据；仅复核旧派单不增加批次计数。

接库顺序：DW批2 → LastZ18 → P&S主城61 → 新批已审暂存；前三项已上线，不重复接。当前已批待接0批／0key；另有LW首批10配置6外观待审（具体自检状态看manifest）、DW4款r2补件候选待审，不算已批队列。[实时待接/待审清单](网页接库_待接队列_20261119.json)。整点报“本小时接库上线A/B/C各几款＋待接队列长度”。
'''
prepend(ART/'原资源动态还原_接管.md','web-only-role',role)
replacements={
'| 夜班01a1ef08（本窗口） | DW行军＋AWM补特效＋唯一网页写者＋接库批验 |':'| 夜班01a1ef08（本窗口） | 仅网页＋接库＋批验收；不再渲染或租机制作 |',
'| Last Z窗口 | LZ行军15款；S4三款另列 |':'| Last Z窗口01a1f316 | LZ15及S4三款已交；接DW余项、多rig与AWM补特效 |',
'**AWM三窗共用规矩：**':'**制作窗口AWM共用规矩（网页专职窗口不再租机制作）：**',
'本窗口只生产DW与AWM特效补录，仍是唯一网页写者；Last Z和“各游戏有动态主城”均移出本窗口生产队列。':'本窗口仅网页＋接库＋批验收，仍是唯一网页写者；DW剩余制作及AWM补特效移交01a1f316，主城仍由A窗口制作。',
'| 本窗口01a1ef08 | DW行军、AWM补特效 |':'| 本窗口01a1ef08 | 仅网页、接库、批验收 |',
'| Last Z窗口 | Last Z行军15款，最多1个Blender |':'| Last Z窗口01a1f316 | LZ已交；负责DW余项及AWM补特效 |',
'## DW当前版一次重试：本窗口取包状态':'## DW取包记录（移交前历史，非本窗口续跑任务）',
'本窗口只DW＋AWM效果、统一接库。':'本窗口只网页＋接库＋批验；DW及AWM制作已交01a1f316。'}
edit(ART/'原资源动态还原_接管.md',lambda s:__import__('functools').reduce(lambda t,kv:t.replace(*kv),replacements.items(),s))
def transfer_destinations(text):
    lines=text.splitlines()
    for i,line in enumerate(lines):
        cells=line.split('|')
        if len(cells)==5 and cells[1].strip()=='Last Z窗口01a1f316':
            cells[3]=' 已交LZ仍见`交付暂存/LastZ_<日期>/`；DW新件交`交付暂存/DW_<日期>/`；AWM补特效标实际游戏/ID，由夜班统一接库 '
            lines[i]='|'.join(cells)
    return '\n'.join(lines)+'\n'
edit(ART/'原资源动态还原_接管.md',transfer_destinations)
prepend(CASE/'handoff.md','web-only-role','## 当前分工：专职网页接库（18:15改派）\n\n本窗口不再渲染或租机制作，DW余项及AWM补特效交01a1f316；33根原run已上线，不重做。[完整DW移交](../../交付暂存/DW_移交_20261119/README.md)。本批key跑online check-copy＋GUI，全站每3批或2小时；[队列](../../网页接库_待接队列_20261119.json)。')
prepend(ROOT/'README.md','web-only-role','**夜班当前职责（18:15改派，收到即生效）：** 01a1ef08仅网页＋接库＋批验，不再渲染或租机制作；DW及AWM交01a1f316。[DW完整交接](美术资产/交付暂存/DW_移交_20261119/README.md) · [已批待接/候选队列](美术资产/网页接库_待接队列_20261119.json) · [增量/全站验收节奏](美术资产/网页接库_批验收节奏_20261119.json)。')
prepend(ROOT/'进度.md','web-only-role','**夜班角色改派：** 01a1ef08仅网页/接库/批验；DW余项及AWM交01a1f316，[完整移交](美术资产/交付暂存/DW_移交_20261119/README.md)。DW批2、LZ18、P&S61均已上，现有已批待接0批；LW首批与DW4补件待审。仅新增/改动key批验，全站每3批或2小时；整点按接库A/B/C和队列长度报。')
division_path=ART/'动态外显_分工进度.json';division=load(division_path);scope=division['user_acceptance_scope'];assert isinstance(scope,dict)
scope.update(root_role='web_only',root_render_allowed=False,stop_device_line=False,root_stop_device_line=True,root_device_production_allowed=False,batch_order=['DW批2（已接）','LastZ18（已接）','P&S主城61（已接）','新批已审暂存'],DW_remaining_and_AWM_owner='01a1f316',DW_handoff='交付暂存/DW_移交_20261119/README.md',web_acceptance_policy='网页接库_批验收节奏_20261119.json')
scope.setdefault('external_producers',{})['DW余项及AWM']='01a1f316；交付暂存/DW_20261119，夜班只接库'
for row in division['streams']:
    if row.get('owner')=='root':row.update(role='web_only',scope='仅网页＋接库＋批验收，不再渲染或租机制作',production_owner_for_DW_AWM='01a1f316',handoff='交付暂存/DW_移交_20261119/README.md',confirmed='收到18:15改派后专职接库；既有已批项已上，新待审候选与合格待接分开。')
division.update(updated_at=now.isoformat(),latest_role_dispatch=policy['authority'],web_acceptance_policy=policy,web_integration_queue='网页接库_待接队列_20261119.json');save(division_path,division)
# These generators write handoff metadata only. Update their role prose without
# running historical publication jobs or altering protected UI production inputs.
generator_replacements={
'本窗口只做DW与AWM特效，仍是唯一网页写者':'本窗口只做网页、接库与批验，DW及AWM制作交01a1f316',
"'batch_order':['DW随附效果缺口','AWM C及同类特效补录']":"'batch_order':['DW批2（已接）','LastZ18（已接）','P&S主城61（已接）','新批已审暂存']",
"'stop_device_line':not fx_policy.is_file()":"'stop_device_line':False,'root_stop_device_line':True,'root_device_production_allowed':False,'root_role':'web_only','root_render_allowed':False,'DW_remaining_and_AWM_owner':'01a1f316'",
'唯一网页写者；DW与AWM特效补录，Last Z及A主城仅接库不生产':'唯一网页写者；仅网页、接库、批验；DW与AWM制作交01a1f316',
'本窗口生产队列仅DW与AWM特效；':'本窗口仅做网页、接库和批验；DW及AWM制作交01a1f316；',
'生产分工不变：本窗口DW＋AWM补特效＋唯一网页写者；Last Z、A主城由专门窗口生产后暂存接库。':'生产分工按18:15改派：本窗口仅网页＋接库＋批验；DW及AWM制作交01a1f316，其他制作窗口交暂存后由本窗接库。',
'本窗口只DW＋AWM效果、统一接库。':'本窗口仅网页＋接库＋批验，DW及AWM制作交01a1f316。'}
for filename in ['write_abc_gallery_handoff.py','write_approved_delta4_handoff.py']:
    edit(ROOT/'scripts'/filename,lambda s:__import__('functools').reduce(lambda t,kv:t.replace(*kv),generator_replacements.items(),s))
print(json.dumps({'root_role':'web_only','DW_handoff':str(ART/'交付暂存/DW_移交_20261119/README.md'),'approved_pending_batches':0,'awaiting_review_batches':2,'full_regression_next_due':policy['next_full_web_regression_due_at'],'web_or_media_modified':False},ensure_ascii=False))
