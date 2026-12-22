from night import *
p=B/'night.py';s=txt(p)
s=s.replace(" if role in fixed.NAMES:\n  fixed.validate(d,role,v)"," if role in fixed.NAMES:\n  fixed.validate(d,role,v)")
s=s.replace("   if role in fixed.NAMES:write(d/(role+'.draft.json'),v)","   if role in fixed.NAMES:\n    write(d/(role+'.draft.json'),v)\n    fixed.normalize(d,role,v)")
s=s.replace(" if index and (index['omitted']", " if role!='code' and index and (index['omitted']")
s=s.replace(" for role,name in fixed.NAMES.items():\n  review=", """ gaps=get(d/'review-diffs.json').get('gaps',[])
 if gaps:body+='<details><summary>差异未完整覆盖 · '+str(len(set(gaps)))+' 个文件或提交</summary>'+''.join('<p>'+esc(safe(x))+'</p>' for x in sorted(set(gaps)))+'</details>'
 for role,name in fixed.NAMES.items():
  review=""")
s=s.replace(" data=panel(d);a=get(d/'agy.json');n=get(d/'numeric.json')"," data=panel(d);a=get(d/'agy.json')\n if d.parent==B/'trial':data['rows']=[x for x in data['rows'] if x['key'] in fixed.NAMES]")
s=s.replace("(' 周整包 R0' if data['weekly'] else ' 日验')","(' DF 三审试跑' if d.parent==B/'trial' else (' 周整包 R0' if data['weekly'] else ' 日验'))")
s=s.replace(" if d.parent==ROOT:\n  data['source']", """ if d.parent==B/'trial':
  data.update(title='三审试跑 · 非零点实包',delivery='本次不发送')
 if d.parent==ROOT:
  data['source']""")
s=s.replace("if role=='numeric':","if role=='numeric':")
s=s.replace("  v=get(d/(k+'.json'));st=result(d,k)","  v=get(d/(k+'.json'));st=result(d,k)\n  if k in fixed.NAMES and v.get('checks'):v['summary']=str(len(v['checks']))+' 条 · '+str(sum(x.get('verdict')=='不通过' for x in v['checks']))+' 项不通过 · '+str(sum(x.get('verdict')=='未核' for x in v['checks']))+' 项未核。'+str(v.get('summary',''))")
s=s.replace("from df import api\nimport fixed","from df import api\nimport fixed")
write(p,s)
p=B/'fixed.py';s=txt(p)
s+="""
def normalize(d,role,v):
 # Only downgrade. Missing entries or malformed IDs still fail validation.
 from night import get
 if v.get('status') not in ('issues','pass'):return
 gaps=get(d/'review-diffs.json').get('gaps',[])
 idx=get(d/'config-index.json')
 if gaps or (role!='code' and idx and (idx.get('omitted') or any(a!='ok' for a in idx['files'].values()))) or (role=='config' and get(d/'history-rules/index.json').get('expired')):
  v['status']='partial';v['summary']='部分证据缺失，需复核。'+v.get('summary','')
"""
write(p,s)

