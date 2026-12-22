# 轮询 prod GM 审批执行结果：python poll_gm_detail.py <opid> [opid...]（每30s查detail，最多2h；returnInfo非空即打印）
import json,sys,time,urllib.request
a=json.load(open(r'C:/Users/linkang/.igame-auth.json',encoding='utf-8'))
ids=[int(x) for x in sys.argv[1:]]
def get(i):
    r=urllib.request.Request(f'https://webgw-cn.tap4fun.com/ark/gm-operate/detail?id={i}',headers={'authorization':'Bearer '+a['token'],'clientid':a['clientId'],'gameid':'1090','regionid':'201'})
    return json.loads(urllib.request.urlopen(r).read().decode())['data']['contents'][0].get('returnInfo')
done={}
for _ in range(240):
    for i in ids:
        if i in done: continue
        try: ri=get(i)
        except Exception as e: ri=None
        if ri: done[i]=ri; print(i,ri,flush=True)
    if len(done)==len(ids): break
    time.sleep(30)
print('DONE' if len(done)==len(ids) else 'TIMEOUT', done)
