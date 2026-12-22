from ml import *
m=api('/merge_requests/7879')
j=api('/pipelines/'+str(m['head_pipeline']['id'])+'/jobs?per_page=100')[0]
print(j['duration'],j['status'])
print([(x['status'],round(x['duration'] or 0)) for x in api('/jobs?per_page=100') if x['name']=='quick-check'][:12])
