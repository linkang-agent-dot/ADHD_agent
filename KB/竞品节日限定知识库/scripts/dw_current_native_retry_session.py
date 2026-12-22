"""One already-leased Android DW retry; execute ONLY inside its AWM device job.

Example remote command (root stages the original signed APK set beforehand):
  python3 dw_current_native_retry_session.py --serial "$ANDROID_SERIAL" \
    --version-code EXPECTED --seconds 900 --apks-dir .

No AWM CLI/API, downloads, account input, network/other-app settings changes or reinstall.
Exit 0 means the safe protocol ended, NOT that the game loaded: inspect result
and cleanup JSON. Safe handled blocks avoid AWM's automatic failure screenshots.
Root should omit --device-keep-apps so worker-owned cleanup remains a fallback
on SIGKILL. The runner itself cannot guarantee finally after SIGKILL/host loss.
"""
import argparse,hashlib,json,os,re,signal,struct,subprocess,threading,time,uuid
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime
from pathlib import Path

PACKAGE='com.readygo.dark.gp'
STOP=threading.Event()

class SafetyStop(Exception):
    def __init__(self,code):self.code=code;super().__init__(code)

def now():return datetime.now().astimezone().isoformat()
def save(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def apk_public_manifest(path):
    """Read only public root package/version/split, without external APK tools."""
    with zipfile.ZipFile(path) as z:
        info=z.getinfo('AndroidManifest.xml')
        if info.file_size>16*1024*1024:raise SafetyStop('apk_manifest_too_large')
        data=z.read(info)
    if data.lstrip().startswith(b'<'):
        attrs=ET.fromstring(data).attrib;android='{http://schemas.android.com/apk/res/android}'
        attrs={'package':attrs.get('package'),'versionCode':attrs.get(android+'versionCode'),'versionCodeMajor':attrs.get(android+'versionCodeMajor',0),'split':attrs.get('split')}
    else:
        if struct.unpack_from('<H',data)[0]!=3:raise SafetyStop('unsupported_apk_manifest')
        strings=[];pos=struct.unpack_from('<H',data,2)[0];attrs=None
        while pos+8<=len(data):
            kind,header,size=struct.unpack_from('<HHI',data,pos)
            if size<8 or pos+size>len(data):raise SafetyStop('invalid_binary_manifest_chunk')
            if kind==1:
                count,_,flags,start,_=struct.unpack_from('<IIIII',data,pos+8);offsets=struct.unpack_from('<'+'I'*count,data,pos+header);utf8=bool(flags&0x100)
                def length(offset):
                    if utf8:
                        v=data[offset];return (((v&127)<<8)|data[offset+1],offset+2) if v&128 else (v,offset+1)
                    v=struct.unpack_from('<H',data,offset)[0];return (((v&32767)<<16)|struct.unpack_from('<H',data,offset+2)[0],offset+4) if v&32768 else (v,offset+2)
                for offset in offsets:
                    n,p=length(pos+start+offset)
                    if utf8:n,p=length(p)
                    strings.append(data[p:p+n*(1 if utf8 else 2)].decode('utf-8' if utf8 else 'utf-16-le'))
            elif kind==0x102:
                _,name,attribute_start,attribute_size,count=struct.unpack_from('<IIHHH',data,pos+16)
                if strings[name]=='manifest':
                    attrs={}
                    for i in range(count):
                        offset=pos+16+attribute_start+i*attribute_size;_,name,raw=struct.unpack_from('<III',data,offset);value_type=data[offset+15];value=struct.unpack_from('<I',data,offset+16)[0]
                        if raw!=0xffffffff:v=strings[raw]
                        elif value_type==3:v=strings[value]
                        elif value_type in [0x10,0x11,0x12]:v=value
                        else:continue
                        attrs[strings[name]]=v
                    break
            pos+=size
        if attrs is None:raise SafetyStop('apk_root_manifest_missing')
    if attrs.get('package')!=PACKAGE:raise SafetyStop('apk_package_not_DW')
    def number(value):return int(value,16 if value.lower().startswith('0x') else 10) if isinstance(value,str) else int(value)
    version=number(attrs.get('versionCode',0))+(number(attrs.get('versionCodeMajor',0))<<32)
    return {'package':PACKAGE,'versionCode':version,'split':attrs.get('split')}

class Session:
    def __init__(self,args):
        self.args=args;self.parent=os.getppid();self.main_thread=threading.get_ident();self.job=os.environ.get('AWM_JOB_ID','');self.adb=os.environ.get('AWM_ADB','');self.serial=args.serial;self.identity=None;self.installed=False;self.preexisting=None;self.install_attempted=False;self.actions=[];self.observation_deadline=None
        self.tag=args.tag or ('dw_current_'+datetime.now().strftime('%Y%m%dT%H%M%S')+'_'+uuid.uuid4().hex[:10]);self.out=args.out/self.tag;self.stop_file=args.stop_file or self.out/'STOP_REQUESTED';self.result={'package':PACKAGE,'serial':self.serial,'origin_job':self.job,'tag':self.tag,'started_at':now(),'preexisting_target':None,'install_attempts':0,'network_or_preexisting_settings_changes':False,'owned_target_notification_denial_allowed':True,'raw_native_UI_written':False}
    def owned(self):
        return threading.get_ident()==self.main_thread and os.getppid()==self.parent and self.parent>1 and bool(self.job) and os.environ.get('AWM_JOB_ID')==self.job and os.environ.get('ANDROID_SERIAL')==self.serial and os.environ.get('AWM_DEVICE_SERIAL',self.serial)==self.serial
    def guard(self,cleanup=False):
        if not self.owned():raise SafetyStop('parent_or_device_job_authority_changed')
        if not cleanup and (STOP.is_set() or self.stop_file.exists()):raise SafetyStop('safe_cancel_requested')
        if not cleanup and self.observation_deadline is not None and time.monotonic()>=self.observation_deadline:raise SafetyStop('observation_window_elapsed')
    def command(self,*args,timeout=30,cleanup=False,check=True):
        self.guard(cleanup);process=subprocess.Popen([self.adb,'-s',self.serial,*args],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE);deadline=time.monotonic()+timeout
        try:
            while True:
                self.guard(cleanup)
                if time.monotonic()>=deadline:raise SafetyStop('bounded_adb_timeout')
                try:stdout,stderr=process.communicate(timeout=.25);break
                except subprocess.TimeoutExpired:pass
            self.guard(cleanup)
            if check and process.returncode:raise SafetyStop('adb_command_failed')
            return process.returncode,stdout
        except BaseException:
            if process.poll() is None:process.kill()
            process.communicate();raise
    def wait(self,seconds):
        deadline=time.monotonic()+seconds
        while time.monotonic()<deadline:self.guard();STOP.wait(min(.25,max(0,deadline-time.monotonic())))
    def package_present(self,cleanup=False):
        _,raw=self.command('shell','pm','path',PACKAGE,check=False,cleanup=cleanup)
        return any(line.startswith(b'package:') for line in raw.splitlines())
    def public_identity(self,cleanup=False):
        _,raw=self.command('shell','dumpsys','package',PACKAGE,cleanup=cleanup);text=raw.decode('utf-8',errors='replace');identity={}
        for name,pattern in {'versionCode':r'\bversionCode=(\d+)','firstInstallTime':r'firstInstallTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)','lastUpdateTime':r'lastUpdateTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)'}.items():
            m=re.search(pattern,text)
            if not m:raise SafetyStop('public_install_identity_missing')
            identity[name]=int(m[1]) if name=='versionCode' else m[1]
        version_name=re.search(r'\bversionName=(\S+)',text)
        if version_name:identity['versionName']=version_name[1]
        _,zone=self.command('shell','date','+%z',cleanup=cleanup);zone=zone.decode('ascii',errors='strict').strip()
        if not re.fullmatch(r'[+-]\d{4}',zone):raise SafetyStop('device_timezone_unverified')
        for name in ['firstInstallTime','lastUpdateTime']:datetime.strptime(identity[name]+zone,'%Y-%m-%d %H:%M:%S%z')
        identity.update(package=PACKAGE,serial=self.serial,zone=zone,original_job=self.job,origin_job=self.job,job=self.job,original_absent=True,install_success=True)
        return identity
    def ui(self):
        _,raw=self.command('exec-out','uiautomator','dump','/dev/tty',timeout=25);start=raw.find(b'<?xml');start=raw.find(b'<hierarchy') if start<0 else start;end=raw.find(b'</hierarchy>')
        if start<0 or end<0:raise SafetyStop('native_tree_unavailable_no_capture')
        return ET.fromstring(raw[start:end+len(b'</hierarchy>')])
    def optional_public_actions(self):
        tree=self.ui();labels=' '.join(n.get('text','') for n in tree.iter('node')).lower();controllers={n.get('package','') for n in tree.iter('node') if n.get('package','').endswith('permissioncontroller')}
        if controllers and ('notification' in labels or '通知' in labels) and any(name in labels for name in ['dark war','darkwar']):
            matches=[n for n in tree.iter('node') if n.get('resource-id') in {p+':id/permission_deny_button' for p in controllers} and n.get('enabled')=='true' and n.get('clickable')=='true']
            if len(matches)==1:self.tap_current(matches[0],'deny_this_DW_notification');self.wait(1)
        tree=self.ui();rid='com.google.android.gms.optional_games:id/signin_cancel_button';matches=[n for n in tree.iter('node') if n.get('resource-id')==rid and n.get('enabled')=='true' and n.get('clickable')=='true']
        if len(matches)==1:self.tap_current(matches[0],'cancel_optional_Google_games_signin');self.wait(1)
    def tap_current(self,node,action):
        values=[int(v) for v in re.findall(r'\d+',node.get('bounds',''))]
        if len(values)!=4 or values[2]<=values[0] or values[3]<=values[1]:raise SafetyStop('public_selector_bounds_invalid')
        self.command('shell','input','tap',str((values[0]+values[2])//2),str((values[1]+values[3])//2));self.actions.append({'action':action,'resource_id':node.get('resource-id'),'bounds':node.get('bounds'),'at':now()})
    def safe_ui(self,tree):
        packages={n.get('package','') for n in tree.iter('node') if n.get('package')};risky=False
        for n in tree.iter('node'):
            if n.get('password')=='true':risky=True
            for key in ['text','content-desc','hint','resource-id']:
                value=n.get(key,'').lower()
                if '@' in value or any(word in value for word in ['password','email','e-mail','邮箱','密码','密碼']):risky=True
        safe=PACKAGE in packages and packages.issubset({PACKAGE,'com.android.systemui'}) and not risky
        return safe,{'packages':sorted(packages),'risky_native_fields':risky,'native_surface':[{'resource_id':n.get('resource-id'),'class':n.get('class'),'package':n.get('package'),'bounds':n.get('bounds')} for n in tree.iter('node') if n.get('resource-id')==PACKAGE+':id/unitySurfaceView']}
    def foreground(self):
        _,raw=self.command('shell','dumpsys','activity','activities');text=raw.decode('utf-8',errors='replace')
        for line in text.splitlines():
            if re.search(r'(?:topResumedActivity|mResumedActivity|mFocusedApp)',line,re.I):
                match=re.search(r'\b([a-zA-Z][a-zA-Z0-9_.]+)/[a-zA-Z0-9_.$]+',line)
                if match:return match[1]
        return None
    def initial_capture(self,launched_at):
        safe,meta=self.safe_ui(self.ui());focus=self.foreground();meta.update(foreground_package=focus,captured=False,raw_UI_saved=False)
        if safe and focus==PACKAGE:
            _,png=self.command('exec-out','screencap','-p');after,after_meta=self.safe_ui(self.ui())
            if after and self.foreground()==PACKAGE and png.startswith(b'\x89PNG\r\n\x1a\n'):
                name='initial_tplus'+str(int(time.monotonic()-launched_at))+'_'+uuid.uuid4().hex[:8]+'.png';path=self.out/name
                with path.open('xb') as stream:stream.write(png)
                meta.update(captured=True,image=str(path),width=struct.unpack_from('>I',png,16)[0],height=struct.unpack_from('>I',png,20)[0],step_tag=path.stem)
            else:meta.update(privacy_transition_blocked=True,packages=after_meta['packages'])
        save(self.out/'initial_capture_policy.json',meta);return meta
    def inputs(self):
        base=self.args.apks_dir.resolve();manifest=self.args.sha_manifest or base/'apk-inputs.sha256';files=[];names=set()
        for line in manifest.read_text(encoding='ascii').splitlines():
            if not line.strip():continue
            m=re.fullmatch(r'([0-9a-fA-F]{64})\s+[ *]?(.+)',line)
            if not m:raise SafetyStop('invalid_apk_sha_manifest')
            name=m[2]
            if Path(name).name!=name or not name.endswith('.apk') or name in names:raise SafetyStop('unsafe_apk_manifest_name')
            path=(base/name).resolve()
            if path.parent!=base or not path.is_file() or sha(path)!=m[1].lower():raise SafetyStop('apk_source_SHA_mismatch')
            public=apk_public_manifest(path)
            if public['versionCode']!=self.args.version_code:raise SafetyStop('apk_public_version_code_mismatch')
            names.add(name);files.append({'name':name,'path':str(path),'sha256':m[1].lower(),'bytes':path.stat().st_size,**public})
        if not files or names!={p.name for p in base.glob('*.apk')}:raise SafetyStop('apk_set_not_exactly_manifest')
        save(self.out/'apk_source_public_identity.json',{'package':PACKAGE,'versionCode':self.args.version_code,'manifest':str(manifest),'manifest_sha256':sha(manifest),'files':files,'repacked_or_resigned':False,'signature_scope':'Selected original input bytes verified; Android installer performs APK signature verification. No independent certificate allowlist claimed.'});return [r['path'] for r in files]
    def cleanup(self):
        receipt={'package':PACKAGE,'serial':self.serial,'original_job':self.job,'preexisting_target':self.preexisting,'installed_by_this_session':self.installed,'force_stopped':False,'uninstalled':False,'identity_changed':False,'cleanup_at':now(),'other_packages_or_settings_mutated':False}
        try:
            if self.preexisting:receipt['status']='preexisting_target_preserved_no_start_no_stop_no_uninstall'
            elif not self.installed or self.identity is None:receipt['status']='no_proven_owned_install_no_stop_no_uninstall'
            elif not self.owned():receipt['status']='parent_or_job_guard_lost_no_ADB_cleanup';receipt['requires_worker_owned_cleanup_fallback']=True
            elif not self.package_present(cleanup=True):receipt.update(status='owned_target_already_absent',absent_after=True)
            else:
                live=self.public_identity(cleanup=True);fields=['package','serial','versionCode','firstInstallTime','lastUpdateTime','zone','original_job'];same=all(live[k]==self.identity[k] for k in fields);receipt.update(public_identity_before_cleanup=live,exact_identity_verified=same)
                if not same:receipt.update(status='installation_identity_changed_preserved',identity_changed=True)
                else:
                    self.command('shell','am','force-stop',PACKAGE,cleanup=True);receipt['force_stopped']=True;again=self.public_identity(cleanup=True)
                    if not all(again[k]==self.identity[k] for k in fields):receipt.update(status='identity_changed_before_uninstall_preserved',identity_changed=True)
                    else:
                        code,raw=self.command('uninstall',PACKAGE,timeout=60,cleanup=True,check=False);absent=not self.package_present(cleanup=True);ok=code==0 and any(x.strip()==b'Success' for x in raw.splitlines()) and absent;receipt.update(status='owned_target_removed' if ok else 'owned_uninstall_unconfirmed',uninstalled=ok,absent_after=absent,uninstall_exit=code)
        except BaseException as exc:receipt.update(status='cleanup_blocked_requires_owner_followup',error_type=type(exc).__name__)
        save(self.out/'cleanup.json',receipt);print('DW_RETRY_CLEANUP '+json.dumps(receipt),flush=True);return receipt
    def run(self):
        if not re.fullmatch(r'[A-Za-z0-9_.:-]+',self.serial) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,100}',self.tag):
            print('DW_RETRY_BLOCKED '+json.dumps({'status':'invalid_serial_or_step_tag','device_touched':False}),flush=True);return 0
        if not self.out.resolve().is_relative_to(Path.cwd().resolve()) or self.out.exists():
            print('DW_RETRY_BLOCKED '+json.dumps({'status':'fresh_workspace_relative_output_required','device_touched':False}),flush=True);return 0
        self.out.mkdir(parents=True,exist_ok=False)
        print('DW_RETRY_STARTED '+json.dumps({'package':PACKAGE,'serial':self.serial,'origin_job':self.job,'tag':self.tag,'result':str(self.out/'result.json'),'cleanup':str(self.out/'cleanup.json')}),flush=True)
        try:
            self.guard()
            if not self.adb or not Path(self.adb).is_file():raise SafetyStop('AWM_ADB_unavailable')
            if self.args.origin_job and self.args.origin_job!=self.job:raise SafetyStop('origin_job_mismatch')
            _,state=self.command('get-state')
            if state.strip()!=b'device':raise SafetyStop('target_device_not_ready')
            self.preexisting=self.package_present();self.result['preexisting_target']=self.preexisting;save(self.out/'preflight.json',self.result)
            if self.preexisting:raise SafetyStop('preexisting_target_not_started_or_overwritten')
            apks=self.inputs();self.install_attempted=True;self.result['install_attempts']=1;save(self.out/'preflight.json',self.result)
            code,raw=self.command('install-multiple' if len(apks)>1 else 'install',*apks,timeout=300,check=False)
            if code or not any(x.strip()==b'Success' for x in raw.splitlines()):raise SafetyStop('single_install_attempt_failed_no_retry')
            self.installed=True;self.identity=self.public_identity();self.identity.update(recorded_at=now(),expected_version_code=self.args.version_code,tag=self.tag);save(self.out/'installation_identity.json',self.identity)
            if self.identity['versionCode']!=self.args.version_code:raise SafetyStop('installed_public_version_mismatch_no_launch')
            _,raw=self.command('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER',PACKAGE);components=[s.strip() for s in raw.decode('ascii',errors='ignore').splitlines() if re.fullmatch(re.escape(PACKAGE)+r'/[A-Za-z0-9_.$]+',s.strip())]
            if len(components)!=1:raise SafetyStop('normal_launcher_unresolved')
            self.command('shell','am','start','-W','-n',components[0],timeout=40);launched=time.monotonic();deadline=launched+self.args.seconds;self.observation_deadline=deadline;self.result.update(launcher=components[0],launched_at=now());self.wait(15);self.optional_public_actions();save(self.out/'permitted_native_actions.json',self.actions);capture=self.initial_capture(launched)
            ready={'package':PACKAGE,'serial':self.serial,'origin_job':self.job,'tag':self.tag,'status':'READY_GAME_ONLY' if capture['captured'] else 'READY_NO_CAPTURE_PRIVACY_OR_NOT_GAME','installation_identity':str(self.out/'installation_identity.json'),'capture_policy':str(self.out/'initial_capture_policy.json'),'image':capture.get('image'),'observation_remaining_seconds':max(0,int(deadline-time.monotonic())),'stop_file':str(self.stop_file),'cleanup_file':str(self.out/'cleanup.json'),'safe_manual_control':'Root uses existing lease-checking safe capture/tap on the fresh visible game UI; this runner performs no game input or account login.'};save(self.out/'READY.json',ready);print('DW_RETRY_READY '+json.dumps(ready),flush=True)
            while time.monotonic()<deadline:self.wait(min(.5,max(0,deadline-time.monotonic())))
            self.result['status']='controlled_observation_ended'
        except SafetyStop as exc:self.result.update(status=exc.code,handled_safely=True)
        except BaseException as exc:self.result.update(status='runner_internal_error_no_raw_output',error_type=type(exc).__name__)
        finally:
            self.result.update(finished_at=now(),install_attempted=self.install_attempted,installed_by_this_session=self.installed);save(self.out/'result.json',self.result);cleanup=self.cleanup();print('DW_RETRY_RESULT '+json.dumps({'status':self.result['status'],'tag':self.tag,'result':str(self.out/'result.json'),'cleanup':str(self.out/'cleanup.json'),'cleanup_status':cleanup['status']}),flush=True)
        return 0

def main():
    ap=argparse.ArgumentParser(__doc__);ap.add_argument('--serial',required=True);ap.add_argument('--version-code',type=int,required=True);ap.add_argument('--seconds',type=int,default=900);ap.add_argument('--apks-dir',type=Path,default=Path('.'));ap.add_argument('--sha-manifest',type=Path);ap.add_argument('--origin-job');ap.add_argument('--out',type=Path,default=Path('out'));ap.add_argument('--tag');ap.add_argument('--stop-file',type=Path);args=ap.parse_args()
    if not 15<=args.seconds<=900 or args.version_code<=0:ap.error('--seconds must be 15..900; --version-code must be positive')
    for sig in [signal.SIGINT,signal.SIGTERM]:signal.signal(sig,lambda *_:STOP.set())
    return Session(args).run()

if __name__=='__main__':raise SystemExit(main())
