import json,io,sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
d=json.load(open(r'C:\Users\linkang\.openclaw\cron\jobs.json.bak',encoding='utf-8'))
for j in d['jobs']:
    print(j['id'], j['name'], '|', j['delivery'])
