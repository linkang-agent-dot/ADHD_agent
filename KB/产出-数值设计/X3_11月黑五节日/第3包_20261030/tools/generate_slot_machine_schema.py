from pathlib import Path
import csv,sys,subprocess,shutil
root=Path(r'C:\x3p-wt-bf-week3-mech-20261030')
schemas=root/'gdconfig/schemas/slot_machine'
schemas.mkdir(parents=True,exist_ok=True)
tables={
'ActvSlotMachine': [('ID','int','','内容ID，与ActvOnline.ContentID及累计ActvTask.ContentID一致'),('CostItem','int','Item','押注代币'),('CostNum','int','','每倍率基础消耗'),('SymbolCount','int','','符号种数'),('Multipliers','int[]','','允许倍率'),('ScoreByResult','int[]','','一同/二同/三同对应积分'),('RewardGroup','int','ActvSlotMachineReward.Group','结果奖池组'),('SymbolItems','int[]','Item','六类符号图标对应X3道具，仅用于显示'),('PreviewItems','int[]','Item','已确认本期外显预览道具，独立于奖池投放'),('DailyTaskContentID','int','ActvSlotMachineDailyTask.ContentID','每日任务组'),('ShowProbability','bool','','展示轴概率'),('RuleSymbolOrder','int[]','','13档奖励规则中六种符号展示顺序')],
'ActvSlotMachineDailyTask':[('ID','int','','任务编号'),('ContentID','int','','BD_每日任务组'),('SymbolIndex','int','','收集符号序号1到6'),('Target','int','','收集目标数量'),('RequiredTaskID','int','ActvSlotMachineDailyTask','前置任务达标，零表示无前置'),('RewardID','int','Reward','每日奖励组'),('Order','int','','显示顺序')],
'ActvSlotMachineReward':[('ID','int','','结果编号'),('Group','int','','BD_奖池组'),('Weight','int','','结果权重'),('Symbols','int[]','','三个转轮符号序号，从1开始'),('RewardID','int','Reward','单倍率奖励组')]
}
exporter=root/'gdconfig/Tools/table_exporter'
sys.path[:0]=[str(exporter),str(exporter/'export_types'),str(exporter/'def')]
import Utils,GenProto,Const
from TsvSheet import TsvSheet
staging=root/'.agents/local/slot-machine-schema-client'
proto=staging/'Assets/Res/Config/Proto'
proto.mkdir(parents=True,exist_ok=True)
(staging/'Assets/Res/Config/ProtoGen').mkdir(parents=True,exist_ok=True)
# Header-only schema is intentionally outside tsv/: no unpublished item/RewardID is invented.
for name,fields in tables.items():
 rows=[['cs']*len(fields),[x[1] for x in fields],[x[2] for x in fields],[x[3] for x in fields],[x[3] for x in fields],[x[0] for x in fields]]
 path=schemas/(name+'.tsv.schema')
 with path.open('w',encoding='utf-8',newline='') as stream: csv.writer(stream,delimiter='\t',lineterminator='\n').writerows(rows)
 sheet=TsvSheet(str(path),name,rows)
 table=Utils.loadTableDef(str(exporter/'def'/f'{name.lower()}_def.py'),sheet)
 message='C'+name
 defs={message:[Const.PROTO_STR_FORMAT%('A','CfgCount','int32','配置数量'),Const.PROTO_STR_FORMAT%('A','Configs',f'map <int32, {message}Cfg>','配置数据')],message+'Cfg':table.getFieldDefs()}
 GenProto.gen_proto_file(str(proto/(name+'.proto')),message,defs,'int32')
GenProto.gen_proto_file(str(proto/'CustomMessage.proto'),None,{},None)
subprocess.run([str(exporter/'protogen-csharp/win/TableProtoGen.exe'),'--only_gen','--client_path',str(staging),'--no-upload'],check=True,cwd=exporter)
for name in tables:
 generated=list(staging.rglob(name+'.cs'))
 assert len(generated)==1,generated
 dst=root/'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos'/(name+'.cs')
 shutil.copyfile(generated[0],dst)
 print('Generated',dst)
# Make the eventual schema visible for code review without changing the live export manifest.
(schemas/'README.md').write_text('''# 3791 独立 schema\n\n此目录只存字段结构，未进入生产 TSV 扫描。奖池映射审批后，将六行表头复制到 tsv/ActvSlotMachine__ActvSlotMachine.tsv 和 tsv/ActvSlotMachineReward__ActvSlotMachineReward.tsv，再填真实数值并全量导表。禁止在 tsv/ 留空表或使用假的 RewardID 占位。\n\n官方生成链：TsvSheet + Utils.loadTableDef → GenProto.gen_proto_file → TableProtoGen --only_gen --no-upload。schema 不含行级派生字段；C# 产物由官方工具生成，禁止手改。\n''',encoding='utf-8')



