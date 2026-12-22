"""Point current review/status at rejected four and actual retake job, preserving prior frozen indexes."""
import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
p=R/'scripts/ss_final_current_handover_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig')
changes=[('[既有未批媒体索引](待审索引_最终0921_26款/manifest.json)','[当前待审媒体索引](当前待审索引.json)'),('5款现成自验媒体复用，1052主体极小仍拒收','既有媒体保源；09:32退回1178/1189/1190/1052重取景，原小主体版本均不当合格。RET4四根各6秒原速封面近景已提交job20261120-052203-f770d1；完整原区间详情保留，6秒不冒充全周期，产物待实际GIF验收'),('原V9两根29200668/29200712已编译、冻结，但尚无job，继续受worker空间门禁','V9前段两根29200668/29200712已编译、冻结但尚无job；本轮先按09:32重取景四根，再续前157未批，借机前仍fresh容量与设备')]
for old,new in changes:assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
p.write_text(s,encoding='utf-8')
(A/'当前待审索引.json').write_text(json.dumps({'manifest':str(A/'待审索引_0932退回后23款/manifest.json'),'count':23,'approved30_excluded':True,'retake4_excluded_until_new_visual_pass':True},ensure_ascii=False,indent=2),encoding='utf-8')
p=A/'方法与接管_当前.md';s=p.read_text(encoding='utf-8');s=s.replace('26已有自验待leader＋127未通过','23已有自验待leader＋130未通过').replace('5款现成自验媒体留索引，不重复租机/编码；1052完整原PNG ZIP存在但主体极小未合格','09:32退回1178/1189/1190/1052，旧小主体版本撤出当前自验；RET4另次6秒原速近景已发job20261120-052203-f770d1。新结果待看GIF，旧全区间原帧/详情保留，不能把6秒冒充全周期').replace('`待审索引_最终0921_26款/manifest.json`只列26个未批既有版本','`当前待审索引.json`指向当前23个未批既有版本，旧26索引留历史').replace('127＝120Night','130＝120Night').replace('＋5技术/视觉阻塞','＋8技术/视觉阻塞（含新增撤回三根小主体版本）');p.write_text(s,encoding='utf-8')
exec(compile((R/'scripts/ss_final_current_handover_01a1f316_20261120.py').read_text(encoding='utf-8'),str(R/'scripts/ss_final_current_handover_01a1f316_20261120.py'),'exec'),{'__file__':str(R/'scripts/ss_final_current_handover_01a1f316_20261120.py'),'__name__':'__main__'})
