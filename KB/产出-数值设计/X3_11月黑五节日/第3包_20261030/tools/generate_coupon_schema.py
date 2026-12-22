from pathlib import Path
import csv,sys,subprocess,shutil
root=Path(r'C:\x3p-wt-bf-week3-mech-20261030')
schemas=root/'gdconfig/schemas/gift_coupon'
schemas.mkdir(parents=True,exist_ok=True)
tables={
'ActvGiftCoupon': [('ID','int','','多倍券规则ID'),('ActivityCfgID','int','ActvOnline','投券活动配置ID'),('CouponItemID','int','Item','消耗券道具'),('PriceDollar','int','','精确美元价美分，0为通用券'),('PackIDs','int[]','Pack','显式可用礼包白名单'),('BonusItemIDs','int[]','Item','允许额外回馈的道具白名单，不含钻石VIP和权益'),('Multiplier','int','','包含原奖励的总倍率，至少2')]
}
exporter=root/'gdconfig/Tools/table_exporter'
sys.path[:0]=[str(exporter),str(exporter/'export_types'),str(exporter/'def')]
import Utils,GenProto,Const
from TsvSheet import TsvSheet
staging=root/'.agents/local/coupon-schema-client'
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
