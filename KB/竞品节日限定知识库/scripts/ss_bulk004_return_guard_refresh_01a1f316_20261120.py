"""Keep latest bulk004 exclusion active through subsequent publish and handover refresh."""
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
p=R/'scripts/ss_bulk_publish_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig');anchor="awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');proofs=[]";assert s.count(anchor)==1
s=s.replace(anchor,"if ownership and (A/'bulk004_0906_禁发与交回.json').exists():\n ownids-=set(read(A/'bulk004_0906_禁发与交回.json')['ids']);assert set(note['accepted_ids'])<=ownids,('bulk004 encoding/review delegated to01a1f32a',note['accepted_ids'])\n"+anchor);p.write_text(s,encoding='utf-8')
p=R/'scripts/ss_current_handover_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig')
old=";done=[r['id'] for r in root['records'] if r['id'] in scope];approved=";new=";scope-=(set(read(A/'bulk004_0906_禁发与交回.json')['ids']) if (A/'bulk004_0906_禁发与交回.json').exists() else set());done=[r['id'] for r in root['records'] if r['id'] in scope];approved=";assert s.count(old)==1;s=s.replace(old,new)
changes=[('本窗原193中释放20给01a1f6a7，现{scope_count}条；01a1f32a为91','本窗原193先释放20给01a1f6a7，再按最新09:06补达交回bulk004十根，现{scope_count}条；01a1f32a应为101（待其读取交接对账）'),('[未完成逐款127](当前剩余_1239/manifest.json)','[未完成逐款126](当前剩余_0906补达/manifest.json)'),('；余127=120Night','；余{remaining}=120Night'),('+5技术/视觉拒收','+4技术/视觉拒收'),('分工173/91/40+首10已批。','分工163/101待主城窗对账/40+首10已批。')]
for old,new in changes:assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
anchor='V9 Night两根29200668/29200712已准备';notice='按最新收到09:06明确修正，bulk004精确10根的后续编码/报审已交主城窗，原37例外现余27；[交接源/原帧/9款现成媒体](bulk004交回主城_0906补达/manifest.json)。29201052仍视觉拒收。旧冻结报审和下文1475/1472/1189/1190等方法历史保留，不代表本窗继续申报这10款；9个本窗历史A归属事件已撤回留档，非新增，正式SS已批20不变。\n\n';assert s.count(anchor)==1;s=s.replace(anchor,notice+anchor);p.write_text(s,encoding='utf-8')
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
