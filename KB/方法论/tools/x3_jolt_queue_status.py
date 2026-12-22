# X3导配置 Jenkins 一次性查询：最近构建 + 队列里各分支排第几（不轮询，内存紧时也能用）
# 用法: python x3_jolt_queue_status.py [分支名]   例: python x3_jolt_queue_status.py dev_festival
# 坑: 别用 curl 拼 tree=...{0,15}，curl 会把 {} 当 glob 吞掉返回空；队列项 actions 里能直接看到 branch/config_source
import json, sys, datetime, urllib.request, urllib.parse
J = 'http://172.20.110.29:8080/job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/'
want = sys.argv[1] if len(sys.argv) > 1 else None
def ps(o): return {p['name']: p.get('value') for a in o.get('actions', []) if a and 'parameters' in a for p in a['parameters']}
d = json.load(urllib.request.urlopen(J + 'api/json?tree=' + urllib.parse.quote('builds[number,building,result,timestamp,actions[parameters[name,value]]]{0,15}'), timeout=30))
print('== 最近构建 ==')
for b in d['builds']:
    p = ps(b)
    if want and p.get('branch') != want: continue
    print(b['number'], datetime.datetime.fromtimestamp(b['timestamp']/1000).strftime('%m-%d %H:%M'),
          'RUNNING' if b['building'] else b['result'], p.get('branch'), 'config_source=%s' % p.get('config_source'))
q = json.load(urllib.request.urlopen('http://172.20.110.29:8080/queue/api/json', timeout=30))
items = [i for i in q['items'] if '导配置' in i['task'].get('name', '')]
items.sort(key=lambda i: i['id'])
print('== 队列（%d 个，按入队先后）==' % len(items))
for n, i in enumerate(items, 1):
    p = ps(i)
    print('#%d' % n, p.get('branch'), 'config_source=%s' % p.get('config_source'), i.get('why'))
