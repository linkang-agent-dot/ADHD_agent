"""Single candidate, no cookies/login/retries; only50sec source section on D:."""
import json,hashlib,subprocess,shutil,sys
from pathlib import Path
import yt_dlp
from yt_dlp.utils import download_range_func
P=Path(r'D:\gamelab_cache\la_public_sources_20261118\pirate_0420_0510')
P.mkdir(parents=True,exist_ok=True)
URL='https://www.youtube.com/watch?v=-3LTr2sIDF0'
class Log:
    def debug(self,s):
        with (P/'yt_dlp.log').open('a',encoding='utf8') as f:f.write(s+'\n')
    info=debug
    warning=debug
    error=debug
def main():
    result={'url':URL,'requested_source_range_seconds':[260,310],'max_new_media_bytes':50000000,'cookies_or_login':False,'retries':0,'frames':[]}
    opts={'format':'bestvideo[height<=720][filesize<40000000]','outtmpl':str(P/'source_0420_0510.%(ext)s'),'download_ranges':download_range_func(None,[(260,310)]),'max_filesize':50000000,'retries':0,'fragment_retries':0,'extractor_retries':0,'socket_timeout':20,'noplaylist':True,'quiet':True,'no_warnings':True,'logger':Log(),'external_downloader_args':{'ffmpeg':['-fs','50000000']}}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info=ydl.extract_info(URL,download=True)
        result['metadata']={k:info.get(k) for k in ['id','title','uploader','upload_date','duration','format_id','width','height','filesize','section_start','section_end']}
        # Source chosen full-stream known size<40MB, even though only selected interval requested.
        assert info.get('filesize',40000000)<40000000
        media=next(x for x in P.glob('source_0420_0510.*') if x.suffix in ['.mp4','.webm','.mkv'])
        assert media.stat().st_size<=50000000
        result['clip']={'path':str(media),'bytes':media.stat().st_size,'sha256':hashlib.sha256(media.read_bytes()).hexdigest()}
        ff=shutil.which('ffmpeg');assert ff
        for source_t in [265,275,285,295,305]:
            image=P/f'original_{source_t//60:02d}{source_t%60:02d}.png'
            run=subprocess.run([ff,'-hide_banner','-loglevel','error','-ss',str(source_t-260),'-i',str(media),'-frames:v','1',str(image)],capture_output=True,text=True,timeout=30)
            if run.returncode:raise RuntimeError('ffmpeg frame extraction failed '+run.stderr[:200])
            result['frames'].append({'source_time_seconds_requested':source_t,'path':str(image),'bytes':image.stat().st_size,'sha256':hashlib.sha256(image.read_bytes()).hexdigest()})
        result['status']='downloaded limited source section, frames pending visual review'
    except Exception as e:
        result['status']='single attempt failed, stop without retry or alternate source'
        result['error']=str(e)[:1600]
    result['new_files_total_bytes']=sum(x.stat().st_size for x in P.iterdir() if x.is_file())
    (P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False)[:4000])
if __name__=='__main__':main()
