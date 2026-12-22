"""Four normal HTTPS Range transfers into ONE existing DW1636 partial archive.

ROOT MUST stop the old sequential downloader first and supply its known complete
contiguous --prefix-bytes. This tool is not invoked by importing/compiling it.
Example after root GO:
  python download_dw_parallel_ranges.py --page SOURCE_PAGE.html --out DW.xapk \
    --prefix-bytes 195985408 --max-seconds 1800
After any random-access attempt, use --resume-spans with this tool, NEVER curl -C.
No intermediate archive, APK extraction, device access, API bypass or raw URL logs.
"""
import argparse,ctypes,hashlib,json,math,os,re,shutil,signal,struct,subprocess,time,zipfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,parse_qs

PACKAGE='com.readygo.dark.gp';VERSION='1.250.672';CODE='1636';TOTAL=2157786644
CACHE=Path('D:/gamelab_cache').resolve();RESERVE=5*2**30
STOP=False

def stamp():return datetime.now().astimezone().isoformat()
def hbytes(b):return hashlib.sha256(b).hexdigest()
def json_write(path,data):
    temporary=path.with_name(path.name+'.tmp');temporary.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');os.replace(temporary,path)
def fail(code):raise RuntimeError(code)

class Pipes:
    """Nonblocking drain of BOTH pipes in one thread; no reader-thread deadlock."""
    def __init__(self,stream):
        self.stream=stream;self.eof=False
        if os.name=='nt':
            import msvcrt
            self.handle=msvcrt.get_osfhandle(stream.fileno());self.kernel=ctypes.WinDLL('kernel32',use_last_error=True);self.peek=self.kernel.PeekNamedPipe;self.peek.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_void_p,ctypes.POINTER(ctypes.c_uint32),ctypes.c_void_p];self.peek.restype=ctypes.c_int
        else:os.set_blocking(stream.fileno(),False)
    def read(self,limit=262144):
        if self.eof:return b''
        if os.name=='nt':
            available=ctypes.c_uint32()
            if not self.peek(self.handle,None,0,None,ctypes.byref(available),None):
                if ctypes.get_last_error() in [109,232,233]:self.eof=True;return b''
                fail('pipe_peek_failed')
            if not available.value:return b''
            data=self.stream.read(min(limit,available.value))
        else:
            try:data=os.read(self.stream.fileno(),limit)
            except BlockingIOError:return b''
        if not data:self.eof=True
        return data or b''

class Request:
    def __init__(self,owner,start=None,end=None,head=False,destination=None,capture_headers=False):
        self.owner=owner;self.start=start;self.end=end;self.head=head;self.capture_headers=capture_headers;self.header_payload=None;self.expected=None if head else end-start+1;self.received=0;self.written=0;self.sha=hashlib.sha256();self.body=bytearray();self.err=bytearray();self.error=None;self.destination=destination;self.finished=False;self.http=None;self.curl_size=None
        remaining=max(1,math.ceil(owner.deadline-time.monotonic()));cmd=[owner.args.curl,'-4','--http1.1','-sS','--fail','-L','--proto','=https','--proto-redir','=https','--max-redirs','10','--connect-timeout','15','--max-time',str(min(60,remaining) if head else remaining)]
        if head:cmd+=['-I']
        else:
            cmd+=['--range',str(start)+'-'+str(end),'--max-filesize',str(self.expected+1)]
            if owner.etag:cmd+=['-H','If-Match: '+owner.etag]
            if capture_headers:cmd+=['-D','-']
        cmd+=['-o','-','-w','%{stderr}\nDW_RANGE_HTTP=%{http_code}\nDW_RANGE_SIZE=%{size_download}\n',owner.url]
        self.process=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0) if os.name=='nt' else 0);self.stdout=Pipes(self.process.stdout);self.stderr=Pipes(self.process.stderr)
        self.file=None
        if destination is not None:self.file=destination.open('r+b',buffering=0);self.file.seek(start)
    def kill(self):
        if self.process.poll() is None:self.process.kill()
    def drain(self):
        for _ in range(32):
            data=self.stdout.read()
            if not data:break
            self.received+=len(data)
            if not self.head and not self.capture_headers and self.received>self.expected:self.error='range_response_too_long';self.kill();continue
            if self.file:
                offset=0
                while offset<len(data):
                    n=self.file.write(data[offset:])
                    if not n:fail('short_file_write')
                    offset+=n
                self.written+=len(data)
            else:
                if len(self.body)+len(data)>2*2**20:fail('bounded_header_or_probe_buffer_exceeded')
                self.body.extend(data)
            self.sha.update(data)
        for _ in range(32):
            data=self.stderr.read(65536)
            if not data:break
            self.err.extend(data)
            if len(self.err)>2*2**20:self.error='bounded_stderr_buffer_exceeded';self.kill();self.err=self.err[-65536:]
        if self.process.poll() is not None:
            # With an exited curl and empty nonblocking pipes all bytes were drained.
            extra=self.stdout.read();errors=self.stderr.read(65536)
            if extra:
                self.received+=len(extra)
                if not self.head and not self.capture_headers and self.received>self.expected:self.error='range_response_too_long'
                elif self.file:self.file.write(extra);self.written+=len(extra);self.sha.update(extra)
                else:self.body.extend(extra);self.sha.update(extra)
                return
            if errors:self.err.extend(errors);return
            text=bytes(self.err).decode('ascii',errors='ignore').replace('\r','');codes=re.findall(r'^DW_RANGE_HTTP=(\d+)$',text,re.M);sizes=re.findall(r'^DW_RANGE_SIZE=([0-9.eE+-]+)$',text,re.M);self.http=int(codes[-1]) if codes else None;self.curl_size=int(float(sizes[-1])) if sizes else None
            if self.file:self.file.flush();os.fsync(self.file.fileno());self.file.close();self.file=None
            self.process.stdout.close();self.process.stderr.close();self.finished=True
    def valid(self):
        if self.capture_headers:return self.finished and self.process.returncode==0 and not self.error and self.http==206 and self.header_payload is not None and len(self.header_payload)==self.expected and self.curl_size==self.expected
        return self.finished and self.process.returncode==0 and not self.error and self.http==(200 if self.head else 206) and (self.head or (self.received==self.expected and self.curl_size==self.expected and (self.destination is None or self.written==self.expected)))
    def public_result(self):
        return {'start':self.start,'end':self.end,'expected_bytes':self.expected,'received_bytes':self.received,'written_bytes':self.written,'curl_exit':self.process.returncode,'http':self.http,'curl_size_download':self.curl_size,'complete':self.valid(),'sha256':self.sha.hexdigest() if self.valid() and not self.head else None,'error_category':self.error or (None if self.valid() else 'curl_exit_HTTP_or_length_not_complete')}
    def close(self):
        self.kill()
        try:self.process.wait(timeout=3)
        except subprocess.TimeoutExpired:self.process.kill()
        if self.file:self.file.close();self.file=None
        for stream in [self.process.stdout,self.process.stderr]:
            if stream and not stream.closed:stream.close()

class GuardedReader:
    def __init__(self,stream,guard):self.stream=stream;self.guard=guard
    def read(self,*args):self.guard();return self.stream.read(*args)
    def seek(self,*args):self.guard();return self.stream.seek(*args)
    def tell(self):return self.stream.tell()
    def seekable(self):return True

class Download:
    def __init__(self,args):
        self.args=args;self.partial=args.partial or args.out.with_suffix(args.out.suffix+'.partial');self.state_path=self.partial.with_name(self.partial.name+'.parallel-ranges.json');self.receipt=args.out.with_suffix(args.out.suffix+'.receipt.json');self.deadline=time.monotonic()+args.max_seconds;self.requests=[];self.etag=None;self.url=None;self.state=None;self.started=stamp();self.low_disk=False;self.complete=False
    def guard(self):
        global STOP
        if shutil.disk_usage('D:/').free<RESERVE:self.low_disk=True;fail('D_below_5GiB')
        if STOP:fail('cancel_requested')
        if time.monotonic()>=self.deadline:fail('hard_monotonic_deadline')
    def pump(self,requests):
        try:
            while not all(r.finished for r in requests):
                self.guard()
                for r in requests:
                    if not r.finished:r.drain()
                time.sleep(.01)
        except BaseException:
            for r in requests:r.close()
            raise
    def source(self):
        if not self.args.out.resolve().is_relative_to(CACHE) or not self.partial.resolve().is_relative_to(CACHE) or self.partial.parent.resolve()!=self.args.out.parent.resolve():fail('paths_must_share_existing_D_cache_directory')
        if self.args.out.exists() or not self.partial.is_file():fail('final_must_not_exist_and_partial_required')
        raw=self.args.page.read_bytes();text=raw.decode('utf-8');assert VERSION in text
        class Links(HTMLParser):
            def __init__(self):super().__init__();self.links=[]
            def handle_starttag(self,tag,attrs):
                if tag=='a':self.links.extend(v for k,v in attrs if k=='href' and v)
        parser=Links();parser.feed(text);links={u for u in parser.links if urlsplit(u).netloc=='d.apkpure.net' and urlsplit(u).path=='/b/XAPK/'+PACKAGE and parse_qs(urlsplit(u).query).get('versionCode')==[CODE]}
        if len(links)!=1:fail('need_one_observed_current_download_href')
        self.url=links.pop();self.page_sha=hbytes(raw);self.guard();request=Request(self,head=True);self.requests.append(request);self.pump([request])
        def response_fields(payload):
            matches=list(re.finditer(rb'(?m)^HTTP/[^\r\n]+\r?\n',payload))
            if not matches:fail('HTTP_response_headers_missing')
            start=matches[-1].start();end=payload.find(b'\r\n\r\n',start);separator=4
            if end<0:end=payload.find(b'\n\n',start);separator=2
            if end<0:fail('HTTP_response_header_terminator_missing')
            text=payload[start:end].decode('iso-8859-1');fields={k.strip().lower():v.strip() for line in text.splitlines()[1:] if ':' in line for k,v in [line.split(':',1)]}
            return fields,payload[end+separator:]
        head_fields,_=response_fields(bytes(request.body)) if request.valid() else ({},b'')
        if head_fields.get('etag','').startswith('"'):self.etag=head_fields['etag']
        probe=Request(self,0,511,capture_headers=True);self.requests.append(probe);self.pump([probe]);fields,payload=response_fields(bytes(probe.body));probe.header_payload=payload
        if not probe.valid():fail('GET512_metadata_probe_HTTP_or_length_failed')
        if fields.get('content-range')!='bytes 0-511/'+str(self.args.expected_bytes):fail('GET512_ContentRange_total_mismatch')
        if head_fields and int(head_fields.get('content-length','-1'))!=self.args.expected_bytes:fail('HEAD_GET_total_disagrees')
        etag=fields.get('etag','')
        if not (etag.startswith('"') and etag.endswith('"')) or etag.startswith('W/') or '\r' in etag or '\n' in etag:fail('final_strong_ETag_required')
        if self.etag and self.etag!=etag:fail('HEAD_GET_ETag_disagrees')
        if int(fields.get('content-length','-1'))!=512 or fields.get('content-encoding','identity') not in ['','identity']:fail('final_GET_ContentLength_or_encoding_mismatch')
        self.etag=etag;self.etag_sha=hbytes(etag.encode('iso-8859-1'))
        self.source_probe={'HEAD_http':request.http,'HEAD_curl_exit':request.process.returncode,'GET_http':probe.http,'GET_curl_exit':probe.process.returncode,'GET_bytes':len(payload),'content_range_total':self.args.expected_bytes,'ETag_sha256':self.etag_sha,'GET_first512_sha256':hbytes(payload),'signed_redirect_URL_kept_in_memory_only':True}
    def file_hash(self,start,count):
        h=hashlib.sha256()
        with self.partial.open('rb') as stream:
            stream.seek(start)
            while count:
                self.guard();b=stream.read(min(count,1024*1024))
                if not b:fail('local_span_short')
                h.update(b);count-=len(b)
        return h.hexdigest()
    def prepare(self):
        prefix=self.args.prefix_bytes;total=self.args.expected_bytes
        if not 0<prefix<total:fail('root_must_supply_static_contiguous_prefix_length')
        if self.args.resume_spans:
            self.state=json.loads(self.state_path.read_text(encoding='utf-8'));assert self.state['random_access_partial'] and self.state['prefix_bytes']==prefix and self.state['expected_bytes']==total and self.state['ETag_sha256']==self.etag_sha and self.state['source_page_sha256']==self.page_sha and self.state['observed_download_endpoint']==self.url
            if self.file_hash(0,prefix)!=self.state['prefix_sha256']:fail('prefix_changed_after_previous_range_attempt')
            for span in self.state['spans']:
                if span.get('complete') and self.file_hash(span['start'],span['end']-span['start']+1)!=span['sha256']:fail('completed_span_SHA_changed')
        else:
            if self.state_path.exists() or self.partial.stat().st_size!=prefix:fail('not_a_fresh_contiguous_prefix_use_resume_spans_not_C')
            size=self.partial.stat().st_size;time.sleep(.25)
            if self.partial.stat().st_size!=size:fail('old_sequential_writer_not_stopped')
            prior=None
            if self.receipt.is_file():
                prior=json.loads(self.receipt.read_text(encoding='utf-8'));endpoint=prior.get('observed_download_endpoint')
                if endpoint and (urlsplit(endpoint).path!='/b/XAPK/'+PACKAGE or parse_qs(urlsplit(endpoint).query).get('versionCode')!=[CODE]):fail('prefix_receipt_wrong_package_or_version')
            spans=[];step=self.args.span_mib*2**20
            for start in range(prefix,total,step):spans.append({'start':start,'end':min(start+step,total)-1,'complete':False,'sha256':None})
            self.state={'schema':'DW1636_parallel_ranges_v1','started':self.started,'source_page_file':str(self.args.page),'source_page_sha256':self.page_sha,'observed_download_endpoint':self.url,'expected_bytes':total,'prefix_bytes':prefix,'prefix_sha256':self.file_hash(0,prefix),'prefix_origin':'Root supplied a stopped sequential writer and complete contiguous current672/1636 prefix; first/tail Range comparison follows.','prior_receipt_public_proof':{k:prior.get(k) for k in ['source_page','source_page_sha256','observed_download_endpoint','source_provider','bytes_downloaded','http','exit']} if prior else None,'ETag_sha256':self.etag_sha,'random_access_partial':True,'never_use_curl_C':True,'partial':str(self.partial),'spans':spans,'download_complete':False}
        cursor=prefix
        for span in sorted(self.state['spans'],key=lambda s:s['start']):
            if span['start']!=cursor or span['end']<span['start'] or span['end']>=total:fail('saved_spans_overlap_or_outside_verified_prefix')
            cursor=span['end']+1
        if cursor!=total:fail('saved_span_map_does_not_cover_whole_remaining_payload')
        self.state['source_metadata_probe']=self.source_probe
        # Compare only first/tail small ranges, never download the whole prefix.
        probes=[]
        for start,end in [(0,min(prefix,65536)-1),(max(0,prefix-65536),prefix-1)]:
            request=Request(self,start,end);self.requests.append(request);probes.append(request)
        self.pump(probes)
        with self.partial.open('rb') as stream:
            for request in probes:
                if not request.valid():fail('prefix_probe_HTTP_or_length_failed')
                stream.seek(request.start)
                if stream.read(request.expected)!=bytes(request.body):fail('prefix_probe_differs_from_current_ETag_object')
        self.state['prefix_probes']=[p.public_result() for p in probes];json_write(self.state_path,self.state)
        needed=self.args.expected_bytes-self.args.prefix_bytes
        if shutil.disk_usage('D:/').free<RESERVE+needed and not self.args.resume_spans:fail('not_enough_disk_for_remaining_range_bytes_and_5GiB_reserve')
    def ranges(self):
        pending=[s for s in self.state['spans'] if not s.get('complete')];active=[];last_report=0
        try:
            while pending or active:
                self.guard()
                while pending and len(active)<4:
                    span=pending.pop(0);request=Request(self,span['start'],span['end'],destination=self.partial);self.requests.append(request);active.append((request,span))
                for request,span in list(active):
                    request.drain()
                    if request.finished:
                        result=request.public_result();span.update(result);active.remove((request,span));json_write(self.state_path,self.state)
                        if not result['complete']:fail('range_incomplete_no_final_archive')
                if time.monotonic()-last_report>=20:
                    verified=self.args.prefix_bytes+sum(s['end']-s['start']+1 for s in self.state['spans'] if s.get('complete'));print(json.dumps({'verified_bytes':verified,'inflight_received_bytes':sum(r.received for r,_ in active),'completed_spans':sum(bool(s.get('complete')) for s in self.state['spans']),'total_spans':len(self.state['spans']),'active_curl':len(active),'D_free_GiB':round(shutil.disk_usage('D:/').free/2**30,3),'logical_file_size_is_not_completion':True}),flush=True);last_report=time.monotonic()
                time.sleep(.01)
        finally:
            for request,span in active:request.close();span.update({'complete':False,'sha256':None,'received_bytes':request.received,'curl_exit':request.process.returncode,'error_category':'interrupted_span_must_be_rerequested'})
            json_write(self.state_path,self.state)
    def validate(self):
        self.guard();spans=sorted(self.state['spans'],key=lambda s:s['start']);cursor=self.args.prefix_bytes
        for span in spans:
            if not span.get('complete') or span['start']!=cursor or not span.get('sha256'):fail('range_coverage_not_complete')
            cursor=span['end']+1
        if cursor!=self.args.expected_bytes or self.partial.stat().st_size!=cursor:fail('whole_archive_length_not_complete')
        with self.partial.open('rb') as stream:
            with zipfile.ZipFile(GuardedReader(stream,self.guard)) as archive:
                bad=archive.testzip()
                if bad is not None:fail('whole_ZIP_CRC_failed')
                manifest=json.loads(archive.read('manifest.json'))
                if manifest.get('package_name')!=PACKAGE or manifest.get('version_name')!=VERSION or str(manifest.get('version_code'))!=CODE:fail('XAPK_manifest_package_or_version_mismatch')
        self.guard();whole=self.file_hash(0,self.args.expected_bytes);self.guard()
        if self.args.out.exists():fail('final_path_created_by_other_writer')
        self.partial.replace(self.args.out);self.complete=True;self.state.update(download_complete=True,finished=stamp(),sha256=whole,output=str(self.args.out),whole_ZIP_testzip_CRC_pass=True,manifest_package=PACKAGE,manifest_version=VERSION,manifest_versionCode=CODE);json_write(self.state_path,self.state)
    def run(self):
        error=None
        try:self.source();self.prepare();self.ranges();self.validate()
        except BaseException as exc:error=str(exc) if isinstance(exc,RuntimeError) else type(exc).__name__
        finally:
            for request in self.requests:request.close()
            if self.state:
                verified=self.args.prefix_bytes+sum(s['end']-s['start']+1 for s in self.state['spans'] if s.get('complete'));receipt={**self.state,'finished':stamp(),'download_complete':self.complete,'http':206 if self.complete else None,'exit':0 if self.complete else 1,'head':False,'resumed_transfer':True,'parallel_range_transfer':True,'actual_transfer_HTTP':206,'HEAD_metadata_HTTP':200,'http_semantics':'Successful payload requests were 206; current awm_extract_xapk supports206+resumed_transfer. No GET200 fabricated.','bytes_downloaded':self.args.expected_bytes if self.complete else verified,'bytes_downloaded_semantics':'Verified prefix plus fully completed206 spans; logical random-access file length alone is never completion.','logical_file_size':self.args.out.stat().st_size if self.complete else self.partial.stat().st_size,'low_disk_stopped':self.low_disk,'source_page':'https://apkpure.net/darkrim-survival/'+PACKAGE+'/download/'+VERSION,'source_provider':'APKPure; not a gamelab or publisher-hosted download','ipv4_for_this_request_only':True,'device_network_changed':False,'credential_used':False,'safe_to_resume_with_curl_C':False,'error_category':error};json_write(self.receipt,receipt)
        if self.state and receipt['HEAD_metadata_HTTP']!=self.source_probe['HEAD_http']:
            receipt['HEAD_metadata_HTTP']=self.source_probe['HEAD_http'];json_write(self.receipt,receipt)
        print(json.dumps({'download_complete':self.complete,'output':str(self.args.out) if self.complete else str(self.partial),'receipt':str(self.receipt),'state':str(self.state_path),'error_category':error,'no_signed_redirect_URL_logged':True}),flush=True)
        return 0 if self.complete else 1

def main():
    ap=argparse.ArgumentParser(__doc__);ap.add_argument('--page',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--partial',type=Path);ap.add_argument('--prefix-bytes',type=int,required=True);ap.add_argument('--expected-bytes',type=int,default=TOTAL);ap.add_argument('--max-seconds',type=int,default=1800);ap.add_argument('--span-mib',type=int,default=64);ap.add_argument('--resume-spans',action='store_true');ap.add_argument('--curl',default='curl.exe');args=ap.parse_args();assert args.expected_bytes==TOTAL and 60<=args.max_seconds<=7200 and 8<=args.span_mib<=256
    def stop(*_):
        global STOP
        STOP=True
    signal.signal(signal.SIGINT,stop);signal.signal(signal.SIGTERM,stop);return Download(args).run()

if __name__=='__main__':raise SystemExit(main())
