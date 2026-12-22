# -*- coding: utf-8 -*-
"""R6 新台词豆包配音：用法 python gen_voice.py P3 P4 ...（每句 3 条，去首尾静音、内部停顿压 ≤0.3s，ASR 核字、F0 起伏挑）。"""
import json,subprocess,sys,os,re,urllib.request,ssl
import numpy as np, librosa
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,"配音")
FACE=r"C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\refs\Amina_face.png"
CALL=os.path.expanduser(r"~\.claude\skills\grfal-api\scripts\call_grfal.py")
S=json.load(open(os.path.join(HERE,"剧本_R6.json"),encoding="utf-8"))
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
HEAD=("【只要干声：不要任何环境音、配乐、音效】按图中人物的脸定音色：二十出头的年轻女性，成熟自信、主动又温柔，和恋人独处时的低语。"
      "像真人演员，绝对不要朗读腔、播音腔；有呼吸声、气声和笑意，语速有快慢，停顿很短（不超过半秒）。只念下面这一句，表演指导写在括号里：\n")
AF=("silenceremove=start_periods=1:start_threshold=-44dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-44dB:start_silence=0.15,areverse,"
    "silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-44dB:stop_silence=0.3")
strip=lambda s:re.sub(r"[，。？！、,.?!…\s\[\]a-zA-Z笑嗯]","",s)
recf=os.path.join(V,"挑选记录.json"); res=json.load(open(recf,encoding="utf-8")) if os.path.exists(recf) else {}
for sh in S["shots"]:
    lid=sh.get("line_id")
    if lid not in sys.argv[1:]: continue
    best=None; res[lid]=[]
    for take in "abc":
        r=subprocess.run([sys.executable,CALL,"--tool","audio_scene","--params",json.dumps({"prompt":HEAD+f"（{sh['acting']}）{sh['line']}","output_format":"mp3"},ensure_ascii=False),
                          "--file",f"image_url={FACE}","--sync"],capture_output=True,text=True,encoding="utf-8",errors="replace",env=dict(os.environ,PYTHONIOENCODING="utf-8"))
        u=re.findall(r'https?://[^"\s]+\.(?:mp3|wav)',r.stdout)
        if not u: print(lid,take,"FAIL",r.stdout[-120:].replace("\n"," ")); continue
        raw=os.path.join(V,f"{lid}_{take}_raw.mp3"); out=os.path.join(V,f"{lid}_{take}.wav")
        with urllib.request.urlopen(u[0],context=ctx) as resp, open(raw,"wb") as f: f.write(resp.read())
        subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",AF,"-ar","44100","-ac","1",out],check=True)
        a=subprocess.run([sys.executable,CALL,"--tool","transcribe_audio","--params","{}","--file",f"audio_path={out}","--sync"],capture_output=True,text=True,encoding="utf-8",errors="replace",env=dict(os.environ,PYTHONIOENCODING="utf-8"))
        m=re.search(r'"text"\s*:\s*"([^"]*)"',a.stdout); asr=m.group(1) if m else ""
        y,sr=librosa.load(out,sr=16000); f0,_,_=librosa.pyin(y,fmin=80,fmax=600,sr=sr); f0=f0[~np.isnan(f0)]
        var=float(np.std(12*np.log2(f0/np.median(f0)))) if len(f0) else 0
        rec={"take":take,"asr":asr,"ok":strip(asr)==strip(sh["line"]),"dur":round(len(y)/sr,2),"f0_med":round(float(np.median(f0))) if len(f0) else 0,"var":round(var,2)}
        res[lid].append(rec); print(lid,rec,flush=True)
        if rec["ok"] and (best is None or rec["var"]>best["var"]): best=rec
    res[lid+"_pick"]=best["take"] if best else None
    json.dump(res,open(recf,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
