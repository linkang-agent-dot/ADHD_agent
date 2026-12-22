from slimfix import *
mark='client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset'
ship=next(p for p in fx if '/Ship/' in p)
folder=ship.rsplit('/',1)[0]
assert Path(ship).stem==Path(folder).name
for t,r in zip(targets,['3ffc5522337','7427a0a8965']):
 w=wt(t)
 assert git('rev-parse',r)==s.check_output(['git','-C',w,'rev-parse','HEAD'])
 assert not s.check_output(['git','-C',w,'status','--porcelain'])
 run(w,'sparse-checkout','add','/'+mark)
 b=blobs(r,[layout,mark,'client/'+folder+'.meta'])
 guid=re.search(rb'^guid: (\w+)',b['client/'+folder+'.meta'],re.M)[1]
 assert guid not in b[mark] and b[layout].splitlines().count(ship.encode())==1
 assert b[mark].endswith(b'\n') and b[mark].count(b'    m_values:\n')==1
 v=b[mark].replace(b'    m_values:\n',b'    - '+guid+b'\n    m_values:\n')+b'    - guid: '+guid+b'\n      markType: 1\n'
 keys=re.findall(rb'^    - ([a-f0-9]{32})$',v,re.M)
 vals=re.findall(rb'^    - guid: (\w+)\n      markType: (\d+)',v,re.M)
 assert keys==[x for x,y in vals] and len(set(keys))==len(keys) and dict(vals)[guid]==b'1'
 (w/mark).write_bytes(v)
 (w/layout).write_bytes(b[layout].replace(ship.encode()+b'\n',b''))
 run(w,'diff','--check')
 run(w,'diff','--shortstat')
 print(t,len(keys),guid)
