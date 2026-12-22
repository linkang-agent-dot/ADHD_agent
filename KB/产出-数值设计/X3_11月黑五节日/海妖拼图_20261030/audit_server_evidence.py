"""只读提取本次实例的服务器BI证据，省去设备标识等无关字段。"""
from pathlib import Path
import json,re,hashlib
CASE=Path(__file__).parent
src=Path(r'C:\x3-project\server\GameServer\bin\Debug\net8.0\logs\game-3080.bi.log')
iid='7702146599113195521'
events=[];totals={};assets=[]
for number,line in enumerate(src.open(encoding='utf-8'),1):
    parts=line.rstrip('\n').split('|')
    if iid in line and '\tuser_activity_result\t' in line and '|30978|' in line:
        objects=[json.loads(x) for x in re.findall(r'\{[^{}]*\}',line)]
        reward=next((x for x in objects if any(k.startswith('1_') for k in x)),{})
        for key,value in reward.items():totals[key]=totals.get(key,0)+value
        events.append({'line':number,'server_time':parts[1],'reward':reward})
    if number>=157589 and '\tuser_asset\t' in line and '|30978|' in line and any('|Item_'+str(i)+'|' in line for i in [8501001,180111,1002,52003]):
        idx=next(i for i,x in enumerate(parts) if x.startswith('Item_'))
        assets.append({'line':number,'server_time':parts[1],'reason':parts[12], 'item':parts[idx], 'values':parts[idx+1:idx+5]})
assert len(events)==36,(len(events),events)
assert totals=={'1_8501001':55,'1_180111':1,'1_52003':2,'1_1002':5000},totals
report={'source':str(src),'sid':3080,'pid':30978,'instance':iid,'note':'服务端时间为UTC，runtime_evidence本机为UTC+8；仅提取本次实例领奖，GM只用于任务完成前置。','reward_events':events,'total':totals,'asset_events':assets}
(CASE/'server_reward_evidence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'reward_events':len(events),'total':totals,'asset_events':len(assets)},ensure_ascii=False))
