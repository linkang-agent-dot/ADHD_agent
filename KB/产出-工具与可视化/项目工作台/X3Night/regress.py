from night import *
p=B/'flow_test.py';s=txt(p)
s=s.replace("if role=='numeric':v=dict(stem,status='pass',checks=[{'item':'奖励','basis':'样例','actual':'1','verdict':'一致'}])","if role in fixed.NAMES:v=dict(stem,status='pass',checks=[dict(item=k,basis='样例表:1001',actual='1=1',verdict='通过') for k in fixed.catalog()[role]])").replace("with TemporaryDirectory()", """def prepare(d,info):
 write(d/'checklist.json',fixed.catalog())
 write(d/'assets-check/scan.json',dict(sha=info['sha'],videos=[],staticVideos=[],unmatched=[]))
with TemporaryDirectory()""").replace("patch('night.sources'):","patch('night.sources'),patch('night.fixed.prep',side_effect=prepare):").replace('calls.call_count==4','calls.call_count==8')
write(p,s)
p=B/'test_night.py';s=txt(p).replace(" with patch('night.run_agent',side_effect=[OSError()", " write(d/'checklist.json',fixed.catalog())\n with patch('night.run_agent',side_effect=[OSError()").replace("dict(item='a',basis='b',actual='c',verdict='d')","dict(item=k,basis='样例来源',actual='1=1',verdict='通过') for k in fixed.catalog()['numeric']").replace("case(assess(d,'numeric',i,10)['attempt']==2","v=assess(d,'numeric',i,10);case(v['status']=='pass' and v['attempt']==2")
write(p,s)

