"""Capture our running job's game only after fresh native-UI and lease checks.

Raw UI/account text stays in memory. Metadata retains only package/surface fields.
"""
import argparse,json,os,subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
ap=argparse.ArgumentParser(__doc__)
for name in ['job','serial','package']:ap.add_argument('--'+name,required=True)
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args()
allowed_roots=[Path('D:/gamelab_cache').resolve(),Path('C:/ADHD_agent/KB/竞品节日限定知识库/真机验证').resolve()]
assert args.out.suffix.lower()=='.png' and any(args.out.resolve().is_relative_to(p) for p in allowed_roots)
assert not args.out.exists()
awm=str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe')
def call(*argv):
    return subprocess.run([awm,*argv],capture_output=True,encoding='utf-8',check=True).stdout
def owner_check():
    status=json.loads(call('status',args.job,'--json'))
    assert status['state']=='running' and status['device']['serial']==args.serial,'Our job no longer owns this phone'
    devices=json.loads(call('devices','--json'));device=next(x for x in devices if x['serial']==args.serial)
    active=device.get('job',device.get('jobId'))
    if isinstance(active,dict):active=active.get('id',active.get('jobId'))
    assert device['status']=='busy' and active==args.job,'Current device lease changed; no capture'
owner_check()
data=json.loads(call('device','ui',args.serial,'--json'))
packages=set();surface=[];risky=False
def walk(value):
    global risky
    if isinstance(value,dict):
        normalized={str(k).lower().replace('_','').replace('-',''):v for k,v in value.items()}
        package=normalized.get('package',normalized.get('packagename'))
        if isinstance(package,str) and package:packages.add(package)
        password=normalized.get('password',normalized.get('ispassword'))
        if password is True or str(password).lower()=='true':risky=True
        for key in ['text','contentdesc']:
            if '@' in str(normalized.get(key,'')):risky=True
        rid=normalized.get('resourceid',normalized.get('resourceidentifier'))
        if rid==args.package+':id/unitySurfaceView':
            surface.append({'resource-id':rid,'package':package,'class':normalized.get('class',normalized.get('classname')),'bounds':normalized.get('bounds')})
        for v in value.values():walk(v)
    elif isinstance(value,list):
        for v in value:walk(v)
    elif isinstance(value,str) and ('<hierarchy' in value or value.startswith('<?xml')):
        start=value.find('<?xml') if '<?xml' in value else value.find('<hierarchy')
        end=value.find('</hierarchy>')+len('</hierarchy>')
        if end>=len('</hierarchy>'):
            tree=ET.fromstring(value[start:end])
            for node in tree.iter('node'):walk(node.attrib)
walk(data)
safe=args.package in packages and packages.issubset({args.package,'com.android.systemui'}) and not risky
dimensions={k:data.get(k) for k in ['deviceWidth','deviceHeight','videoWidth','videoHeight','rotation']} if isinstance(data,dict) else {}
meta={'job':args.job,'package':args.package,'serial':args.serial,'native_surface':surface,'packages':sorted(packages),'privacy_check_safe':safe,'risky_native_fields':risky,'root_schema':list(data) if isinstance(data,dict) else type(data).__name__,'dimensions':dimensions}
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.with_suffix('.meta.json').write_bytes((json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
if safe:
    owner_check()
    call('device','screenshot',args.serial,'--out',str(args.out))
print(json.dumps({'safe':safe,'packages':sorted(packages),'captured':safe,'image':str(args.out) if safe else None,'schema':meta['root_schema'],'dimensions':dimensions},ensure_ascii=False))
