"""Validate the original manager clock and its authored trimmed named-animation intervals."""
import hashlib,json
from pathlib import Path

def validate_original_managed_timeline(frames,request,done,source_root_sha256):
    proof=request['originalManagedTimelineProof'];p=Path(proof['path'])
    assert hashlib.sha256(p.read_bytes()).hexdigest()==proof['sha256']
    source=json.loads(p.read_text(encoding='utf-8'));spec=source['native_spec']
    assert spec==request['originalManagedTimelineSpec'] and source['source']['sha256']==source_root_sha256
    assert abs(spec['duration']-done['source_duration_seconds'])<.00001
    clocks=[f['originalManagedTimelineState'] for f in frames]
    assert all(c['name']==spec['name'] and c['origin']==spec['originAssetName'] and c['optimization']==spec['optimizationAssetName'] and c['sourceManagerEnabled'] and c['sourceAutoPlay'] for c in clocks)
    running=[c['running'] for c in clocks];loop=[c['loop'] for c in clocks]
    assert all(0<=v<spec['duration']+.00001 for v in loop)
    expected=(len(frames)-1)/done['fps'];span=running[-1]-running[0]
    assert abs(span-expected)<.015 and max(loop)-min(loop)>=spec['duration']-2/done['fps']
    assert all(abs((c['running']-running[0])-f['actual_engine_time'])<.015 for f,c in zip(frames,clocks))
    clips=[]
    for item in source['source_first_entry']['animationClips']:
        if not item['animation']['m_PathID']:continue
        samples=[s for f in frames for s in f['simpleStates'] if s['path'].endswith('/'+item['state'])]
        assert len(samples)==len(frames) and all(s['clip'] and s['length']>0 for s in samples)
        times=[s['time'] for s in samples];observed=max(times)-min(times)
        required=min(item['duration']*abs(item['timeScale']),samples[0]['length'])
        assert observed>=required-2/done['fps'],(item['state'],observed,required)
        clips.append({'state':item['state'],'original_trimmed_duration':item['duration'],'original_time_scale':item['timeScale'],'sampled_time_min':min(times),'sampled_time_max':max(times),'clip':samples[0]['clip']})
    assert len(clips)==spec['nonnullAnimations']
    return {'source_proof':proof,'automatic_first_entry':spec['name'],'period_seconds':spec['duration'],'original_running_clock_span':span,'original_loop_clock_span':max(loop)-min(loop),'original_named_animation_intervals':clips,'native_director_forced_loop':False,'host_play_or_time_override':False}
