"""Only run after explicit fd/leader handoff. No branch switching or DLL replacement."""
from pathlib import Path
import json,sys,subprocess,hashlib,re,time,urllib.request
sys.stdout.reconfigure(encoding='utf-8')
r=Path(__file__).parent;main=Path('C:/x3-project');setup=json.loads((r/'setup.json').read_text());wt=Path(setup['wt'])
lease=json.loads((r/'unity-lease.json').read_text(encoding='utf-8'))
assert lease.get('granted') is True and lease.get('session')=='01a1e214-594f-78f0-896f-df9e2101104b'
assert lease.get('handoff_from')in ['linkang-fd','fd','leader'],'Unity queue changed: wait for fd, not e3'
assert lease.get('handoff_evidence') and Path(lease['handoff_evidence']).is_file()
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from unity_bridge import Bridge
from x3_i18n_bytes import load
sha=lambda data:hashlib.sha256(data).hexdigest()
def stop():
 b=Bridge(port=6401,timeout=25)
 try:
  code='if(UnityEngine.Application.dataPath.Replace((char)92,(char)47)!="C:/x3-project/client/Assets")throw new System.Exception("Wrong shared project");UnityEditor.EditorApplication.isPlaying=false;return "graceful stop";'
  z=b.send({'type':'execute_code','params':{'action':'execute','safety_checks':False,'code':code}})
  assert z.get('result',{}).get('success'),z
 finally:b.close()
 for _ in range(30):
  try:
   req=urllib.request.Request('http://127.0.0.1:21891/invoke',data=json.dumps({'type':'UnityEditor.EditorApplication','member':'isPlaying','kind':'get'}).encode(),headers={'Content-Type':'application/json'})
   with urllib.request.urlopen(req,timeout=3)as response:state=json.load(response)
   if state.get('ok') and state.get('result') is False:return
  except OSError:pass
  time.sleep(1)
 raise RuntimeError('Graceful stop not confirmed; no files written')
def varint(value):
 out=bytearray()
 while value>=128:out.append((value&127)|128);value>>=7
 out.append(value);return bytes(out)
def field(number,value):
 if isinstance(value,str):value=value.encode('utf-8')
 return varint((number<<3)|2)+varint(len(value))+value
mode=sys.argv[1];receipt=r/'runtime-install.json';backup=r/'runtime-backup'
if mode=='apply':
 assert not receipt.exists() and not backup.exists()
 assert subprocess.check_output(['git','-C',str(main),'branch','--show-current'],encoding='utf-8').strip()=='local/df-20261114'
 patch=r/'host-hooks.patch'
 subprocess.run(['git','-C',str(main),'apply','--check',str(patch)],check=True)
 files=['client/Assets/Scripts/UI/Actv/FishingGame/'+name for name in ['UIActivityFishGame.cs','UIActivityFishGame.RarePresentation.cs','UIActivityFishGame.RarePresentation.cs.meta','FishingGameRarityWarning.cs','FishingGameRarityWarning.cs.meta']]
 plans={};original={}
 for rel in files:
  path=main/rel
  if path.name!='UIActivityFishGame.cs':
   assert not path.exists(),f'Existing source belongs to another owner: {path}'
   plans[path]=(wt/rel).read_bytes()
  original[path]=path.read_bytes()if path.exists()else None
 # 顺带回归!5701的已发布压码率视频，临时使用精确LFS对象，结束同样还原原文件。
 for video in json.loads((r/'videos.json').read_text(encoding='utf-8'))['videos']:
  path=main/video['relative'];data=Path(video['candidate']).read_bytes()
  assert sha(data)==video['oid']
  original[path]=path.read_bytes();plans[path]=data
 cache=main/'client/Assets/Res/Config/ProtoGen';items=json.loads((r/'done.json').read_text(encoding='utf-8'))
 for lang in 'cn en sp fr id de kr zh ru ua jp it pl po tr th'.split():
  path=cache/'i18n'/f'{lang}.bytes';old=load(path);raw=path.read_bytes()
  for item in items:
   assert item['key']not in old or old[item['key']]==item[lang],f'Existing runtime key conflict: {lang}/{item["key"]}'
  plans[path]=raw+b''.join(field(1,field(1,item['key'])+field(2,item[lang]))for item in items if item['key']not in old);original[path]=raw
 md5path=cache/'AllTableDataMd5.txt';original[md5path]=md5path.read_bytes();updated=original[md5path]
 for path,data in list(plans.items()):
  if path.suffix!='.bytes':continue
  key=path.relative_to(cache).as_posix().encode();updated,count=re.subn(rb'(?m)^'+re.escape(key)+rb' : [0-9a-fA-F]{32}',key+b' : '+hashlib.md5(data).hexdigest().encode(),updated)
  assert count==1,(key,count)
 plans[md5path]=updated
 backup.mkdir();meta={'files':{},'branch':'local/df-20261114','lease':lease,'complete':False}
 for index,(path,raw)in enumerate(original.items()):
  name=str(index)+'_'+path.name
  if raw is not None:(backup/name).write_bytes(raw)
  meta['files'][str(path)]={'before_sha':sha(raw)if raw is not None else None,'backup':name if raw is not None else None,'after_sha':None}
 receipt.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 stop()
 assert all((path.read_bytes()==raw)if raw is not None else not path.exists()for path,raw in original.items()),'Concurrent edit; install refused'
 subprocess.run(['git','-C',str(main),'apply',str(patch)],check=True)
 host=main/files[0];meta['files'][str(host)]['after_sha']=sha(host.read_bytes())
 receipt.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 for path,data in plans.items():
  path.write_bytes(data);meta['files'][str(path)]['after_sha']=sha(path.read_bytes())
  receipt.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 meta['complete']=True;receipt.write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
 for lang in 'cn en sp fr id de kr zh ru ua jp it pl po tr th'.split():
  actual=load(cache/'i18n'/f'{lang}.bytes');assert all(actual[x['key']]==x[lang]for x in items)
 print('Temporary source hooks and incremental 6-key x16 caches installed; receipt persisted. Refresh/recompile next, no DLL copy.')
elif mode=='restore':
 meta=json.loads(receipt.read_text(encoding='utf-8'));stop()
 for name,data in meta['files'].items():
  path=Path(name);path.resolve().relative_to((main/'client').resolve())
  if data['after_sha'] is not None:assert path.is_file()and sha(path.read_bytes())==data['after_sha'],f'Concurrent edit; preserve {path}'
  elif data['before_sha'] is not None:assert path.is_file()and sha(path.read_bytes())==data['before_sha'],f'Untouched source changed elsewhere; preserve {path}'
 for name,data in meta['files'].items():
  path=Path(name)
  if data['backup'] is not None:path.write_bytes((backup/data['backup']).read_bytes())
  elif data['after_sha'] is not None:path.unlink()
 restored={name:(sha(Path(name).read_bytes())==data['before_sha'] if data['before_sha']is not None else not Path(name).exists())for name,data in meta['files'].items()}
 assert all(restored.values());(r/'runtime-restored.json').write_text(json.dumps({'restored':restored,'all_byte_exact':True},ensure_ascii=False,indent=2),encoding='utf-8')
 print('All temporary sources and caches restored byte-for-byte; only our new files removed as required by handoff.')
else:raise ValueError('apply or restore required')
