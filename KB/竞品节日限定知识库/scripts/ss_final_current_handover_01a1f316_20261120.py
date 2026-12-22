"""Canonical current handover for final0921 policy; approved IDs separate from unfinished ownership."""
import json
from datetime import datetime
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import current_scope
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));policy=read(A/'最终口径_0921.json');scope=current_scope();root=read(A/'manifest.json');own=scope['active'];closed=scope['completed'];done=sorted({r['id'] for r in root['records'] if r['id'] in own and r.get('qualified')});at=datetime.now().astimezone().isoformat()
peer_remaining=0;main_remaining=314-len(closed)-len(own);assert main_remaining>=0
p=A/'本窗当前_范围与进度.json';progress=read(p);progress.update(at=at,ids=sorted(own),count=len(own),self_verified_ids=done,self_verified_count=len(done),leader_pending_ids=done,leader_pending_count=len(done),remaining_count=len(own)-len(done),global_completed_ids=sorted(closed),global_completed_count=len(closed));p.write_text(json.dumps(progress,ensure_ascii=False,indent=2),encoding='utf-8')
root.update(at=at,own_scope_count=len(own),own_assigned_self_verified_count=len(done),own_assigned_leader_approved_count=0,own_assigned_leader_pending_count=len(done),own_scope_note='Only unfinished IDs; globally completed IDs are separate.',global_completed_count=len(closed),leader_accepted_count=len(closed),status='SS_final0921_approved_IDs_closed_unfinished_native_owners_finish');(A/'manifest.json').write_text(json.dumps(root,ensure_ascii=False,indent=2),encoding='utf-8')
block='''<!-- SS_OWNERSHIP_CURRENT_BEGIN -->

## 当前执行入口（{at}，09:21基线＋最新生产移交/验收覆盖）

**SS已批闭集{closed}：按夜班线上交付精确keys及最新leader批准闭合。** [原批准版本汇总](leader已批_汇总/manifest.json)、[当前已批闭集](已批闭集_最新.json)。09:38批006四款原版本另存正式批准，均保主体偏小警示；当前冲刺10款报审以当前重报_007_009.json指针为准，原001–009净2款已并入，旧单不再单独追报，其他已批/已认领/小主体剔除。各版按源manifest与媒体SHA绑定，晚到指令不覆盖后续已上线版本；批准/闭合/重报不新增A/B/C。协作40仍仅按其leader13:50日间默认形态准入，不替其他版本追加批准。已批ID不再编码/报审/重计，不论哪个窗出的。同ID本地其他版本不继承ready，原冻结报审/媒体保留。

**只统计未批：本窗{own}（{done}已有自验待leader、{remaining}尚未自验通过），主城窗{main}、协作窗{peer}。已完成{closed}＋{own}＋{main}＋{peer}＝314。** 前157中本窗未批{front}、原37在途例外扣已批后本窗未批{back}；原映射插入顺序为准，不按数字ID排序。后续各20明确让渡仍保留。旧173/163含已批的口径、09:06 bulk004全交主城口径均为历史。

[原09:21归属与原生来源](最终口径_0921.json)、[现行未完成逐款](当前剩余.json)、[当前待审媒体索引](当前待审索引.json)。**19:55补达bulk004接回：未批6根29201052/29201178/29201189/29201190/29201472/29201475交主城窗，本窗停止该10ID新制作/报审；4已批不动。** [执行覆盖](bulk004_接回主城_执行覆盖_2018.json)仅覆盖这6个未批的生产归属，不重写09:21冻结基线或已批集合。[最新交接入口](bulk004_当前交接入口_2020.json)：1472/1475自验待leader，4小主体仍退回；1178只有[封面改善候选](回补报审_1178近景封面_1335/manifest.json)，原19秒主体未修好，其遗留qualified已纠正为false。其A事件此前已撤回，本次不再减/增事件。所有旧媒体/原帧/冻结报审保留；归属/确认/封面替换不新增A/B/C。

**开新作业先读[共享分工顶部](分工_SS_20261120.md)，`ss_scope_guard`同时拦最新已批闭集与越界ID。** 新录、编码、publish入口均使用当前未批范围；有疑问先写一行认领，不再等leader。原生租机仍fresh devices+worker≥3GiB，队列超15分钟仅取消自己。V9前段两根29200668/29200712已有原生及GIF实际验图，通过自验，见[前段两根候选](报审_前段Visibility2_1340/manifest.json)。后续[前段10根认领](认领_前段Visibility10_1338.json)已全部录完并卸载归还，编码/验图实时见[运行状态](当前运行_Visibility10.json)。不删除他人文件或降低门禁。

方法及精确资格入口：[接管](方法与接管_当前.md)。**历史自验/批准不等于文件当前齐全，取交付前先查[当前文件可用性](当前交付文件可用性.json)**；原帧ZIP缺失及同SHA恢复证据独立记录，不重录冒充原帧，不增加产出。**最新11:33新文件E:/CompetitorRender/SSCity_01a1f316_20261120，D守5GiB；旧E/D冻结资料不搬改**，C保轻量控制台账；不搬删旧E。原SS Gamma/GLES3/原Sprite平面45/45中性预览，保源启用状态；Night仅高精预制件有限支路，不宣称原客户端全环境/昼夜等价，也不宣称inactive回调已执行。网页仅夜班01a1ef08写。未修改主城窗私有账。

<!-- SS_OWNERSHIP_CURRENT_END -->
'''.format(at=at,closed=len(closed),own=len(own),done=len(done),remaining=len(own)-len(done),front=len(own&scope['first']),back=len(scope['retained']),main=main_remaining,peer=peer_remaining)
p=A/'README.md';s=p.read_text(encoding='utf-8-sig');start='<!-- SS_OWNERSHIP_CURRENT_BEGIN -->';end='<!-- SS_OWNERSHIP_CURRENT_END -->';assert start in s and end in s;s=s[:s.index(start)]+block+s[s.index(end)+len(end):];p.write_text(s,encoding='utf-8')
p=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');lines=p.read_text(encoding='utf-8-sig').splitlines()
for i,line in enumerate(lines):
 if line.startswith(('- [SS314','- [SS主城')):lines[i]='- [SS主城最终0921口径](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_01a1f316/README.md)：已批'+str(len(closed))+'闭集禁编码/报审/重计；同ID不同媒体不继承ready。未批本窗'+str(len(own))+'（'+str(len(done))+'自验待leader、'+str(len(own)-len(done))+'未解）＋主城'+str(main_remaining)+'＋协作'+str(peer_remaining)+'，另已批'+str(len(closed))+'合计314。历史合格不等于当前文件齐全，先查入口的当前交付文件可用性及ZIP同SHA恢复记录；原生观测不造动态、不把6秒无变化称永久静态。最新11:33新文件E、D≥5GiB；旧E/D冻结资料不搬删；方法/在途/原字段边界见接管，网页只夜班。'
p.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps({'global_completed':len(closed),'own_unapproved':len(own),'own_existing_self_reviewed_pending':len(done),'own_remaining':len(own)-len(done),'front_unapproved':len(own&scope['first']),'retained_recorded_back_unapproved':len(scope['retained'])},ensure_ascii=False))
