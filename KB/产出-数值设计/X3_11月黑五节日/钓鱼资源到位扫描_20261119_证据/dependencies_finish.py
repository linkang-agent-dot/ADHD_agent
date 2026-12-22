import json,re,subprocess
from snapshot import ROOT,Snapshot,REPO
for label in ['df','audit']:
 p=ROOT/('dependencies_'+label+'.json');d=json.loads(p.read_text(encoding='utf-8'));s=Snapshot(label);pat=ROOT/('remaining_guids_'+label+'.txt');pat.write_text('\n'.join('guid: '+g for g in d['unresolved']),encoding='ascii')
 r=subprocess.run(['git','-C',str(REPO),'grep','-n','-F','-f',str(pat),s.sha,'--',':(glob)client/Packages/**/*.meta'],capture_output=True)
 if r.returncode not in [0,1]:raise RuntimeError(r.stderr.decode('utf-8','replace'))
 found={}
 for l in r.stdout.decode('utf-8').splitlines():
  m=re.match(r'[^:]+:(.+\.meta):\d+:guid: ([0-9a-f]{32})',l)
  if m:found[m.group(2)]=m.group(1)[:-5]
 for g,path in found.items():d['edges'].append({'guid':g,'path':path,'exists':subprocess.run(['git','-C',str(REPO),'cat-file','-e',s.sha+':'+path],capture_output=True).returncode==0,'blob':subprocess.check_output(['git','-C',str(REPO),'rev-parse',s.sha+':'+path]).decode().strip(),'refs':d['unresolved'].pop(g),'outside_Res':True})
 d['files']=sorted({x['path'] for x in d['edges']});p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(label,'outsideRes',found,'stillunresolved',d['unresolved']);s.close()
