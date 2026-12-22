from night import *
probe=get(B/'preflight/probe.json')
p=B/'simulation'/str(NOW().date());s=get(p/'snapshot.json');c=get(p/'config-index.json')
assert probe['channel'] and all(probe[r] for r in PROMPTS) and get(B/'scheduler/preflight.json')['code']==0 and all(x=='ok' for x in c['files'].values())
data={'day':s['day'],'title':'首轮预检 · 12月18日零点首验','sha':s['sha'][:11],'delivery':'文字、附件仅预检，未发送','source':(B/'preflight/summary.html').as_uri(),'rows':[dict(name='后台启动',status='pass',summary='Agy、Claude、Codex 均读回测试日期。'),dict(name='DF',status='pass',summary=f"只读抽查 {len(s['commits'])} 条提交，{len(c['files'])} 张配置表，非正式零点快照。"),dict(name='AWM',status='ready',summary=f"预检时空闲安卓设备 {probe['android']} 台，尚未借机。"),dict(name='真实验包',status='scheduled',summary='00:00 首次验包，04:00 检查可修项。未验不算通过。')]}
data['rows'][-1]['status']='planned'
write(B/'preflight/summary.html','<html lang=zh><meta charset=utf-8><title>X3 夜间流程预检</title><body style="font:18px/1.8 system-ui;max-width:800px;margin:7% auto;color:#14354b"><h1>X3 夜间流程 · 后台预检</h1><p>'+probe['time']+'　DF '+data['sha']+'</p>'+''.join('<p><b>'+r['name']+'</b>　'+r['summary']+'</p>' for r in data['rows'])+'<p>'+data['delivery']+'</p><p>周五晚并入 12 月 19 日 00:00 整包。周验收问题等本人反馈。</p></body></html>')
write(B/'latest.json',data)
p=B.parent/'view.htm';write(p,txt(p).replace("ready:'就绪'","ready:'就绪',planned:'首次待跑'"))
# Publish once from existing data without invoking notifications.
cache=B.parent/'cache.json';v=get(cache);assert v.get('now')
v['night']=data;write(cache,v)
write(B.parent/'项目看板.html',txt(p).replace('/*DATA*/',json.dumps(v,ensure_ascii=False).replace('<',r'\u003c')))

