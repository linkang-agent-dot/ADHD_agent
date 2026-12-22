"""Original-speed GIF encoding with an exact native solid-background palette mapping."""
import hashlib,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageSequence

def encode_original_gif(path,frames,fps,max_bytes=None,durations_seconds=None):
    path=Path(path);bg=frames[0].getpixel((0,0))
    atlas=Image.new('RGB',(128*min(10,len(frames)),128*math.ceil(len(frames)/10)))
    for i,frame in enumerate(frames):atlas.paste(frame.resize((128,128)),((i%10)*128,(i//10)*128))
    palette=atlas.quantize(colors=255,method=Image.Quantize.MEDIANCUT)
    data=palette.getpalette()[:765]+list(bg);palette.putpalette(data)
    native=durations_seconds if durations_seconds is not None else [1/fps]*len(frames)
    assert len(native)==len(frames) and all(d>0 for d in native)
    original_source_duration=sum(native);original_source_frames=len(frames)
    boundaries=[0]+[round(t*100) for t in np.cumsum(native)]
    durations=[(boundaries[i+1]-boundaries[i])*10 for i in range(len(frames))];assert all(d>=0 for d in durations)
    # GIF has 10 ms ticks: retain native archives but omit unrepresentable zero-tick holds.
    kept=[i for i,d in enumerate(durations) if d>0];assert kept
    omitted=[i for i,d in enumerate(durations) if d==0]
    frames=[frames[i] for i in kept];native=[native[i] for i in kept];durations=[durations[i] for i in kept]
    for size in [768,512,384,320,256]:
        converted=[]
        for source in frames:
            image=source.copy();image.thumbnail((size,size),Image.Resampling.LANCZOS)
            q=image.quantize(palette=palette,dither=Image.Dither.FLOYDSTEINBERG)
            indices=np.asarray(q).copy();indices[np.all(np.asarray(image)==bg,axis=2)]=255
            q=Image.fromarray(indices);q.putpalette(data);converted.append(q)
        converted[0].save(path,save_all=True,append_images=converted[1:],duration=durations,loop=0,disposal=1,optimize=False)
        expected=[]
        for frame,ms in zip(converted,durations):expected.extend([hashlib.sha256(frame.convert('RGB').tobytes()).hexdigest()]*(ms//10))
        actual_timeline=[]
        with Image.open(path) as decoded:
            actual=0;count=decoded.n_frames
            for frame in ImageSequence.Iterator(decoded):
                ms=frame.info.get('duration',0);actual+=ms;rgb=frame.convert('RGB');assert rgb.getpixel((0,0))==bg
                actual_timeline.extend([hashlib.sha256(rgb.tobytes()).hexdigest()]*(ms//10))
        assert actual==sum(durations) and actual_timeline==expected
        if max_bytes is None or path.stat().st_size<=max_bytes:break
    assert max_bytes is None or path.stat().st_size<=max_bytes
    return {'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size,'duration_ms':actual,'frames':count,'size':converted[0].size,
            'speed':1.0,'source_fps':fps,'GIF_time_quantization_ms_max':max(abs(d-native[i]*1000) for i,d in enumerate(durations)),
            'source_duration_seconds':original_source_duration,'original_source_frames':original_source_frames,
            'zero_ms_quantized_frames_omitted':len(omitted),'zero_ms_quantized_source_frame_indices':omitted,
            'decoded10ms_timeline_matches_quantized_native_frames':True,
            'background_rgb':list(bg),'native_exact_background_mask_forced_to_palette_index':255}
