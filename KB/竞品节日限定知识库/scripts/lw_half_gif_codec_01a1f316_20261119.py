"""Native per-frame timing, exact solid background, decoded10ms timeline validation."""
import hashlib,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageSequence
def encode_timeline_gif(path,frames,durations_seconds,fps,max_bytes=None):
 path=Path(path);assert len(frames)==len(durations_seconds) and all(d>0 for d in durations_seconds)
 bg=frames[0].getpixel((0,0));atlas=Image.new('RGB',(128*min(10,len(frames)),128*math.ceil(len(frames)/10)))
 for i,frame in enumerate(frames):atlas.paste(frame.resize((128,128)),((i%10)*128,(i//10)*128))
 palette=atlas.quantize(colors=255,method=Image.Quantize.MEDIANCUT);data=palette.getpalette()[:765]+list(bg);palette.putpalette(data)
 elapsed=0;ticks=0;durations=[]
 for seconds in durations_seconds:
  elapsed+=seconds;new_ticks=round(elapsed*100);durations.append((new_ticks-ticks)*10);ticks=new_ticks
 original_source_duration=sum(durations_seconds);original_source_frames=len(frames)
 assert all(d>=0 for d in durations)
 kept=[i for i,d in enumerate(durations) if d>0];assert kept
 frames=[frames[i] for i in kept];durations_seconds=[durations_seconds[i] for i in kept];durations=[durations[i] for i in kept]
 for size in [768,512,384,320,256]:
  converted=[]
  for source in frames:
   image=source.copy();image.thumbnail((size,size),Image.Resampling.LANCZOS);q=image.quantize(palette=palette,dither=Image.Dither.FLOYDSTEINBERG)
   indices=np.asarray(q).copy();indices[np.all(np.asarray(image)==bg,axis=2)]=255;q=Image.fromarray(indices);q.putpalette(data);converted.append(q)
  converted[0].save(path,save_all=True,append_images=converted[1:],duration=durations,loop=0,disposal=1,optimize=False)
  expected=[]
  for frame,ms in zip(converted,durations):expected.extend([hashlib.sha256(frame.convert('RGB').tobytes()).hexdigest()]*(ms//10))
  actual=[];total=0
  with Image.open(path) as decoded:
   count=decoded.n_frames
   for frame in ImageSequence.Iterator(decoded):
    ms=frame.info['duration'];total+=ms;rgb=frame.convert('RGB');assert rgb.getpixel((0,0))==bg;actual.extend([hashlib.sha256(rgb.tobytes()).hexdigest()]*(ms//10))
  assert actual==expected and total==sum(durations)
  if max_bytes is None or path.stat().st_size<=max_bytes:break
 assert max_bytes is None or path.stat().st_size<=max_bytes
 return {'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'duration_ms':total,'frames':count,'size':converted[0].size,'speed':1.0,'source_fps':fps,'source_duration_seconds':original_source_duration,'original_source_frames':original_source_frames,'zero_ms_quantized_frames_omitted':original_source_frames-len(frames),'per_frame_source_hold_preserved':True,'decoded10ms_timeline_matches_quantized_native_frames':True,'GIF_time_quantization_ms_max':max(abs(ms-s*1000) for ms,s in zip(durations,durations_seconds)),'background_rgb':list(bg),'native_exact_background_mask_forced_to_palette_index':255}
