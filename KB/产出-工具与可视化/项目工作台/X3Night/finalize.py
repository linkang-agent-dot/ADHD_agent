from night import *
p=B/'night.py';s=txt(p)
s=s.replace("15_000_000","48_000_000").replace("names=['ActvOnline__ActvOnline.tsv']", "names=['ActvOnline__ActvOnline.tsv','TimeCycle__TimeCycle.tsv','Pack__Pack.tsv','Reward__Reward.tsv','ItemObtain__ItemObtain.tsv','Item__Item.tsv']")
s=s.replace("if f['size']>48_000_000:return 'oversize'","if f['size']>48_000_000:return 'oversize'\n   require(f['commit_id']==info['sha'],'源文件提交不符')")
s=s.replace("write(d/'config-index.json',dict(files=result,omitted=names[32:]))","write(d/'config-index.json',dict(files=result,omitted=names[32:]))")
s=s.replace("if role=='numeric':\n  require", """if role=='numeric':
  index=get(d/'config-index.json')
  if index and (index['omitted'] or any(x!='ok' for x in index['files'].values())):require(st=='partial','配置清单不完整，需单独复核')
  require""")
s=s.replace("if info['weekly']:require(len(seen)", "if info['weekly']:require(len(seen)")
s=s.replace("if (d/'agy.json').exists():return result(d,'agy')!='pass' or result(d,'numeric')!='pass'", "if (d/'agy.json').exists():return any(result(d,k)!='pass' for k in ('check','agy','numeric'))")
s=s.replace("if bad or info['weekly']:", "if bad or info['weekly']:")
s=s.replace("require(not (d/'agy.running')", "require(not (d/'agy.running')")
s=s.replace("if action=='preflight':return smoke()", """if action=='preflight':
  try:rc=smoke()
  except Exception as e:
   write(B/'preflight/probe.json',dict(time=stamp(),error=reason(e)));rc=1
  if rc and NOW().hour==23:
   write(d/'precheck.json',dict(status='blocked',summary='23:25 执行端预检异常，见 X3Night/preflight/probe.json'))
   notify(d,'预检')
  return rc""")
s=s.replace("msg='X3 '+d.name", "msg='X3 '+d.name").replace("p=d/(kind+'.md');write(p,msg)","if kind=='预检':msg='X3 夜间预检异常，零点将再检查。可查 '+str(B/'preflight/probe.json')\n p=d/(kind+'.md');write(p,msg)")
s=s.replace("write(rec,v);write(d/'delivery.json',v)","write(rec,v)\n  if kind!='预检':write(d/'delivery.json',v)")
s=s.replace("if action=='feedback':\n  require","if action=='feedback':\n  require")
s=s.replace("if action=='repair':bad=four(d)","if action=='repair':bad=four(d)")
s=s.replace("if a.get('report')", """for x in get(d/'repair.json').get('results',[]):
  body+='<p>'+esc(' · '.join(safe(x.get(k,'')) for k in ('id','status','patch','test','note')))+'</p>'
 if a.get('report')""")
s=s.replace('可读历史 x3-apk-mono 的 OTA 分发记录作线索','参考 KB/产出-验证报告/X3_圣诞dev_festival_AWM验收方案_20261211/index.html 及 5098 真机报告；用 test-env-prepare-x3/scripts/jenkins_api.py 对 x3-apk-mono 先查当前活动构建和 OTA 结果，只在确认为当前流程且有认证时按实际配置调用，不能仅凭历史参数触发')
s=s.replace("if result(d,", "if result(d,")
write(p,s)
p=B/'deliver.py';write(p,txt(p).replace("'异常.md','修复.md'","'异常.md','预检.md','修复.md'"))
p=RULE;shutil.copy2(p,B/'before'/p.name)
write(p,txt(p).replace('流程设计，尚未启用新增调度','2026-12-17 已启用本机调度，说明见 X3Night/运行说明.md，真实夜验待首轮核实').replace('尚未启用定时任务','已按下述时间注册本机定时任务'))
p=Path(r'C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\R2\night.py')
v=txt(p);shutil.copy2(p,B/'before/R2-night.py')
assert 'if a.returncode==0 and' in v
v=v[:v.index(" if a.returncode==0 and")]+""" import json
 report=d/'结果.md'
 evidence=json.loads((d/'gui-evidence.json').read_text(encoding='utf-8-sig')) if (d/'gui-evidence.json').exists() else {}
 ok=(a.returncode==0 and report.exists() and '验收通过' in report.read_text(encoding='utf-8-sig') and not any(t in report.read_text(encoding='utf-8-sig') for t in ['未通过','阻塞','未验']) and len(evidence.get('views') or [])>=7 and any(x.stat().st_size>0 for x in (d/'交付').glob('*.mp4')))
 print('业务通过' if ok else '业务未通过',file=f)
 if ok:(d/'业务验收通过.txt').touch()
 sys.exit(0 if ok else (a.returncode or 2))
"""
compile(v,str(p),'exec');write(p,v)
write(p.parent/'业务结论.json',{'day':'2026-12-16','status':'blocked','process_exit':0,'note':'历史执行结束.txt 仅为进程结束。七页无实机证据，无成片。未改动历史任务返回码。'})

