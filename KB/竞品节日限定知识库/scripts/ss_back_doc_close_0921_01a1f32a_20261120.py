"""Publish one approved-ID completion pointer; retain frozen submissions and later explicit ownership transfers."""
from pathlib import Path
from datetime import datetime
import json
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a');L=B.parent/'SS_01a1f316';out=B/'已批即完成_补达0921';r=json.loads((out/'闭合回执.json').read_text(encoding='utf-8'));assert r['approved_IDs_completed']==53 and r['new_A_B_C']==[0,0,0]
p=B/'接管_续做.md';s=p.read_text(encoding='utf-8');assert s.startswith('# SS后半接管：当前唯一入口 v14');lines=s.splitlines()
for i,line in enumerate(lines):
 if line.startswith('**历史责任97：'):lines[i]='**历史责任97：53个已批ID完成，采用已批准版本53 ready；1189/1190/1472新封面已撤下重报、仅留档。44个未批ID＝24自验待批＋20待续。另bulk004原4已批引用不重计。**'
 elif line.startswith('最新补达09:11精确十款'):lines[i]='最新补达09:21明确已批即完成，主城0912精确10均原已批/已交夜班，1257/1258偏小标签保留。[已批53当前选用版本](已批即完成_补达0921/approved_manifest.json)与[闭合回执](已批即完成_补达0921/闭合回执.json)仅同步既有批准，新增0。1189/1190/1472选择正式已批准原版，取消未批新封面的重报；新封面不继承批准，仅留档。此前[09:11同步50](验收同步_补达0911_2130/同步与计数更正.json)为历史比较回执；“50 ready＋3换封面待审”不再是当前队列。旧“72全待批/ready0”已撤回，20–21新增A动态5更正3、bulk004新增3更正1（1052）继续有效。旧冻结报审/旧媒体不改。'
 elif line.startswith('原序158–314，'):lines[i]=line.replace('另外六为本轮封面版本待审（含1189/1190/1472三个已有旧版已批）','另六中1189/1190/1472原版已批完成，新封面撤下重报；有效待审仅1052/1475/1178')
 elif line.startswith('- [bulk004十责任包]'):lines[i]=line+' **09:21补达生效后本旧单仅1052/1475/1178有效待审，1189/1190/1472已闭合，不再重报。**'
 elif line.startswith('新增五款29200977/'):lines[i]=line.replace('自验累计77、当前版ready50，另27当前版待审（24未批ID＋3已批ID换封面）','自验累计77、采用原批准版53 ready，仅24未批ID自验待审')
lines[0]='# SS后半接管：当前唯一入口 v15';p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
p=B/'README.md';s=p.read_text(encoding='utf-8');s=s.replace('当前版本50 ready，另3已批ID的新封面待审。','53已批ID完成，采用正式批准原版53 ready；3个未批新封面撤下重报、仅留档。').replace('详见接管v14','详见接管v15');s+='\n09:21最终口径已落地：[53已批选用版本](已批即完成_补达0921/approved_manifest.json)，0编码/0新批准/0新增事件，旧冻结不改。\n';p.write_text(s,encoding='utf-8')
p=B.parent/'接管_续做.md';raw=p.read_bytes();s=raw.decode('utf-8-sig');old='SS历史责任97：自验77、当前版本ready50、未批ID44';assert s.count(old)==1;s=s.replace(old,'SS历史责任97：自验77、已批ID53完成并采用原批准版本ready53、未批ID44');s=s.replace('bulk004最新补达09:06已接回，6待审+4已批引用，原灯2待凑批','bulk004接回后已有7已批闭合、3有效待审；主城现7新候选待凑10，09:21已批ID不再重报');assert p.read_bytes()==raw;p.write_text(s,encoding='utf-8')
p=L/'分工_SS_20261120.md';raw=p.read_bytes();s=raw.decode('utf-8-sig');marker='<!-- MAIN_0921_APPROVED_ID_DONE_01a1f32a -->';assert marker not in s
block=marker+'\n主城窗按本次补达09:21：已批即完成，首10/LZ001/主城0912精确10均不重录、不编码、不重报、不重计。当前全局闭集161、本窗历史97中53已批完成、44未批=24待审+20未过。1189/1190/1472撤下未批新封面重报，采用原已批版；原冻结不改，非批准新封面。闭合回执=../SS_后半_01a1f32a/已批即完成_补达0921/闭合回执.json。其余未批按真实录制持有者收尾，未开工按原序分工扣已在途；后来明确让渡/精确交接仍保留，本次不改他窗归属，有冲突先在本页顶部精确认领再动。新增ABC/本轮AWM/编码均0。\n\n'
assert p.read_bytes()==raw;p.write_text(block+s,encoding='utf-8')
p=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');raw=p.read_bytes();s=raw.decode('utf-8-sig');lines=s.splitlines(keepends=True);hits=[i for i,l in enumerate(lines) if l.startswith('- **SS原世界主城GIF精确批准与闭集去重**')];assert len(hits)==1;i=hits[0];tag='09:21补达按ID完成收口'
if tag not in lines[i]:
 lines[i]=lines[i].rstrip('\r\n')+' 09:21补达按ID完成收口：本窗53已批ID完成，1189/1190/1472取消新封面重报并采用原批准版，selected ready53/仅24未批自验待审；不把新封面继承已批。最新入口=SS_后半_01a1f32a/已批即完成_补达0921/闭合回执.json。\n';assert p.read_bytes()==raw;p.write_text(''.join(lines),encoding='utf-8')
print(json.dumps({'handoff':'v15','shared_ownership_top_updated':True,'selected_approved':53,'pending_only_unapproved':24,'new_A_B_C':[0,0,0]},ensure_ascii=False))
