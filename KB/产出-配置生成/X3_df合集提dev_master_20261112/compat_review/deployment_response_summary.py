import collections,json
from pathlib import Path
here=Path(__file__).resolve().parent
data=json.loads((here/'igame_activity_readonly.json').read_text(encoding='utf-8'))
out=[]
for row in data['hits']:
    if str(row.get('activityConfigId'))!='108501':continue
    responses=[]
    for raw in row.get('responses') or []:
        try:detail=json.loads(raw.get('data') or '[]')
        except (ValueError,TypeError):continue
        if not isinstance(detail,list):continue
        counts=collections.Counter((str(d.get('deploy')),str(d.get('deployMsg'))) for d in detail if isinstance(d,dict))
        responses.append({'result_counts':[{'deploy':a,'deployMsg':b,'count':n} for (a,b),n in counts.items()]})
    out.append({'id':row['id'],'cfg':row['activityConfigId'],'status':row['status'],'responses':responses,'keys':list(row)})
(here/'igame_deployment_response_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
