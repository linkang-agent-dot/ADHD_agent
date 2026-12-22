from night import *
from unittest.mock import patch
from PIL import Image
from tempfile import TemporaryDirectory
import night
def case(cond,msg):
 assert cond,msg
 print('OK',msg)
def reject(fn,msg):
 try:fn()
 except (ValueError,FileNotFoundError):case(True,msg);return
 raise AssertionError(msg)
with TemporaryDirectory() as tmp:
 root=Path(tmp);d=root/'2026-12-18';d.mkdir();sha='1'*40
 i=dict(day=d.name,sha=sha,weekly=False)
 for n,c in [('a','red'),('b','blue')]:Image.new('RGB',(120,120),c).save(d/(n+'.png'))
 write(d/'build.txt',sha+' 5101');write(d/'report.html','<html><img src="data:image/png;base64,iVBORw0KGgo="></html>')
 v=dict(day=d.name,sha=sha,built_sha=sha,scope='daily',package='5101',device='test',server='QA',coverage={x:'已查' for x in ['投放','本地化','美术','数值','回归']},summary='验收',status='pass',report='report.html',build_record='build.txt',cases=[dict(id='a',status='pass',actual='a.png')])
 validate(d,'agy',i,v);case(True,'日验通过')
 reject(lambda:validate(d,'agy',i,dict(v,built_sha='bad')),'错包阻断')
 reject(lambda:validate(d,'agy',i,dict(v,day='2026-12-17')),'前夜阻断')
 reject(lambda:validate(d,'agy',i,dict(v,cases=[dict(id='a',status='pending')])),'漏测阻断')
 reject(lambda:validate(d,'agy',i,dict(v,cases=[dict(id='a',status='pass',actual='missing')])),'缺图阻断')
 case(not week(d.name) and week('2026-12-19'),'周五晚进入周六整包')
 bug=dict(id='a',status='bug',actual='a.png',expected='b.png',source='定稿',basis='a',steps='b',confirmed=True,type='implementation')
 a=dict(v,status='issues',cases=[bug]);validate(d,'agy',i,a)
 case(len(eligible(i,a))==1 and not eligible(dict(i,weekly=True),a),'单功能与周末隔离')
 case(not eligible(dict(i,weekly=True),a,['B']) and eligible(dict(i,weekly=True),a,['a']),'本人范围')
 reject(lambda:validate(d,'agy',i,dict(a,cases=[dict(bug,expected='a.png')])),'同图拒绝')
 reject(lambda:repair(d),'没有日报不动代码')
 write(d/'snapshot.json',i);write(d/'agy.json',v)
 case(repair(d)['status']=='clear','日验无待修')
 with patch('night.notify',return_value=True) as send:
  case(watch(d) and send.called,'遗漏数值报告报警')
 with patch('night.run_agent',return_value=dict(i,status='pass',summary='无凭据')):
  case(assess(d,'agy',i,1)['status']=='blocked','进程退出成功但缺证据')
 with patch('night.run_agent',return_value=dict(i,status='blocked',summary='环境阻塞')):
  case(assess(d,'agy',i,1)['status']=='blocked','环境失败不算通过')
 write(d/'checklist.json',fixed.catalog())
 with patch('night.run_agent',side_effect=[OSError(),dict(i,status='pass',summary='数值',checks=[dict(item=k,basis='样例来源',actual='1=1',verdict='通过') for k in fixed.catalog()['numeric']])]),patch('night.time.sleep'):
  v=assess(d,'numeric',i,10);case(v['status']=='pass' and v['attempt']==2,'瞬态重试')
 with lock(d/'t') as l1,lock(d/'t') as l2:case(l1 and not l2,'并发互斥')

