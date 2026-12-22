from slimfix import *
for t,r,old in zip(targets,['7d3f5ce3256','32d813029f2'],['3ffc5522337','7427a0a8965']):
 s0='client/Assets/Res/Unit/Animation/Xmas26HolyNightShip_anim.asset'
 model='client/'+next(p for p in fx if '/Ship/' in p)
 s1=model.rsplit('/',1)[0]+'/Anim/'+s0.split('/')[-1]
 versions=blobs(r,[s0,s0+'.meta',s1,s1+'.meta',model])
 assert s0 not in versions and s0+'.meta' not in versions
 guid=re.search(rb'^guid: (\w+)',versions[s1+'.meta'],re.M)[1]
 assert guid in versions[model] and versions[s1+'.meta']==git('show',old+':'+s0+'.meta')
 print(t,'anim-ref',guid,'guid count',len(git('grep','-l','^guid: '+guid.decode()+'$',r,'--','client/Assets/*.meta').splitlines()))
 print('old path mentions',s.run(['git','-C',R,'grep','-l',s0[7:],r,'--','client/Assets/*.cs','client/Assets/*.asset','client/Assets/*.txt'],capture_output=True).stdout[:160])
