from night import *
from tempfile import TemporaryDirectory
from unittest.mock import patch
from PIL import Image
import night
def fake(d,role,info,seconds):
 stem=dict(day=d.name,sha=info['sha'],summary='测试回执')
 if role in fixed.NAMES:v=dict(stem,status='pass',checks=[dict(item=k,basis='样例表:1001',actual='1=1',verdict='通过') for k in fixed.catalog()[role]])
 else:
  write(d/'build.txt',info['sha']+' test5101')
  import base64
  for n,c in [('a','blue'),('b','red'),('c','green')]:Image.new('RGB',(110,110),c).save(d/(n+'.png'))
  write(d/'report.html','<html><img src="data:image/png;base64,'+base64.b64encode((d/'a.png').read_bytes()).decode()+'"></html>')
  v=dict(stem,status='issues' if info['weekly'] else 'pass',built_sha=info['sha'],package='test5101',server='qa',device='mock',scope='weekly' if info['weekly'] else 'daily',report='report.html',build_record='build.txt',coverage={k:'样例' for k in ['投放','美术','本地化','数值','回归']},cases=[dict(id='A',status='pass',actual='a.png')])
  if info['weekly']:v['cases'].append(dict(id='B',status='bug',actual='b.png',expected='c.png',steps='模拟',basis='模拟',type='implementation',source='定稿',confirmed=True))
 validate(d,role,info,v);write(d/(role+'.json'),v);return v
def pre(d):
 i=dict(day=d.name,sha='a'*40,weekly=week(d.name),commits=[])
 write(d/'check.json',dict(status='pass',summary='预检模拟'));write(d/'snapshot.json',i);return i
def prepare(d,info):
 write(d/'checklist.json',fixed.catalog())
 write(d/'assets-check/scan.json',dict(sha=info['sha'],videos=[],staticVideos=[],unmatched=[]))
with TemporaryDirectory() as t,patch('night.NOW',return_value=dt.datetime(2026,12,18,0,0)),patch('night.assess',side_effect=fake) as calls,patch('night.notify',return_value=True) as notify_mock,patch('night.check',side_effect=pre),patch('night.context'),patch('night.sources'),patch('night.fixed.prep',side_effect=prepare):
 for day in ('2026-12-18','2026-12-19'):
  d=Path(t)/day;d.mkdir()
  assert bool(midnight(d))==week(day)
  assert bool(midnight(d))==week(day)
  assert not four(d)
  print(day,result(d,'repair'),calls.call_count,notify_mock.call_count)
  assert result(d,'repair')==('hold' if week(day) else 'clear')
 assert calls.call_count==8 and notify_mock.call_count==1
 d=Path(t)/'2026-12-20';d.mkdir()
 assert four(d) and result(d,'repair')=='blocked' and calls.call_count==8
 print('no stale fallback; all mock cases passed')

