"""Run only the isolated competitor viewer under an AWM Android device lease.
Prepared automation; no execution is performed when importing this module.
"""
import argparse,hashlib,json,math,os,re,struct,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
from manifest_parser import parse_manifest

PACKAGE='com.tap4fun.competitorpreview'
ROOT='/sdcard/Android/data/'+PACKAGE+'/files'
RUN_ID=re.compile(r'^[A-Za-z0-9_-][A-Za-z0-9_.-]{0,127}$')

def completion_state(completion,run_id):
    """A prior run's done=true is never this launch's completion."""
    if not run_id or not isinstance(completion,dict):return 'pending'
    if completion.get('run_id')!=run_id or completion.get('done') is not True:return 'pending'
    if not isinstance(completion.get('ok'),bool):return 'invalid'
    return 'passed' if completion['ok'] else 'failed'

class Session:
    def __init__(self,args):
        self.args=args;job=os.environ.get('AWM_JOB_ID','prepared-local-check')
        if not RUN_ID.fullmatch(job):raise ValueError('Unsafe job id')
        self.out=Path('out')/job;self.out.mkdir(parents=True,exist_ok=True)
        self.installed=False;self.device_verified=False;self.pids=set();self.run_ids=[];self.last_json={}
        self.report={'job':job,'package':PACKAGE,'mode':args.mode,'executed':False,'in_game_appearance_accepted':False,'runs':[],'errors':[],'notes':['Probe completion is not appearance acceptance. Submit with device-keep-apps; this runner uninstalls only its new viewer after successful output collection, retaining it on failure.']}
        self.adb=os.environ.get('AWM_ADB','adb')
    def call(self,*args,timeout=30,check=True,binary=False):
        r=subprocess.run([self.adb,*args],capture_output=True,timeout=timeout)
        if check and r.returncode:raise RuntimeError('adb '+str(args[:4])+': '+r.stderr.decode('utf-8','replace')[:500])
        return r if binary else r.stdout.decode('utf-8','replace').strip()
    def save(self,name,value):
        (self.out/name).write_text(value,encoding='utf-8')
    def device_json(self,name):
        methods=[['exec-out','cat',ROOT+'/'+name]]
        if self.report.get('debuggable'):methods.append(['exec-out','run-as',PACKAGE,'cat',ROOT+'/'+name])
        for method in methods:
            try:r=self.call(*method,timeout=10,check=False,binary=True)
            except subprocess.TimeoutExpired:continue
            if r.returncode:continue
            try:d=json.loads(r.stdout.decode('utf-8-sig'))
            except (ValueError,UnicodeError):continue
            if isinstance(d,dict):
                self.last_json[name]=r.stdout
                return d
        return None
    def pid(self):
        raw=self.call('shell','pidof',PACKAGE,check=False)
        values=[p for p in raw.split() if p.isdigit()];self.pids.update(values)
        return values
    def start_and_wait(self,label):
        previous=self.device_json('probe.json');previous_id=previous.get('run_id') if previous else None
        component=self.report['launcher_component']
        self.save('launch-'+label+'.txt',self.call('shell','am','start','-n',component))
        self.pid()
        started=time.monotonic();current=None;last_phase=None
        while time.monotonic()-started<self.args.timeout:
            probe=self.device_json('probe.json');completion=self.device_json('completion.json')
            if probe:
                candidate=probe.get('run_id')
                if candidate and candidate!=previous_id:
                    if not isinstance(candidate,str) or not RUN_ID.fullmatch(candidate):raise RuntimeError('Invalid producer run_id')
                    if current and candidate!=current:raise RuntimeError('Viewer restarted unexpectedly during '+label)
                    current=candidate
                    if current not in self.run_ids:self.run_ids.append(current)
                phase=probe.get('phase')
                if phase!=last_phase:print('viewer',label,'phase',phase,'run',current,flush=True);last_phase=phase
                if current and phase in ['failed','error','probe_failed']:
                    raise RuntimeError('Producer probe entered failure phase: '+str(probe.get('errors',[]))[:700])
            state=completion_state(completion,current)
            if state in ['passed','failed','invalid']:
                record={'label':label,'run_id':current,'state':state,'completion':completion};self.report['runs'].append(record)
                self.collect_run(current)
                self.save_json_snapshots(label)
                if state!='passed':raise RuntimeError('Producer '+state+': '+str(completion.get('reason','')))
                if self.args.profile=='dw':
                    request=json.loads(self.args.request.read_text(encoding='utf-8')) if self.args.request else None
                    if probe.get('color_space')!='Linear' or probe.get('graphics_api')!='OpenGLES3' or probe.get('loaded_bundles')!=18:raise RuntimeError('DW native graphics/color-space/18-bundle gate did not match')
                    if request and str(probe.get('expected_root',{}).get('key'))!=str(request['rootKey']):raise RuntimeError('DW probe root differs from reviewed request')
                return record
            alive=self.pid()
            if not alive and time.monotonic()-started>25:raise RuntimeError('Viewer process stopped before matching completion.json')
            time.sleep(1)
        raise RuntimeError('Timed out waiting for fresh probe run_id and matching done=true completion')
    def save_json_snapshots(self,label):
        for name,raw in self.last_json.items():(self.out/(label+'-'+name)).write_bytes(raw)
    def collect_run(self,run_id):
        if not run_id or not RUN_ID.fullmatch(run_id):return
        parent=self.out/'runs';parent.mkdir(exist_ok=True)
        r=self.call('pull',ROOT+'/runs/'+run_id,str(parent),timeout=120,check=False,binary=True)
        self.save('pull-'+run_id+'.txt',r.stdout.decode('utf-8','replace')+r.stderr.decode('utf-8','replace'))
        if r.returncode and self.report.get('debuggable'):
            archive=self.out/(run_id+'.tar')
            with archive.open('wb') as handle:
                proc=subprocess.run([self.adb,'exec-out','run-as',PACKAGE,'tar','-C',ROOT,'-cf','-','runs/'+run_id],stdout=handle,stderr=subprocess.PIPE,timeout=120)
            if proc.returncode:self.report['errors'].append('run-as tar did not retrieve '+run_id)
            else:
                with tarfile.open(archive) as tar:
                    for member in tar:
                        path=PurePosixPath(member.name)
                        if path.is_absolute() or '..' in path.parts or len(path.parts)<2 or path.parts[:2]!=('runs',run_id) or member.issym() or member.islnk():raise RuntimeError('Unsafe member in viewer output archive')
                        target=self.out/Path(*path.parts)
                        if member.isdir():target.mkdir(parents=True,exist_ok=True)
                        elif member.isfile():target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(tar.extractfile(member).read())
        if not (parent/run_id).exists():self.report['errors'].append('Run directory not available: '+run_id)
    def verify_input(self):
        if os.environ.get('ANDROID_SERIAL')!='5a6cd7d3':raise RuntimeError('This prepared task is restricted to OnePlus serial 5a6cd7d3')
        self.device_verified=True
        expected=json.loads(self.args.identity.read_text(encoding='utf-8'))
        actual=parse_manifest(self.args.apk)
        digest=hashlib.sha256(self.args.apk.read_bytes()).hexdigest()
        if actual['package']!=PACKAGE or expected['package']!=PACKAGE:raise RuntimeError('Refusing to install any package other than '+PACKAGE)
        if digest!=expected['apk_sha256']:raise RuntimeError('APK hash changed after staging')
        if actual['versionCode']!=expected['versionCode'] or actual['versionName']!=expected['versionName']:raise RuntimeError('APK version changed after staging')
        if 'armeabi-v7a' not in actual['native_abis']:raise RuntimeError('Expected standalone ARMv7 native libraries are absent')
        if actual['manifest'].get('requiredSplitTypes'):raise RuntimeError('Expected one standalone viewer APK, not an incomplete base split')
        abis=self.call('shell','getprop','ro.product.cpu.abilist')
        if 'armeabi-v7a' not in abis.split(','):raise RuntimeError('Device does not report ARMv7 support')
        self.report.update(apk_sha256=digest,versionName=actual['versionName'],versionCode=actual['versionCode'],apk_native_abis=actual['native_abis'],device_abis=abis,debuggable=actual['application'].get('debuggable') is True)
        if self.args.mode=='capture':
            request=json.loads(self.args.request.read_text(encoding='utf-8'))
            if request.get('captureRequested') is not True:raise RuntimeError('Capture requires a reviewed captureRequested=true request before installation')
            fields=['bundles','rootBundle','rootAssetPath','rootPathId','resolution','fps','cameraDistance','expectedDuration','captureRequested']
            if self.args.profile=='dw':fields=['bundles','rootKey','prefabPath','rootPathId','resolution','fps','captureSeconds','captureRequested','captureMode','sourceColorSpace','observationCameraDirection','observationPadding']
            if any(k not in request for k in fields) or not request.get('bundles'):raise RuntimeError('A complete reviewed request config is required; partial overrides are rejected')
        self.save('protected-package-list-before.txt',self.call('shell','pm','list','packages','-3','-f'))
        existing=self.call('shell','pm','list','packages',PACKAGE)
        if any(line.strip()=='package:'+PACKAGE for line in existing.splitlines()):raise RuntimeError('Existing viewer installation protected; not replacing or clearing it')
    def run(self):
        code=1
        try:
            self.verify_input()
            self.save('install.txt',self.call('install',str(self.args.apk),timeout=180));self.installed=True;self.report['executed']=True
            self.save('installed-package.txt',self.call('shell','dumpsys','package',PACKAGE))
            resolved=self.call('shell','cmd','package','resolve-activity','--brief','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-p',PACKAGE)
            matches=[line.strip() for line in resolved.splitlines() if re.fullmatch(re.escape(PACKAGE)+r'/[A-Za-z0-9_.$]+',line.strip())]
            if len(matches)!=1:raise RuntimeError('Unable to uniquely resolve viewer launcher: '+resolved[:300])
            self.report['launcher_component']=matches[0]
            if self.args.mode=='capture':
                probe_request=json.loads(self.args.request.read_text(encoding='utf-8'))
                probe_request['captureRequested']=False
                probe_path=self.out/'probe-request.json';probe_path.write_text(json.dumps(probe_request,ensure_ascii=False,indent=2),encoding='utf-8')
                self.call('shell','mkdir','-p',ROOT)
                self.save('push-probe-request.txt',self.call('push',str(probe_path),ROOT+'/request.json'))
            first=self.start_and_wait('probe')
            if self.args.mode=='capture':
                request=json.loads(self.args.request.read_text(encoding='utf-8'))
                if request.get('captureRequested') is not True:raise RuntimeError('Capture requires an explicitly reviewed captureRequested=true request.json')
                self.call('shell','am','force-stop',PACKAGE)
                self.save('push-request.txt',self.call('push',str(self.args.request),ROOT+'/request.json'))
                captured=self.start_and_wait('capture')
                if type(captured['completion'].get('frames_written')) is not int or captured['completion']['frames_written']<1:raise RuntimeError('Capture completed without frames')
                relative=PurePosixPath(captured['completion'].get('frames_relative_dir',''))
                if relative.is_absolute() or '..' in relative.parts or len(relative.parts)!=4 or relative.parts[:3]!=('runs',captured['run_id'],'frames'):raise RuntimeError('Unsafe or unexpected completion frames_relative_dir')
                frame_dir=self.out/Path(*relative.parts)
                self.report['frames_relative_dir']=str(relative)
                frames=list(frame_dir.glob('*.png'))
                self.report['pulled_png_count']=len(frames)
                if not frames:raise RuntimeError('Completion reported frames but none were retrieved')
                hashes=set();dimensions=set()
                for frame in frames:
                    raw=frame.read_bytes()
                    if len(raw)<24 or raw[:8]!=b'\x89PNG\r\n\x1a\n':raise RuntimeError('Invalid retrieved PNG: '+frame.name)
                    width,height=struct.unpack('>II',raw[16:24])
                    if not width or not height:raise RuntimeError('Empty retrieved PNG: '+frame.name)
                    dimensions.add((width,height));hashes.add(hashlib.sha256(raw).hexdigest())
                self.report.update(png_dimensions=sorted(dimensions),unique_png_sha256_count=len(hashes))
                if request.get('captureMode','single')=='cycle':
                    complete=captured['completion'];run=self.out/'runs'/captured['run_id']
                    rows=[json.loads(line) for line in (run/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if line.strip()]
                    is_dw=self.args.profile=='dw'
                    duration=float(request['captureSeconds']) if is_dw else float(complete.get('timeline_duration_seconds',0));fps=int(request['fps'])
                    expected=math.ceil(duration*fps-0.000001)
                    expected_mode='original_walk_fx_interval' if is_dw else 'full_original_timeline'
                    if complete.get('mode')!=expected_mode or complete.get('capture_complete') is not True:raise RuntimeError('Capture request did not produce complete '+expected_mode)
                    if is_dw:
                        clip_expected={'40001':0.6,'40002':0.4}[str(request['rootKey'])]
                        if not math.isclose(float(complete.get('walk_clip_duration_seconds',0)),clip_expected,abs_tol=0.00001):raise RuntimeError('DW original walk duration mismatch')
                        self.report['capture_semantics']='Original walk and native FX observation interval; not a verified game presentation cycle'
                    if len(frames)!=expected or len(rows)!=expected or complete.get('frames_written')!=expected or complete.get('expected_frames')!=expected:raise RuntimeError('Cycle frame/JSONL count mismatch')
                    if dimensions!={(int(request['resolution']),int(request['resolution']))}:raise RuntimeError('Cycle dimensions differ from request')
                    for index,row in enumerate(rows):
                        if row.get('index')!=index or row.get('file')!='frame_'+str(index).zfill(6)+'.png':raise RuntimeError('Cycle manifest index/file mismatch')
                        if not (frame_dir/row['file']).is_file():raise RuntimeError('Cycle manifest PNG missing')
                        if not math.isclose(float(row['time_seconds' if is_dw else 'timeline_time']),index/fps,abs_tol=0.00001) or float(row['duration_seconds'])<=0:raise RuntimeError('Cycle manifest sample/hold invalid')
                    hold=sum(float(row['duration_seconds']) for row in rows)
                    if not math.isclose(hold,duration,abs_tol=0.00001) or not math.isclose(float(complete.get('captured_duration_seconds',0)),duration,abs_tol=0.00001):raise RuntimeError('Cycle holds do not cover original duration')
                    self.report.update(cycle_manifest_verified=True,cycle_frames=len(rows),cycle_duration_seconds=hold,cycle_expected_frames=expected)
            self.report['automation_passed']=True;code=0
        except Exception as ex:self.report['automation_passed']=False;self.report['errors'].append(str(ex));print(str(ex),file=sys.stderr,flush=True)
        finally:
            if self.installed:
                try:
                    self.pid()
                    self.call('shell','am','force-stop',PACKAGE,check=False)
                    self.device_json('probe.json');self.device_json('completion.json');self.save_json_snapshots('final')
                    for run_id in self.run_ids:
                        if not (self.out/'runs'/run_id).exists():self.collect_run(run_id)
                    for pid in sorted(self.pids):self.save('viewer-logcat-'+pid+'.txt',self.call('logcat','-d','--pid='+pid,'-t','2000'))
                    if not self.pids:self.report['errors'].append('No viewer PID observed; per-process log could not be collected')
                except Exception as ex:self.report['errors'].append('Final collection: '+str(ex))
            try:
                if self.device_verified:
                    after=self.call('shell','pm','list','packages','-3','-f',check=False)
                    self.save('protected-package-list-after.txt',after)
                    before=self.out/'protected-package-list-before.txt'
                    if before.exists():
                        clean=lambda text:sorted(line.strip() for line in text.splitlines() if line.strip() and not line.strip().endswith('='+PACKAGE))
                        self.report['other_package_paths_unchanged']=clean(before.read_text(encoding='utf-8'))==clean(after)
            except Exception as ex:self.report['errors'].append('Package inventory: '+str(ex))
            if self.installed:
                self.report['new_viewer_uninstalled']=False
                if self.report.get('automation_passed') and not self.report['errors']:
                    try:
                        self.save('uninstall-new-viewer.txt',self.call('uninstall',PACKAGE,timeout=60))
                        self.report['new_viewer_uninstalled']=True
                    except Exception as ex:self.report['errors'].append('New viewer cleanup: '+str(ex))
                else:self.report['notes'].append('New viewer retained, stopped, with its data for recovery; original applications untouched.')
            if self.report['errors']:self.report['automation_passed']=False;code=1
            (self.out/'session-report.json').write_text(json.dumps(self.report,ensure_ascii=False,indent=2),encoding='utf-8')
        return code

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--apk',type=Path,required=True);ap.add_argument('--identity',type=Path,required=True);ap.add_argument('--mode',choices=['probe','capture'],default='probe');ap.add_argument('--request',type=Path);ap.add_argument('--timeout',type=int,default=300);ap.add_argument('--profile',choices=['la','dw'],default='la');args=ap.parse_args()
    if not 10<=args.timeout<=600:ap.error('--timeout must be 10..600 seconds per producer run')
    if args.mode=='capture' and not args.request:ap.error('capture mode requires --request')
    return Session(args).run()
if __name__=='__main__':raise SystemExit(main())
