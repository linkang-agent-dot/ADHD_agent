import subprocess, json, os, glob
from PIL import Image
out={}
os.makedirs('thumbs',exist_ok=True)
for f in sorted(glob.glob('files/*')):
    n=os.path.basename(f); s={'bytes':os.path.getsize(f)}
    if n.endswith('.mp4'):
        j=json.loads(subprocess.run(['ffprobe','-v','error','-print_format','json','-show_streams','-show_format',f],capture_output=True).stdout)
        v=[x for x in j['streams'] if x['codec_type']=='video'][0]; a=[x for x in j['streams'] if x['codec_type']=='audio']
        fr=v.get('avg_frame_rate','0/1'); num,den=fr.split('/'); fps=float(num)/float(den) if float(den) else 0
        dur=float(j['format'].get('duration',0)); br=int(j['format'].get('bit_rate',0))
        s.update(w=v['width'],h=v['height'],fps=round(fps,2),dur=round(dur,2),kbps=round(br/1000),vcodec=v['codec_name'],audio=bool(a),frames=v.get('nb_frames'))
        th='thumbs/'+n+'.jpg'
        subprocess.run(['ffmpeg','-y','-v','error','-i',f,'-vf','select=eq(n\,0)','-vframes','1',th])
        im=Image.open(th); im.thumbnail((360,360)); im.save(th,quality=80)
    else:
        im=Image.open(f); s.update(w=im.width,h=im.height,mode=im.mode)
        im=im.convert('RGBA'); im.thumbnail((240,240)); bg=Image.new('RGBA',im.size,(60,60,60,255)); 
        # 棋盘底显透明
        for y in range(0,im.height,12):
            for x in range(0,im.width,12):
                if (x//12+y//12)%2: bg.paste((90,90,90,255),(x,y,x+12,y+12))
        bg.alpha_composite(im); bg.convert('RGB').save('thumbs/'+n+'.jpg',quality=80)
    out[n]=s; print(n,s)
json.dump(out,open('specs.json','w'),indent=1)
