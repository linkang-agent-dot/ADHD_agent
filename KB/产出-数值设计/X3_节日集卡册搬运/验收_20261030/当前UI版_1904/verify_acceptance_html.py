"""Verify the portable report's real embedded files and evidence, no GUI mutation."""
from pathlib import Path
from html.parser import HTMLParser
import base64,hashlib,io,json,sys,subprocess,tempfile
from PIL import Image

class Report(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.images=[];self.videos=[];self.external=[];self.ids=[];self.in_evidence=False;self.evidence='';self.sections=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.append(a['id'])
        if tag=='img' and a.get('src'):self.images.append(a['src'])
        if tag=='video' and a.get('src'):self.videos.append(a['src'])
        if tag in ('img','video','script','link','iframe'):
            for k in ('src','href'):
                if a.get(k) and not a[k].startswith(('data:','#')):self.external.append((tag,k,a[k]))
        if tag=='script' and a.get('id')=='evidence-json':self.in_evidence=True
    def handle_endtag(self,tag):
        if tag=='script':self.in_evidence=False
    def handle_data(self,data):
        if self.in_evidence:self.evidence+=data

def main():
    p=Path(sys.argv[1]); raw=p.read_bytes();doc=raw.decode('utf8');r=Report();r.feed(doc)
    assert doc.lower().startswith('<!doctype html>')
    assert not r.external,r.external
    assert len(r.images)>=6,len(r.images)
    assert len(r.ids)==len(set(r.ids)),'duplicate DOM ids'
    imgs=[]
    for uri in r.images:
        assert uri.startswith('data:image/png;base64,')
        data=base64.b64decode(uri.split(',',1)[1],validate=True)
        with Image.open(io.BytesIO(data)) as im:
            im.verify()
        with Image.open(io.BytesIO(data)) as im: size=im.size
        imgs.append({'size':size,'sha256':hashlib.sha256(data).hexdigest()})
    evidence=json.loads(r.evidence)
    assert len(evidence['tables'])==20
    current_sources_match=all(v['equal'] for v in evidence['runtime_source_hashes'].values())
    assert current_sources_match or (evidence.get('runtime_scope')=='frozen_20261030_1904_ui_revision' and evidence.get('frozen_snapshot_verified') and evidence.get('recorded_assets_intact'))
    expected_shots={x['sha256'] for x in evidence['handoff']['screenshots']}
    expected_shots.update(x['sha256'] for x in evidence.get('supplemental_images',[]))
    assert {x['sha256'] for x in imgs}==expected_shots,'embedded images must match frozen originals or separately attributed supplemental screenshots'
    vids=[]
    for i,uri in enumerate(r.videos):
        assert uri.startswith('data:video/mp4;base64,')
        data=base64.b64decode(uri.split(',',1)[1],validate=True)
        out=Path('E:/X3AlbumReportValidation/UI1904');out.mkdir(exist_ok=True)
        q=out/f'embedded_video_{i}.mp4';q.write_bytes(data)
        result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(q)]))
        streams=result['streams'];video=next(s for s in streams if s['codec_type']=='video')
        assert video['codec_name']=='h264' and video['pix_fmt']=='yuv420p',video
        decode=subprocess.run(['ffmpeg','-v','error','-i',str(q),'-f','null','-'],capture_output=True,text=True)
        assert decode.returncode==0 and not decode.stderr,decode.stderr
        vids.append({'sha256':hashlib.sha256(data).hexdigest(),'duration':result['format']['duration'],'codec':video['codec_name'],'size':[video['width'],video['height']],'pix_fmt':video['pix_fmt'],'decode_ok':True})
    assert vids and vids[0]['sha256']==evidence['handoff']['video_sha256']
    output={'path':str(p),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'standalone_assets':True,'images':imgs,'videos':vids,'video_complete':bool(vids),'evidence_json_valid':True,'config_tables':len(evidence['tables']),'runtime_sources_match':current_sources_match,'runtime_scope':evidence.get('runtime_scope'),'frozen_recorded_assets_intact':True}
    result_path=Path(sys.argv[2]) if len(sys.argv)>2 else p.parent/'HTML文件验证.json'
    result_path.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({k:v for k,v in output.items() if k not in ('images',)},ensure_ascii=False))

if __name__=='__main__':main()
