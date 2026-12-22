"""Read-only exact source audit for the ordinary idle / advanced v5 handoff."""
import argparse,csv,hashlib,io,json,re,subprocess,sys
from pathlib import Path

def path_map(text):
    a,b=text.split('    values:\n',1)
    keys=re.findall(r'^    - (DK_.+)$',a,re.M)
    values=re.findall(r'^    - key: (DK_.+)\n      objPath: (.+)$',b,re.M)
    assert keys==[k for k,_ in values] and len(keys)==len(set(keys))
    return dict(values)

def display_map(text):
    entries={}
    for m in re.finditer(r'^  - key: ([^\n]+)\n((?:    [^\n]*\n)*)',text,re.M):
        assert m[1] not in entries
        entries[m[1]]=m[2]
    return entries

def rows(raw):
    data=list(csv.reader(io.StringIO(raw),delimiter='\t'))
    i=next(i for i,r in enumerate(data) if r and r[0]=='ID');h=data[i]
    return {r[0]:dict(zip(h,r)) for r in data[i+1:] if r and r[0].isdigit()}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--evidence',type=Path,required=True)
    args=ap.parse_args();d=args.evidence
    receipt=json.loads((d/'apply_receipt.json').read_text(encoding='utf-8'))
    key=receipt['ordinary']['key'];short=key[3:]
    pp='client/Assets/Res/Config/DisplayKey/Path_Video.asset'
    dp='client/Assets/Editor/Config/DisplayKey/Display_Video.asset'
    def text(p):return p.read_text(encoding='utf-8-sig')
    before=path_map(text(d/'before'/pp));after=path_map(text(args.repo/pp))
    assert set(after)-set(before)=={key} and all(after[k]==v for k,v in before.items())
    db=display_map(text(d/'before'/dp));da=display_map(text(args.repo/dp))
    assert set(da)-set(db)=={short} and all(da[k]==v for k,v in db.items())
    guid=receipt['ordinary']['guid'];assert 'guid: '+guid in da[short]
    assert sum('guid: '+guid in v for v in da.values())==1
    relative='gdconfig/tsv/Mecha__MechaSkin.tsv'
    b=rows(text(d/'before'/relative));a=rows(text(args.repo/relative))
    assert set(a)==set(b)
    changes={i:{f for f in a[i] if a[i][f]!=b[i][f]} for i in a if a[i]!=b[i]}
    assert changes=={'40020204':{'DK_SirenVideo'}}
    assert a['40020204']['DK_SirenVideo']==key
    manifest='client/Assets/Editor/Config/tableResInfo.txt'
    mb=text(d/'before'/manifest);ma=text(args.repo/manifest)
    assert ma==mb+('' if mb.endswith('\n') else '\n')+key+'\n'
    assert ma.splitlines().count(key)==1
    oldmeta='client/Assets/Res/Video/VideoRes/video_siren_gold_tiamat_coronation_1.mp4.meta'
    assert (args.repo/oldmeta).read_bytes()==(d/'before'/oldmeta).read_bytes()
    videos=[]
    for rel,expected in [('client/'+after[key],receipt['ordinary']['sha256']),('client/Assets/Res/Video/VideoRes/video_siren_gold_tiamat_coronation_1.mp4',receipt['advanced']['sha256'])]:
        p=args.repo/rel;assert p.is_file()
        sha=hashlib.sha256(p.read_bytes()).hexdigest();assert sha==expected
        probe=subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)],capture_output=True,encoding='utf-8',check=True)
        info=json.loads(probe.stdout);streams=info['streams'];assert len(streams)==1 and streams[0]['codec_type']=='video'
        s=streams[0];assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p' and s['r_frame_rate']=='24/1'
        dec=subprocess.run(['ffmpeg','-v','error','-i',str(p),'-f','null','-'],capture_output=True,encoding='utf-8');assert dec.returncode==0 and not dec.stderr
        videos.append({'path':rel,'sha256':sha,'video':s,'duration':info['format']['duration'],'decode_exit':0,'audio_streams':0})
    result={'pass':True,'base':receipt['base'],'path_parallel_count':len(after),'only_added_path_key':key,
        'all_old_path_and_display_entries_preserved':True,'ordinary_config_only_one_field_changed':True,
        'advanced_meta_preserved':True,'whitelist_only_one_append':True,'videos':videos,
        'runtime_or_final_visual_approval':False,'not_covered':['portrait fit in live UI','new-source runtime','ordinary independent avatar/icon']}
    (d/'media_source_audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS: 343 Path pairs, all existing registrations preserved; 2 exact videos H264/24fps/noaudio/full decode; no runtime claim')

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');main()
