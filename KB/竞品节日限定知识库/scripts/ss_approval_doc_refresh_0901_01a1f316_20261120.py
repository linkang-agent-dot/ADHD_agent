"""Make live handover distinguish approved exact versions from pending self-reviewed production."""
import json
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
p=R/'scripts/ss_current_handover_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig')
changes=[("done=[r['id'] for r in root['records'] if r['id'] in scope];at=","done=[r['id'] for r in root['records'] if r['id'] in scope];approved=[r['id'] for r in root['records'] if r['id'] in scope and r.get('leader_verdict')=='通过' and r.get('ready_for_gallery')];at="),("self_verified_count=len(done),remaining_count=","self_verified_count=len(done),leader_approved_ids=approved,leader_approved_count=len(approved),leader_pending_ids=[sid for sid in done if sid not in approved],leader_pending_count=len(done)-len(approved),remaining_count="),('本窗当前自验{count}，余{remaining}','本窗当前自验{count}（已批{approved_count}、待批{pending_count}），余{remaining}'),('46自验待审；余127=','{count}自验（已批{approved_count}、待批{pending_count}）；余127='),('当前业务批准：SS首10于07:54已批','当前业务批准：SS07:54首10＋09:01批量001精确10，合计20已批，现行取SS本目录leader已批_汇总/manifest.json；本窗自验{count}中{approved_count}已批、{pending_count}待批，批准不新增A'),('count=len(done),remaining=','count=len(done),approved_count=len(approved),pending_count=len(done)-len(approved),remaining='),("'待leader，旧303仅历史；分工173/91/40+首10已批。'","'（已批'+str(len(approved))+'、待批'+str(len(done)-len(approved))+'），旧303仅历史；分工173/91/40+首10已批。'")]
changes=changes[:-1]  # Memory prose is updated after the generator; do not guess a quoted substring.
for old,new in changes:
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
p.write_text(s,encoding='utf-8')
p=A/'方法与接管_当前.md';s=p.read_text(encoding='utf-8');changes=[('已自验46待leader，原首10已批另记','已自验46（其中10已批、36待leader），原首10已批另记'),('**已批 FINAL**：`leader已批_首10_0754/manifest.json`。','**已批 FINAL**：`leader已批_汇总/manifest.json`，07:54首10＋09:01批量00110，共20。'),('**待审**：根manifest的本窗46条','**待审**：根manifest的本窗46条中，10已批、36仍待leader')]
for old,new in changes:assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
p.write_text(s,encoding='utf-8')
p=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');lines=p.read_text(encoding='utf-8-sig').splitlines();found=[]
for i,line in enumerate(lines):
 if line.startswith('- **SS原世界主城GIF首10已批**'):
  found.append(i);lines[i]=line.replace('**SS原世界主城GIF首10已批**','**SS原世界主城GIF首10＋批量001累计20已批**',1)+' 补达09:01精确10已按原冻结0901报审与四类媒体SHA另出ready=true；现行入口SS_01a1f316/leader已批_汇总/manifest.json，原警告保留、旧报审不改、批准不重复计A；新录版本不按ID继承。'
assert len(found)==1;p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
exec(compile((R/'scripts/ss_current_handover_01a1f316_20261120.py').read_text(encoding='utf-8'),str(R/'scripts/ss_current_handover_01a1f316_20261120.py'),'exec'),{'__file__':str(R/'scripts/ss_current_handover_01a1f316_20261120.py'),'__name__':'__main__'})
p=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');s=p.read_text(encoding='utf-8-sig');old='本窗自验46待leader';assert s.count(old)==1;s=s.replace(old,'本窗自验46（已批10、待批36），SS累计已批20');p.write_text(s,encoding='utf-8')
