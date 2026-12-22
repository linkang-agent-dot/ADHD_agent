from pathlib import Path
from night import B,txt,write,KB
import shutil
def edit(p,fn):
 s=txt(p);orig=B/'before'/('3review-'+p.name)
 if not orig.exists():shutil.copy2(p,orig)
 v=fn(s);assert v!=s
 compile(v,str(p),'exec');write(p,v)
def update(s):
 s=s.replace("from df import api","from df import api\nimport fixed")
 s=s.replace("if role=='numeric':return","if role in fixed.NAMES:return").replace("if role=='numeric':cmd","if role in fixed.NAMES:cmd")
 s=s.replace("prompt=COMMON+PROMPTS[role]","prompt=COMMON+(fixed.prompt(role) if role in fixed.NAMES else PROMPTS[role])")
 s=s.replace(" if role=='numeric':\n  index=", """ if role in fixed.NAMES:
  fixed.validate(d,role,v)
  gaps=get(d/'review-diffs.json').get('gaps',[])
  require(not gaps or st=='partial','变更证据不全，禁止全通过')
  index=""")
 s=s.replace(" if role=='code':"," if role=='code':")
 a=s.index(' changes=[]');b=s.index(" cache=get(B.parent",a)
 s=s[:a]+""" changes=[];diffs=[];gaps=[]
 for c in info['commits']:
  try:
   for page in range(1,11):
    rows=api(2859,'/repository/commits/'+c['sha']+'/diff',per_page=100,page=page)
    for d in rows:
     path=d['new_path'];body=d.get('diff','')
     if path.startswith('gdconfig/tsv/') and not '/i18n/' in path:changes.append({'path':path,'commit':c['sha'],'sample':safe(body)})
     if not path.lower().endswith(('.cs','.tsv','.lua','.prefab','.shader','.asset','.json','.txt','.py','.xml','.yaml','.yml','.proto','.bytes','.mp4','.meta')):continue
     if re.search(r'(?i)password|token|credentials|secret|private.key',path):gaps.append('敏感路径略过');continue
     if d.get('too_large') or d.get('collapsed') or len(body)>60000:gaps.append(path)
     if len(diffs)<2500:
      diffs.append(dict(sha=c['sha'],path=path,old=d.get('old_path'),deleted=d.get('deleted_file'),diff='\\n'.join(safe(line) for line in body[:60000].splitlines())))
     elif '超出2500文件' not in gaps:gaps.append('超出2500文件')
    if len(rows)<100:break
   else:gaps.append(c['sha'])
  except Exception:gaps.append(c['sha']);changes.append({'missing':c['sha']})
 write(folder/'changes.json',changes)
 write(folder/'review-diffs.json',dict(sha=info['sha'],files=diffs,gaps=gaps))
"""+s[b:]
 s=s.replace("('numeric','数值'),('repair','修复')","('code','代码'),('config','配置'),('numeric','数值'),('repair','修复')")
 s=s.replace(" for x in n.get('checks',[]):body+='<p>'+esc(' · '.join(safe(x.get(k,'')) for k in ('item','basis','actual','verdict')))+'</p>'", """ for role,name in fixed.NAMES.items():
  review=get(d/(role+'.json'));items=review.get('checks',[])
  rules=get(d/'checklist.json').get(role,{})
  if items:
   body+='<details><summary>'+name+' · '+str(len(items))+'/'+str(len(rules))+'</summary>'
   for x in items:
    body+='<p>'+esc(' · '.join([str(x['item']),rules.get(x['item'],''),x['verdict'],safe(x['actual']),safe(x['basis'])]))+'</p>'
   body+='</details>'
 if (d/'assets-check/结论.md').is_file():body+='<details><summary>资源检查</summary><pre style="white-space:pre-wrap">'+esc(txt(d/'assets-check/结论.md'))+'</pre></details>'""")
 s=s.replace("('check','agy','numeric')","('check','agy','code','config','numeric')").replace("['agy','numeric']+","['agy','code','config','numeric']+").replace("('agy','numeric','repair')","('agy','code','config','numeric','repair')")
 s=s.replace("with cf.ThreadPoolExecutor(2) as ex:\n  jobs=[ex.submit(assess,d,k,info,timeout) for k,timeout in [('numeric',3300),('agy',11100)]]","""with cf.ThreadPoolExecutor(4) as ex:
  jobs=[ex.submit(assess,d,'agy',info,11100)]
  try:
   fixed.prep(d,info)
   jobs.extend(ex.submit(assess,d,k,info,4900) for k in fixed.NAMES)
  except Exception as e:
   for k in fixed.NAMES:write(d/(k+'.json'),dict(status='blocked',summary=reason(e)))""")
 return s
edit(B/'night.py',update)
def weekly(s):
 insert="""
REVIEW=KB/'产出-工具与可视化/项目工作台/X3Night'
def fixed_prompt():
    text=(REVIEW/'固定三审清单.md').read_text(encoding='utf-8-sig')
    return '\\n每次强制执行以下三轮，按本次实际覆盖的分支核对。每个编号在 ===REPORT=== 内单独一行，格式 C01 | 通过/不通过/未核/不适用 | 表ID、路径行号、提交或明确排除原因。最多12条限制只针对去重后问题，不能省略检查条目。已知事故同类要横扫，缺图缺版本写未核。DF 资产机检见同版本 X3Night/runs 对应目录 assets-check，缺失或错版不得沿用。\\n'+text
def complete_review(body):
    ids=set(re.findall(r'\\*\\*([CKN]\\d+)\\*\\*',fixed_prompt()))
    rows=re.findall(r'(?m)^\\s*\\|?\\s*([CKN]\\d+)\\s*\\|\\s*(通过|不通过|未核|不适用)\\s*\\|\\s*([^\\r\\n|]{3,})',body)
    return len(ids)>=44 and len(rows)==len(ids) and set(x[0] for x in rows)==ids
"""
 s=s.replace('\ndef out_text(path):',insert+'\ndef out_text(path):')
 s=s.replace('prompt = PROMPT.format(since=since, today=today)','prompt = PROMPT.format(since=since, today=today) + fixed_prompt()')
 s=s.replace('    rep = OUT_DIR /','    valid = bool(m and complete_review(body))\n    if not valid: body="⚠️ 三审清单证据不完整，未通过验收，不推进扫描时间。\\n"+body\n    rep = OUT_DIR /')
 s=s.replace('    if m:\n        st["last"]','    if valid:\n        st["last"]').replace('    print(rep)\n','    print(rep)\n    if not valid:sys.exit(2)\n')
 return s
edit(KB/'方法论/tools/x3_commit_review_scan.py',weekly)

