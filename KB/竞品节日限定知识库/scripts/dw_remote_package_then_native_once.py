"""Remote macOS/POSIX AWM device-job prelude; no AWM submission from this file.

Stage only this wrapper and the existing runner (short ASCII filenames are OK).
Example inside ONE already-registered phone job:
  python3 package_then_native.py --runner native_retry.py
Use --output out/** ONLY. Never output dw_package_* (XAPK/APKs stay remote).
Do not use --device-keep-apps. Handled blocks exit0: inspect the structured receipt.
The selected input is public APKPure current672/1636, not gamelab/publisher proof.
"""
import argparse,hashlib,json,os,re,selectors,shutil,signal,subprocess,sys,time,uuid,zipfile
from datetime import datetime
from pathlib import Path

URL='https://d.apkpure.net/b/XAPK/com.readygo.dark.gp?versionCode=1636'
PACKAGE='com.readygo.dark.gp';VERSION='1.250.672';CODE=1636;EXPECTED=2157786644;RESERVE=5*2**30
CANCEL=False;CHILD=None

class Blocked(Exception):pass
def now():return datetime.now().astimezone().isoformat()
def save(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def fingerprint(path,guard):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        while True:
            guard();chunk=stream.read(1024*1024)
            if not chunk:break
            h.update(chunk)
    return h.hexdigest()

class CheckedFile:
    def __init__(self,file,guard):self.file=file;self.guard=guard
    def read(self,*args):self.guard();return self.file.read(*args)
    def seek(self,*args):self.guard();return self.file.seek(*args)
    def tell(self):return self.file.tell()
    def seekable(self):return True

class Job:
    def __init__(self,args):
        self.args=args;self.serial=args.serial or os.environ.get('ANDROID_SERIAL','');self.origin=os.environ.get('AWM_JOB_ID','');self.adb=os.environ.get('AWM_ADB','');self.parent=os.getppid();self.cwd=Path.cwd().resolve();self.tag=args.tag or ('dw1636_'+datetime.now().strftime('%Y%m%dT%H%M%S')+'_'+uuid.uuid4().hex[:8]);self.out=self.cwd/'out'/('native_'+self.tag);self.child_out_root=self.cwd/'out'/('dw_game_'+self.tag);self.pkg=self.cwd/('dw_package_'+self.tag);self.download_process=None;self.native_process=None;self.result={'package':PACKAGE,'version':VERSION,'versionCode':CODE,'serial':self.serial,'origin_job':self.origin,'tag':self.tag,'started':now(),'native_invocations':0,'install_retry_consumed':False,'device_network_changed':False,'preexisting_apps_or_settings_changed_by_wrapper':False,'source_provider':'APKPure public download; not gamelab or publisher-hosted','archive_and_APKs_output_artifacts':False}
    def authority(self):
        return self.parent>1 and os.getppid()==self.parent and bool(self.origin) and os.environ.get('AWM_JOB_ID')==self.origin and os.environ.get('ANDROID_SERIAL')==self.serial and os.environ.get('AWM_DEVICE_SERIAL',self.serial)==self.serial
    def guard(self):
        if not self.authority():raise Blocked('parent_serial_or_origin_job_authority_changed')
        if CANCEL:raise Blocked('safe_cancel_requested')
    def storage(self):
        self.guard()
        if shutil.disk_usage(self.cwd).free<RESERVE:raise Blocked('worker_workspace_below_5GiB')
    def readonly_adb(self,*argv):
        self.guard();process=subprocess.Popen([self.adb,'-s',self.serial,*argv],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE);deadline=time.monotonic()+25
        try:
            while True:
                self.guard()
                if time.monotonic()>=deadline:raise Blocked('readonly_ADB_timeout')
                try:stdout,stderr=process.communicate(timeout=.25);break
                except subprocess.TimeoutExpired:pass
            self.guard()
            if process.returncode and argv!=('shell','pm','path',PACKAGE):raise Blocked('readonly_ADB_failed')
            return stdout
        finally:
            if process.poll() is None:process.kill();process.communicate()
    def preflight(self):
        self.guard()
        if os.name!='posix':raise Blocked('use_the_selected_macOS_or_POSIX_worker')
        if not self.adb or not Path(self.adb).is_file():raise Blocked('AWM_ADB_missing')
        paths=self.readonly_adb('shell','pm','path',PACKAGE);existing=any(s.startswith(b'package:') for s in paths.splitlines());self.result['preexisting_target']=existing
        if existing:raise Blocked('preexisting_DW_preserved_not_started_or_overwritten')
        abi_raw=self.readonly_adb('shell','getprop','ro.product.cpu.abilist');abis=[s.strip() for s in abi_raw.decode('ascii',errors='ignore').strip().split(',') if s.strip()];self.result['public_ABIs']=abis
        if 'armeabi-v7a' not in abis:raise Blocked('device_does_not_support_armeabi_v7a_no_download')
        if shutil.disk_usage(self.cwd).free<2*EXPECTED+RESERVE:raise Blocked('workspace_free_less_than_2archive_plus_5GiB')
        if not self.args.runner.resolve().is_file():raise Blocked('existing_native_runner_not_staged')
        if self.child_out_root.exists():raise Blocked('native_child_output_base_must_be_fresh')
        if self.pkg.exists():raise Blocked('unique_package_workspace_required')
        self.pkg.mkdir(exist_ok=False)
    def download(self):
        self.storage();partial=self.pkg/'DarkWar_1.250.672.xapk.partial';final=self.pkg/'DarkWar_1.250.672.xapk';started=now();started_clock=time.monotonic();deadline=started_clock+245
        cmd=[self.args.curl,'-4','--http1.1','-sS','--fail','-L','--proto','=https','--proto-redir','=https','--connect-timeout','15','--max-time','240','--max-filesize',str(EXPECTED+1),'-o',str(partial),'-w','\nDW_HTTP=%{http_code}\nDW_SIZE=%{size_download}\n',URL]
        process=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE);self.download_process=process;selector=selectors.DefaultSelector();selector.register(process.stdout,selectors.EVENT_READ,'stdout');selector.register(process.stderr,selectors.EVENT_READ,'stderr');stdout=bytearray();stderr=bytearray();last=0;reason=None
        try:
            while selector.get_map() or process.poll() is None:
                self.storage()
                if time.monotonic()>=deadline:raise Blocked('curl_hard_monotonic_245s_deadline')
                for key,_ in selector.select(timeout=.2):
                    chunk=os.read(key.fileobj.fileno(),65536)
                    if not chunk:selector.unregister(key.fileobj);continue
                    target=stdout if key.data=='stdout' else stderr;target.extend(chunk)
                    if len(stdout)>8192:raise Blocked('unexpected_curl_stdout_not_small_metadata')
                    if len(stderr)>65536:del stderr[:-65536]
                if time.monotonic()-last>=20:
                    print(json.dumps({'bytes':partial.stat().st_size if partial.exists() else 0,'free_GiB':round(shutil.disk_usage(self.cwd).free/2**30,3)}),flush=True);last=time.monotonic()
            process.wait(timeout=2)
        except BaseException as exc:
            reason=str(exc) if isinstance(exc,Blocked) else type(exc).__name__
            if process.poll() is None:process.kill()
            process.communicate(timeout=5)
        finally:
            selector.close();process.stdout.close();process.stderr.close()
        text=stdout.decode('ascii',errors='ignore').replace('\r','');codes=re.findall(r'^DW_HTTP=(\d+)$',text,re.M);sizes=re.findall(r'^DW_SIZE=([0-9.eE+-]+)$',text,re.M);http=int(codes[-1]) if codes else None;reported=int(float(sizes[-1])) if sizes else None;actual=partial.stat().st_size if partial.exists() else 0
        receipt={'started':started,'finished':now(),'source_provider':self.result['source_provider'],'source_page':'https://apkpure.net/darkrim-survival/'+PACKAGE+'/download/'+VERSION,'observed_download_endpoint':URL,'http':http,'exit':process.returncode,'head':False,'bytes_downloaded':actual,'curl_size_download':reported,'expected_bytes':EXPECTED,'download_complete':False,'zip_CRC_verified':False,'package_manifest_verified':False,'partial_retained':str(partial),'workspace_package_directory':str(self.pkg),'repacked_or_resigned':False,'device_network_changed':False,'public_source_not_independent_signing_authenticity':True,'error_category':reason};save(self.out/'packagesource_public_receipt.json',receipt)
        if reason:raise Blocked(reason)
        if process.returncode!=0 or http!=200 or actual!=EXPECTED or reported!=EXPECTED:raise Blocked('package_transfer_incomplete_no_install_no_retry_consumed')
        self.storage()
        with partial.open('rb') as stream:
            with zipfile.ZipFile(CheckedFile(stream,self.storage)) as archive:
                if archive.testzip() is not None:raise Blocked('full_XAPK_ZIP_CRC_failed_no_install')
                manifest=json.loads(archive.read('manifest.json'))
                if manifest.get('package_name')!=PACKAGE or manifest.get('version_name')!=VERSION or str(manifest.get('version_code'))!=str(CODE):raise Blocked('XAPK_manifest_identity_mismatch_no_install')
                rows=manifest.get('split_apks');names=[r['file'] for r in rows] if isinstance(rows,list) else []
                if len(names)!=3 or len(set(names))!=3 or any(not re.fullmatch(r'[A-Za-z0-9_.-]+\.apk',n) for n in names):raise Blocked('need_exactly_three_safe_manifest_declared_APKs')
                total=sum(archive.getinfo(n).file_size for n in names)
                if shutil.disk_usage(self.cwd).free<total+RESERVE:raise Blocked('insufficient_workspace_for_declared_APKs_plus_5GiB')
        receipt.update(sha256=fingerprint(partial,self.storage),zip_CRC_verified=True,package_manifest_verified=True,package=PACKAGE,version=VERSION,versionCode=CODE);self.storage();partial.replace(final);receipt.update(download_complete=True,output=str(final),partial_retained=None);save(final.with_name(final.name+'.receipt.json'),receipt);save(self.out/'packagesource_public_receipt.json',receipt)
        return final,names,receipt
    def extract(self,archive,names,receipt):
        destination=self.pkg/'apks';destination.mkdir(exist_ok=False);records=[]
        with zipfile.ZipFile(archive) as z:
            for name in names:
                self.storage();info=z.getinfo(name);target=destination/name;h=hashlib.sha256()
                with z.open(info) as src,target.open('xb') as dst:
                    while True:
                        self.storage();chunk=src.read(1024*1024)
                        if not chunk:break
                        dst.write(chunk);h.update(chunk)
                if target.stat().st_size!=info.file_size:raise Blocked('declared_APK_extraction_incomplete')
                records.append({'file':name,'bytes':info.file_size,'sha256':h.hexdigest(),'zip_crc32':f'{info.CRC:08x}'})
        checks=''.join(r['sha256']+'  '+r['file']+'\n' for r in records);(destination/'apk-inputs.sha256').write_text(checks,encoding='ascii');save(self.out/'APK_original_source_public_proof.json',{'package':PACKAGE,'version':VERSION,'versionCode':CODE,'archive':str(archive),'archive_sha256':receipt['sha256'],'source_provider':receipt['source_provider'],'observed_download_endpoint':URL,'files':records,'APK_bytes_unchanged':True,'repacked_or_resigned':False,'AXML_package_and_version_validation':'Existing native runner inputs() validates actual AXML for each APK before its single install invocation.','remote_only_package_directory':str(self.pkg),'package_or_APKs_in_output':False})
        return destination
    def native(self,apks):
        global CHILD
        self.storage();session_tag='game_'+self.tag
        if self.child_out_root.exists():raise Blocked('native_child_output_base_created_by_other_writer')
        cmd=[sys.executable,str(self.args.runner.resolve()),'--serial',self.serial,'--version-code',str(CODE),'--seconds','900','--apks-dir',str(apks),'--origin-job',self.origin,'--out',str(self.child_out_root.relative_to(self.cwd)),'--tag',session_tag];self.result.update(native_invocations=1,native_started=now(),native_session_tag=session_tag,native_output_root=str(self.child_out_root));save(self.out/'wrapper_result.json',self.result)
        # Popen+wait is run-equivalent but exposes only our child for signal relay.
        process=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,env=os.environ.copy());self.native_process=process;CHILD=process;forwarded=False
        while process.poll() is None:
            if (CANCEL or not self.authority()) and not forwarded:process.send_signal(signal.SIGTERM);forwarded=True
            time.sleep(.2)
        CHILD=None;self.result.update(native_exit=process.returncode,native_finished=now(),native_signal_forwarded=forwarded)
        result_file=self.child_out_root/session_tag/'result.json';cleanup_file=self.child_out_root/session_tag/'cleanup.json'
        if result_file.is_file():
            child=json.loads(result_file.read_text(encoding='utf-8'));self.result.update(native_status=child.get('status'),install_retry_consumed=bool(child.get('install_attempts',0)),native_result_file=str(result_file))
        else:self.result['native_status']='no_child_result_do_not_assume_install_or_success'
        self.result['native_cleanup_file']=str(cleanup_file)
        if cleanup_file.is_file():
            cleanup=json.loads(cleanup_file.read_text(encoding='utf-8'));self.result['native_cleanup_status']=cleanup.get('status')
    def run(self):
        if not re.fullmatch(r'[A-Za-z0-9_.:-]+',self.serial) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,95}',self.tag) or self.out.exists():
            print('DW_REMOTE_PACKAGE_BLOCKED invalid_serial_or_fresh_tag',flush=True);return 0
        self.out.mkdir(parents=True,exist_ok=False)
        try:
            self.preflight();archive,names,receipt=self.download();apks=self.extract(archive,names,receipt);self.native(apks);self.result['status']='native_runner_ended_inspect_its_result_and_cleanup'
        except BaseException as exc:self.result.update(status=str(exc) if isinstance(exc,Blocked) else 'wrapper_internal_error',error_type=type(exc).__name__,package_failure_consumes_native_retry=False)
        finally:
            if self.download_process and self.download_process.poll() is None:self.download_process.kill();self.download_process.wait(timeout=5)
            if self.native_process and self.native_process.poll() is None:
                self.native_process.send_signal(signal.SIGTERM)
                try:self.native_process.wait(timeout=120)
                except subprocess.TimeoutExpired:self.result['native_cleanup_status']='child_cleanup_not_finished_worker_owned_fallback_required'
            self.result.update(finished=now(),remote_package_directory_retained=str(self.pkg),package_data_not_output=True);save(self.out/'wrapper_result.json',self.result);print('DW_REMOTE_PACKAGE_RESULT '+json.dumps({'status':self.result['status'],'origin_job':self.origin,'native_invocations':self.result['native_invocations'],'install_retry_consumed':self.result['install_retry_consumed'],'receipt':str(self.out/'wrapper_result.json')}),flush=True)
        return 0

def main():
    ap=argparse.ArgumentParser(__doc__);ap.add_argument('--runner',type=Path,default=Path('dw_current_native_retry_session.py'));ap.add_argument('--serial');ap.add_argument('--tag');ap.add_argument('--curl',default='curl');args=ap.parse_args()
    def stop(sig,*_):
        global CANCEL
        CANCEL=True
        if CHILD is not None and CHILD.poll() is None:CHILD.send_signal(sig)
    signal.signal(signal.SIGINT,stop);signal.signal(signal.SIGTERM,stop);return Job(args).run()

if __name__=='__main__':raise SystemExit(main())
