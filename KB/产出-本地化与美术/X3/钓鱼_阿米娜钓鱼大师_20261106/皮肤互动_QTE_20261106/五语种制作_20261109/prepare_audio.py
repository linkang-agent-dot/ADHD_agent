"""Locally align the three generated paragraphs and prepare independent voice cues."""
from pathlib import Path
import argparse, difflib, json, re, subprocess, wave
from faster_whisper import WhisperModel

ROOT=Path(__file__).resolve().parent
TEXT=json.loads((ROOT/'台词_五语候选.json').read_text(encoding='utf-8'))
OLD=ROOT.parent/'首段视频_至QTE1_20261109'
def norm(s):return re.sub(r'[^\w]+','',s.casefold(),flags=re.UNICODE)
def ff(args):
    p=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*args],capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace'))
def duration(p):
    with wave.open(str(p),'rb') as w:return w.getnframes()/w.getframerate()
def save_line(code,i,source,start,end,heard,score):
    out=ROOT/'音频'/code;out.mkdir(parents=True,exist_ok=True)
    clip=out/f'L{i:02d}_对白.wav'
    ff(['-i',str(source),'-ss',str(start),'-t',str(end-start),'-ar','48000','-ac','1','-c:a','pcm_s16le',str(clip)])
    dur=duration(clip);lead=.3 if code=='zh' and i==1 else .2
    driver=out/f'L{i:02d}_驱动.wav'
    drive_dur=max(5,round((dur+lead+.7)*2+.5)/2)
    ff(['-i',str(clip),'-af',f'adelay={round(lead*1000)}:all=1,apad,atrim=duration={drive_dur}','-ar','48000','-ac','1','-c:a','pcm_s16le',str(driver)])
    return {'line':i,'text':TEXT[code]['lines'][i-1],'heard_asr':heard,'alignment_score':score,'source':str(source),'source_range':[start,end], 'voice':str(clip),'driver':str(driver),'voice_duration':dur,'lead':lead,'driver_duration':drive_dur,'target_cut_seconds':round(dur+lead+.35,4)}

ap=argparse.ArgumentParser();ap.add_argument('--languages',default='zh,en,ru,de,fr');args=ap.parse_args()
model=None
for code in args.languages.split(','):
    out=ROOT/'音频'/code;target=out/'三句切分.json'
    if target.exists():print(code,'already aligned',flush=True);continue
    if code=='zh':
        rows=[]
        for i in range(1,4):
            p=OLD/'配音候选'/f'Amina_L{i:02d}_配音候选.wav'
            rows.append(save_line(code,i,p,0,duration(p),TEXT[code]['lines'][i-1],1.))
    else:
        src=out/f'{code}_三句原生配音.wav'
        if not src.is_file():print(code,'audio pending',flush=True);continue
        checked=out/'无提示复核转录.json'
        if not checked.exists():
            if model is None:model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
            segs,info=model.transcribe(str(src),language=code,word_timestamps=True,beam_size=5,condition_on_previous_text=False,vad_filter=True)
            checked.write_text(json.dumps([{'start':s.start,'end':s.end,'text':s.text,'words':[{'word':w.word,'start':w.start,'end':w.end,'p':w.probability} for w in s.words or []]} for s in segs],ensure_ascii=False,indent=2),encoding='utf-8')
        segments=json.loads(checked.read_text(encoding='utf-8'))
        words=[w for s in segments for w in s['words'] if norm(w['word'])]
        if len(words)<3:raise RuntimeError(code+': ASR has insufficient words')
        n=len(words);expected=list(map(norm,TEXT[code]['lines']));best=None
        for a in range(1,n-1):
            for b in range(a+1,n):
                groups=[words[:a],words[a:b],words[b:]]
                scores=[difflib.SequenceMatcher(None,norm(''.join(w['word'] for w in g)),expected[i]).ratio() for i,g in enumerate(groups)]
                gaps=[words[a]['start']-words[a-1]['end'],words[b]['start']-words[b-1]['end']]
                score=sum(scores)/3+sum(min(max(g,0),1.5)*.02 for g in gaps)
                if best is None or score>best[0]:best=(score,groups,scores,gaps)
        _,groups,scores,gaps=best
        if min(scores)<.65:raise RuntimeError(code+': text mismatch '+str(scores))
        rows=[];total=duration(src)
        for i,g in enumerate(groups,1):
            start=max(0,g[0]['start']-.10);end=min(total,g[-1]['end']+.18)
            if i<3:end=min(end,groups[i][0]['start']-.05)
            if i>1:start=max(start,groups[i-2][-1]['end']+.05)
            rows.append(save_line(code,i,src,start,end,''.join(w['word'] for w in g).strip(),scores[i-1]))
    target.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    print(code,json.dumps([{'line':r['line'],'text':r['heard_asr'],'score':r['alignment_score'],'duration':r['voice_duration']} for r in rows],ensure_ascii=False),flush=True)
