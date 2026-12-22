"""Confirm only the observed normal installer for our running, registered tool job; no mirror takeover/settings."""
import base64,json,subprocess
from pathlib import Path
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');jobs=json.loads((E/'jobs.json').read_text(encoding='utf-8'))['jobs'];entry=jobs['16054'];assert entry['serial']=='DXQBB21C01200250' and not entry['released']
state=json.loads(subprocess.check_output([AWM,'status',entry['job'],'--json'],encoding='utf-8'));assert state['state']=='running' and state['device']['serial']==entry['serial']
code='''import subprocess,xml.etree.ElementTree as ET,re,json
serial="DXQBB21C01200250";adb="/Users/tap4fun/bin/adb"
r=subprocess.run([adb,"-s",serial,"shell","uiautomator","dump","/dev/tty"],capture_output=True,timeout=15)
raw=r.stdout.decode("utf-8","replace");start=raw.find("<?xml");end=raw.find("</hierarchy>")+len("</hierarchy>");assert start>=0 and end>start,raw[:200]
tree=ET.fromstring(raw[start:end]);nodes=list(tree.iter("node"));assert any("LW Original City Probe" in n.get("text","") for n in nodes),"Our tool title not visible; no input"
matches=[n for n in nodes if n.get("text")=="继续安装" and n.get("enabled")=="true"];assert len(matches)==1,"No unique normal installer confirmation; no input"
coords=[int(v) for v in re.findall(r"\\d+",matches[0].get("bounds",""))];assert len(coords)==4
x=(coords[0]+coords[2])//2;y=(coords[1]+coords[3])//2
subprocess.run([adb,"-s",serial,"shell","input","tap",str(x),str(y)],check=True,timeout=10)
print("OWN_INSTALL_CONFIRMED "+json.dumps({"serial":serial,"tool_title":"LW Original City Probe","button":"继续安装","settings_changed":False,"mirror_takeover":False}))
'''
encoded=base64.b64encode(code.encode()).decode();bootstrap='import base64;exec(base64.b64decode("'+encoded+'"))'
result=subprocess.run([AWM,'run','--no-source','--worker','mac13','--timeout','1m','--detach','--','python3','-c',bootstrap],capture_output=True,text=True,encoding='utf-8',errors='replace');(E/'normal_install_confirm_submit.txt').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8');print(result.stdout);print(result.stderr);raise SystemExit(result.returncode)
