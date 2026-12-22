"""One read-only instrumented replay to locate the measured basket→reward task."""
from pathlib import Path
import types,sys,json
HERE=Path(__file__).parent;source=(HERE/'performance_recheck.py').read_text(encoding='utf-8').split('for trial in range(2):',1)[0];ns={'__file__':str(HERE/'performance_recheck.py')};exec(compile(source,str(HERE/'performance_recheck.py'),'exec'),ns);mod=ns['mod']
probe=r'''
window.__perf.nativeCalls=[];
function timed(object,key){const old=object[key];object[key]=function(...args){const t=performance.now();try{return old.apply(this,args)}finally{const dt=performance.now()-t;if(__perf.running&&dt>.15)__perf.nativeCalls.push({method:key,t,ms:dt,phase:window.fishingPrototype?.getPhase()})}}}
timed(HTMLCanvasElement.prototype,'toDataURL');timed(HTMLMediaElement.prototype,'pause');timed(HTMLMediaElement.prototype,'play');timed(Storage.prototype,'setItem');
for(const k of ['drawImage','fillText','strokeText','getImageData'])timed(CanvasRenderingContext2D.prototype,k);
'''
mod.INIT+=probe;sys.argv=[str(HERE/'probe_result_cost.py'),'probe','--html','after','--runs','1','--offset','2','--trace-profile','standard'];mod.main();path=ns['R']/'probe/run-3.json';p=json.loads(path.read_text(encoding='utf-8'));calls=sorted(p['nativeCalls'],key=lambda x:x['ms'],reverse=True);(ns['R']/'native-cost-probe.json').write_text(json.dumps({'source_sha256':p['source_sha256'],'note':'one instrumented current-build run, excluded from paired metrics','top_calls':calls[:30]},ensure_ascii=False,indent=2),encoding='utf-8');print('TOP NATIVE CALLS',json.dumps(calls[:12],ensure_ascii=False),flush=True)
