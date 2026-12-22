"""Join the core dynamic audit to non-default classifications, read-only on shared data."""
import json,hashlib
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent
A=ROOT/'美术资产'
OUT=A/'交付暂存/候选盘点_01a1f316_20261119'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 paths=[A/'核心三类_进度矩阵_20261119.json',A/'核心三类_has_dynamic_缓存扫描_20261119.json',A/'行军皮肤与默认样例_分账_20261119.json',A/'八款游戏皮肤索引.json']
 matrix,audit,account,index=[read(p) for p in paths]
 dyn={r['key']:r for r in audit['records'] if r['category']=='march_skin'}
 rows=[r for r in index['records'] if r.get('kind') in ['行军外观','行军皮肤']]
 games=['P&S','WOS','SS','Last War','Last Asylum','Top Force']
 difficulty={
  'P&S':('中，原序列定位是前置','原worldformation→ModelLineItem→WorldMapBaseSprite帧速/MapConfig帧数调用链已核；仅默认步兵原walk集合齐。非默认army32/33/34等原Sprite仍未定位。定位后可复用2D序列方法。'),
  'WOS':('高，先补原prefab/动画依赖','58条包内非默认配置有module_id/M/L键，另48条公开参考未绑包内ID；当前动态审计均未确定，未核原world/Clip依赖；raw1.34.19索引未绑定缓存旧客户端版本。'),
  'SS':('高，先核模型与容器映射','237条非默认配置有Model_3d/GatherGo/GatherBack键；当前审计均未确定，原world/动画依赖未核齐；配置键不等于已取得动态资源。'),
  'Last War':('暂不可估','核心B类矩阵本次0条，未取到非默认行军配置，不代表游戏没有。'),
  'Last Asylum':('暂不可估','核心B类矩阵本次0条；已取主城动态不能挪来当行军皮肤证据。'),
  'Top Force':('暂不可估','核心B类矩阵本次0条，未取到非默认行军配置，不代表游戏没有。')}
 result=[]
 for game in games:
  allrows=[r for r in rows if r['game']==game]
  candidates=[r for r in allrows if r.get('is_default') is False]
  config=[r for r in candidates if r.get('skin_id')]
  public=[r for r in candidates if not r.get('skin_id')]
  assert all(r.get('source_level')=='公开图鉴参考' for r in public)
  defaults=[r for r in allrows if r.get('is_default') is True]
  positive=[r for r in candidates if dyn.get(r['key'],{}).get('has_dynamic')=='是' and dyn.get(r['key'],{}).get('dynamic_evidence')]
  default_yes=[r for r in defaults if dyn.get(r['key'],{}).get('has_dynamic')=='是' and dyn.get(r['key'],{}).get('dynamic_evidence')]
  m=next(r for r in matrix['matrix'] if r['game']==game and r['category']=='march_skin')
  assert len(candidates)==m['eligible_source_configurations']
  rec=[]
  for r in candidates:
   dr=dyn.get(r['key'],{})
   rec.append({'key':r['key'],'id':r.get('skin_id'),'candidate_type':'包内配置' if r.get('skin_id') else '公开参考未绑ID','name':r['name'],'is_default':False,'resource_keys':r['resource_keys'],'has_dynamic':dr.get('has_dynamic','未索引'),'original_dynamic_evidence':dr.get('dynamic_evidence',[]),'audit':dr.get('dynamic_audit'),'source_table':dr.get('source_table'),'source_rows':dr.get('source_rows')})
  result.append({'game':game,'matrix_nondefault_index_rows':len(candidates),'nondefault_configuration_candidates':len(config),'unbound_public_reference_count':len(public),'original_dynamic_positive_nondefault_configurations':len(positive),'unresolved_nondefault_index_rows':len(candidates)-len(positive),'positive_default_examples_excluded':[{'key':r['key'],'name':r['name']} for r in default_yes],'difficulty':difficulty[game][0],'difficulty_basis':difficulty[game][1],'positive_nondefault_keys':[r['key'] for r in positive],'candidates':rec})
 total=sum(r['nondefault_configuration_candidates'] for r in result);yes=sum(r['original_dynamic_positive_nondefault_configurations'] for r in result)
 public_count=sum(r['unbound_public_reference_count'] for r in result)
 assert total==360 and public_count==48 and yes==0
 dw=[r for r in rows if r['game']=='Dark War' and r.get('is_default') is False]
 dw_yes=[r for r in dw if dyn.get(r['key'],{}).get('has_dynamic')=='是' and dyn.get(r['key'],{}).get('dynamic_evidence')]
 handoff=A/'交付暂存/DW_移交_20261119/README.md'
 payload={'at':datetime.now().astimezone().isoformat(),'question':'除已做Last Z与待接DW外，有哪些非默认行军皮肤已具原源动态证据，可进入下一批生产？','conclusion':'当前核心矩阵中其他六家符合条件为0款；360条包内配置仅查源候选，另48条公开参考未绑ID，不能计可立即生产或已还原。','counts_are':'360 original configuration rows plus48 unbound public references; not deduplicated appearances or produced GIFs','criteria':'is_default=false AND has_dynamic=是 AND original dynamic_evidence nonempty; default source proof never propagates to nondefault rows','sources':[{'path':str(p),'sha256':sha(p)} for p in paths],'matrix_at':matrix['at'],'dynamic_audit_at':audit['updated_at'],'other_games_nondefault_configuration_candidates':total,'other_games_unbound_public_references':public_count,'other_games_positive_nondefault':yes,'games':result,'DW_reference_only':{'nondefault_configurations':len(dw),'positive_nondefault_configurations':len(dw_yes),'handoff_path':str(handoff),'handoff_present':handoff.is_file(),'production_started_by_this_window':False},'LastZ_classification_correction':'共享矩阵仍把18款全部算非默认，是旧状态；按leader已核15常规type_gain1默认、S4三款type_gain10非默认B。本轮不改共享矩阵，交夜班单写者接库。','next':'等DW原交接，优先接余项；其他游戏仅形成查源候选清单。本轮未下载、未渲染、未用设备。','website_modified':False}
 write(OUT/'其他游戏_非默认行军动态证据.json',payload)
 lines=['# 其他游戏：非默认行军皮肤动态证据清单','',
 'leader关心：当前能直接转去做哪家、多少款、难在哪里。结论：除Last Z与待接DW外，其他六家已证原源动态的非默认行军皮肤为 **0款**；360条包内配置为待查源候选，另48条公开参考未绑ID，不能当作可开渲染数。','',
 '| 游戏 | 非默认包内配置 | 公开参考未绑ID | 已证原源动态（非默认） | 难度与前置 |','|---|---:|---:|---:|---|']
 for r in result:lines.append(f"| {r['game']} | {r['nondefault_configuration_candidates']} | {r['unbound_public_reference_count']} | {r['original_dynamic_positive_nondefault_configurations']} | {r['difficulty']}：{r['difficulty_basis']} |")
 lines+=['',
 'P&S现有唯一动态正证据为默认id1“初始”双步兵，不计入65条非默认皮肤。其代码链支持以后按worldformation取序列，但代码通路存在不等于特定皮肤的原walk集合已到手。优先查源可从P&S钢铁行军id3/army32、涅槃号id4/army33、幻彩飞艇id5/army34开始；不是本轮新开生产。','',
 f'DW仅作接管参照：34条非默认配置，其中当前动态审计有原组件正证据33条；该数字不等于33套完整表现。指定交接README当前存在={handoff.is_file()}，本窗口尚未提前启动DW。收到原交接后按余项接，不重做已验成品。','',
 '口径纠偏：共享矩阵的Last Z 18条非默认为旧状态；按leader决定应为15常规默认、S4非默认B3款、在售未证。WOS矩阵106条也不能统称包内配置，其中58条有原ID、48条仅公开参考且未绑ID，不推断是否与包内重复。由夜班单写者接库，本轮未改矩阵/网页/overlay/index。','',
 '难度为当前证据下的工作量判断，不是工期保证。WOS/SS/P&S的“未确定”不等于静态；Last War/Last Asylum/Top Force的0条不等于游戏无此类皮肤。','',
 '机器清单：[逐款408条/原来源/分类/动态证据](其他游戏_非默认行军动态证据.json)。输入为核心三类进度矩阵、has_dynamic缓存扫描、默认/皮肤分账和八款索引，SHA均写入JSON；不把旧快照当在线全量事实。']
 (OUT/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 assert all(sha(p)==v['sha256'] for p,v in zip(paths,payload['sources']))
 print(json.dumps({'out':str(OUT/'README.md'),'other_nondefault_candidates':total,'positive_nondefault':yes,'games':[{k:r[k] for k in ['game','nondefault_configuration_candidates','original_dynamic_positive_nondefault_configurations','difficulty']} for r in result],'DW':payload['DW_reference_only'],'shared_sources_unchanged':True},ensure_ascii=False,indent=1))
if __name__=='__main__':main()
