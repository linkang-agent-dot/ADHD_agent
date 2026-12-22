from pathlib import Path
import csv,json,shutil,sys,random,hashlib,datetime
ROOT=Path(r'C:\x3p-wt-bf-week3-mech-20261030')
KB=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030')
QA=Path(r'D:\x3-slotmachine-validation-20261030\QA_ONLY')
QA.mkdir(exist_ok=True)
TSV=QA/'tsv'
if not TSV.exists():shutil.copytree(ROOT/'gdconfig/tsv',TSV)
for text in (ROOT/'gdconfig/tsv').rglob('Text__*.tsv'):shutil.copyfile(text,TSV/text.relative_to(ROOT/'gdconfig/tsv'))
def read(name):
 with (TSV/name).open(encoding='utf-8',newline='') as file:return list(csv.reader(file,delimiter='\t'))
def save(name,rows):
 with (TSV/name).open('w',encoding='utf-8',newline='') as file:csv.writer(file,delimiter='\t',lineterminator='\n').writerows(rows)
def append(name,records):
 rows=read(name);header=rows[5]
 replace_ids={str(x['ID']) for x in records}
 rows=rows[:6]+[row for row in rows[6:] if row[0] not in replace_ids]
 keys={x[0] for x in rows[6:]}
 for record in records:
  assert str(record['ID']) not in keys,(name,record['ID'])
  row=['']*len(header)
  for key,value in record.items():row[header.index(key)]=str(value)
  rows.append(row)
 save(name,rows)
def new_table(name,records):
 schema=ROOT/'gdconfig/schemas/slot_machine'/(name+'.tsv.schema')
 with schema.open(encoding='utf-8',newline='') as file:rows=list(csv.reader(file,delimiter='\t'))
 header=rows[5]
 for record in records:rows.append([str(record.get(key,'')) for key in header])
 save(name+'__'+name+'.tsv',rows)
source=KB/'_sources/p2_slot_config_2188_rows_20261029T170523Z.json'
raw=json.loads(source.read_text(encoding='utf-8'))['matches']
assert len(raw)==216 and sum(x['weight_from_component_21219742'] for x in raw)==1000000
source_items=[111130233,11118201,111130223,11119666,11116304,111130224]
qa_items=[19001,19002,19003,52001,52002,52003]
item_map=dict(zip(source_items,qa_items));group_map={item:903791+index for index,item in enumerate(source_items)}
slot_rows=[]
for result in raw:
 fields=result['fields'];reward=json.loads(fields['A_ARR_reward'])
 assert len(reward)==1 and reward[0]['id'] in item_map
 slot_rows.append({'ID':int(fields['A_INT_id']),'Group':903791,'Weight':result['weight_from_component_21219742'],'Symbols':','.join(map(str,json.loads(fields['A_ARR_symbols']))),'RewardID':group_map[reward[0]['id']]})
new_table('ActvSlotMachineReward',slot_rows)
new_table('ActvSlotMachine',[{'ID':903791,'CostItem':8501001,'CostNum':1,'SymbolCount':6,'Multipliers':'1,5,10','ScoreByResult':'1,3,5','RewardGroup':903791,'SymbolItems':','.join(map(str,qa_items)),'PreviewItems':'5304411,5304405,82046,82047,82048','DailyTaskContentID':903791,'ShowProbability':1,'RuleSymbolOrder':'4,6,1,2,3,5'}])
append('ActvOnline__ActvOnline.tsv',[{'ID':903791,'ActvName':'QA_ONLY Slot Machine','ActvDesc':'QA_ONLY low-item fixture; no approved prize mapping','ContentID':903791,'ActvType':504,'IsOn':1,'TimeController':0,'PlayerLv':'1,99','MainEntrance':2,'MailID':101109,'RankID':903791,'ActvIcon':'DK_img_Activity_marble_icon','ActvImg':'DK_img_Activity_halloween_marble_bg','CloseType':1,'Calendar':0,'Priority':1000,'FullBg':1,'ForbidRestartOpen':1}])
rewards=[]
for index,item in enumerate(qa_items):rewards.append({'ID':90379101+index,'RewardID':903791+index,'ItemType':1,'ItemID':item,'MinNum':1,'DropType':1,'DropPara':10000,'DisplayOrder':1})
rewards += [{'ID':90379107,'RewardID':903797,'ItemType':1,'ItemID':19001,'MinNum':1,'DropType':1,'DropPara':10000,'DisplayOrder':1},{'ID':90379108,'RewardID':903798,'ItemType':1,'ItemID':19001,'MinNum':1,'DropType':1,'DropPara':10000,'DisplayOrder':1}]
daily=[]
p2tasks=json.loads((KB/'_sources/p2_slot_config_2115_rows_20261029T170523Z.json').read_text(encoding='utf-8'))['matches']
for match in p2tasks:
 fields=match['fields'];source_id=int(fields['A_INT_id'])
 if not 211597265<=source_id<=211597270:continue
 order=source_id-211597264;fin=json.loads(fields['A_MAP_fincond']);show=json.loads(fields['A_MAP_showcond'])
 predecessor=next((arg['id'] for arg in show['args'] if arg.get('typ')=='actvtask'),0)
 assert fin['cat']==101430053 and fin['op']=='ge'
 daily.append({'ID':source_id,'ContentID':903791,'SymbolIndex':fin['arg']['ids'][0]-151106628,'Target':fin['val'],'RequiredTaskID':predecessor,'RewardID':903800+order,'Order':order})
 # Low ordinary-item test reward, intentionally not the P2 business quantities.
 rewards.append({'ID':90379200+order,'RewardID':903800+order,'ItemType':1,'ItemID':19001,'MinNum':1,'DropType':1,'DropPara':10000,'DisplayOrder':1})
daily.sort(key=lambda row:row['Order'])
assert [r['SymbolIndex'] for r in daily]==[4,6,2,1,3,5]
assert [r['Target'] for r in daily]==[5,3,3,2,2,2]
new_table('ActvSlotMachineDailyTask',daily)
append('Reward__Reward.tsv',rewards)
thresholds=[20,50,85,125,170,220,280,350,430]
append('ActvTask__ActvTask.tsv',[{'ID':90379101+index,'ContentID':903791,'TaskType':440,'Count':target,'Parameter1':8501001,'PreTrace':0,'Reward':903797,'Order':100-index} for index,target in enumerate(thresholds)])
append('Rank__RankCfg.tsv',[{'ID':903791,'RankName':'QA_ONLY Slot score','RankType':6,'Sort':99,'RankScoreIcon':'DK_img_cm_icon_integral','MaxRankSize':2000,'RankRewardTitle':'QA_ONLY Rank rewards','NeedSendMailReward':1,'MailID':1000018,'MailMaxRankNum':2000,'RankCondition':1}])
p2rank=json.loads((KB/'_sources/p2_slot_config_2118_rows_20261029T171008Z.json').read_text(encoding='utf-8'))['matches']
append('Rank__RankRewardSlotCfg.tsv',[{'ID':90379101+index,'RankType':903791,'RankSlotBegin':match['fields']['A_INT_rank_start'],'RankSlotEnd':match['fields']['A_INT_rank_end'],'RewardID':903798} for index,match in enumerate(p2rank)])
coupon=Path(r'D:\x3-coupon-validation-20261030\QA_ONLY_tsv\ActvGiftCoupon__ActvGiftCoupon.tsv')
if coupon.exists():shutil.copyfile(coupon,TSV/coupon.name)
# Reproducible model oracle only; never adds a server/client seed or selected-outcome hook.
rng=random.Random(3791);oracle=[];spent=score=0
for request in range(1,101):
 roll=rng.randrange(1000000);cumulative=0
 for row in slot_rows:
  cumulative+=row['Weight']
  if roll<cumulative:chosen=row;break
 bet=[1,5,10][(request-1)%3];symbols=list(map(int,chosen['Symbols'].split(',')));same=max(symbols.count(x) for x in symbols);delta=[1,3,5][same-1]*bet
 spent+=bet;score+=delta
 oracle.append({'request':request,'multiplier':bet,'result_id':chosen['ID'],'symbols':chosen['Symbols'],'cost_delta':bet,'rank_delta':delta,'total_cost':spent,'rank_score':score,'replay_expected_cost_delta':0,'replay_expected_rank_delta':0})
with (QA/'seed3791_model_oracle.csv').open('w',encoding='utf-8',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(oracle[0]));writer.writeheader();writer.writerows(oracle)
manifest={'label':'QA_ONLY_NOT_PRODUCTION_NOT_FINAL_VALUES','activity_cfg_id':903791,'content_id':903791,'rank_id':903791,'rank_catalog':6,'rank_gate':1,'production_p2_rank_gate_reference':1500,'cost_item':8501001,'cost_per_bet':1,'multipliers':[1,5,10],'source_result_count':len(slot_rows),'source_weight_total':1000000,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'daily_tasks':daily,'daily_semantics':'predecessor READY (claim not required), PreTrace=0, ordered by first symbol occurrence; UTC reset on info/claim/spin','daily_qa_gate':'AO level1; source building111811>=5 needs approved X3 mapping','stage_thresholds':thresholds,'rank_reward_slots':len(p2rank),'mapping':[{'p2_item':old,'qa_item':new,'qa_quantity':1,'purpose':'only low-count functional test, not X3 business proposal'} for old,new in item_map.items()],'oracle_seed':3791,'oracle_purpose':'isolated deterministic Python model; production server RandomUtils unchanged','files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in TSV.glob('*.tsv') if p.name.startswith(('ActvSlotMachine','ActvOnline','ActvTask','Rank__','Reward__','ActvGiftCoupon'))}}
(QA/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('QA_ONLY fixture generated; 216 results / 1000000 weight / 9 stages /',len(p2rank),'rank slots')
if '--export' in sys.argv:
 exporter=ROOT/'gdconfig/Tools/table_exporter';sys.path[:0]=[str(exporter),str(exporter/'export_types'),str(exporter/'def')]
 import ExportTable,Const
 output=QA/('export_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
 Const.OUTPUT_TABLE_CFG_I18N_PARTIAL=str(output/'CfgProtoTextEx.cs');Const.OUTPUT_DEPEND_RES_FILE_PATH=str(output/'tableResInfo.txt')
 ExportTable.export_tables(str(output),str(TSV),[])
 (QA/'latest_export.txt').write_text(str(output),encoding='utf-8')
 print('QA_ONLY export complete',output)

