"""Make active publication gates honor the explicit20-root release, not frozen old193."""
from pathlib import Path
R=Path(__file__).resolve().parent
def edit(name,changes):
 p=R/name;s=p.read_text(encoding='utf-8-sig')
 for old,new in changes:
  assert s.count(old)==1,(name,old[:80]);s=s.replace(old,new)
 compile(s,str(p),'exec');p.write_text(s,encoding='utf-8')
old="set(ownership['own_front157_plus_retained37_excluding_approved_ids'])";new="(set(read(A/'当前执行分工_1110.json')['own_ids']) if (A/'当前执行分工_1110.json').exists() else set(ownership['own_front157_plus_retained37_excluding_approved_ids']))"
edit('ss_bulk_publish_01a1f316_20261120.py',[(old,new),("phase='SS本窗193范围新增'","phase='SS本窗'+str(len(ownids))+'范围新增'"),("(A/'本窗193_范围与进度.json').write_text(json.dumps(","(A/'本窗当前_范围与进度.json').write_text(json.dumps(")])
p=R/'ss_current_handover_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig')
changes=[(old,new),("**最新分工：本窗前157加保留37，扣已批样本1，实际193条；主城窗另外111条。**","**最新分工：本窗原193中释放20给01a1f6a7，现{scope_count}条；01a1f32a为111，01a1f6a7为20，首10已批另记。** [释放精确ID与取源](释放20给01a1f6a7_1110.json)，20均未原生提交/无在途，已排除本窗新生产。"),("当前[本窗193范围与进度](本窗193_范围与进度.json)","当前[本窗有效范围与进度](本窗当前_范围与进度.json)"),("'.format(at=at,count=len(done)","'.format(at=at,scope_count=len(scope),count=len(done)"),("if line.startswith(('- [SS314','- [SS主城193')):","if line.startswith(('- [SS314','- [SS主城')):"),("'- [SS主城193当前分工与原DLC11-20]","'- [SS主城'+str(len(scope))+'当前分工与原DLC11-20]"),("08:59分工本窗193/主城窗111，旧303仅历史；","11:10本窗原193释放未录20后实际'+str(len(scope))+'；他窗111+20，旧303仅历史；")]
for old,new in changes:
 assert s.count(old)==1,old[:80];s=s.replace(old,new)
anchor="p=A/'README.md';text=";assert s.count(anchor)==1;s=s.replace(anchor,"(A/'本窗当前_范围与进度.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')\n"+anchor)
compile(s,str(p),'exec');p.write_text(s,encoding='utf-8')
p=R/'ss_fsm_encode_stage_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig');old="set(read(A/'分工对齐_0952.json')['own_front157_plus_retained37_excluding_approved_ids'])";assert s.count(old)==1;s=s.replace(old,"set(read(A/'本窗当前_范围与进度.json')['ids'])");compile(s,str(p),'exec');p.write_text(s,encoding='utf-8');print('Active publication/FSM/handover gates honor released20; frozen historical files unchanged.')
