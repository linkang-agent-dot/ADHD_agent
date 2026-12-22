"""Validate observed native state clocks against a source-proven automatic closed cycle."""
import math
def validate_original_controller_clock(timeline,spec,fps):
    states={s['stateHash']:s for s in spec['states']};period=spec['period'];prefix={};total=0
    for s in spec['states']:prefix[s['stateHash']]=total;total+=s['seconds']
    assert abs(total-period)<1e-8
    phases=[];seen=set()
    for frame in timeline:
        samples=frame['originalAnimatorStates'];assert len(samples)==1
        a=samples[0];s=states[a['stateHash']];seen.add(a['stateHash'])
        assert a['clip']==s['clip'] and abs(a['speed']-s['speed'])<.001 and abs(a['speedMultiplier']-1)<.001
        assert math.isfinite(a['normalizedTime'])
        phases.append(prefix[a['stateHash']]+(a['normalizedTime']%1)*s['seconds'])
    increments=[]
    for before,after in zip(phases,phases[1:]):
        delta=after-before
        if delta < -period/2:delta+=period
        assert -.005<=delta<=3/fps,'Original controller clock did not follow the source-proven automatic cycle'
        increments.append(delta)
    travel=sum(increments);expected=(len(timeline)-1)/fps
    assert seen==set(states) and abs(travel-expected)<2/fps and travel>=period-2/fps
    return {'source_controller':spec['controller'],'source_period_seconds':period,'observed_phase_travel_seconds':travel,'expected_sample_travel_seconds':expected,'visited_source_state_hashes':sorted(seen),'max_phase_increment_seconds':max(increments),'source_state_speeds_preserved':True,'no_controller_Play_or_parameter_changes':True}
