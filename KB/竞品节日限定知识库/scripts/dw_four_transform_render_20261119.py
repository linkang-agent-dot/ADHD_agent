"""Use the validated renderer with an isolated four-Transform batch root."""
import sys,inspect,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dw_single_rig_render_20261119 as renderer
renderer.BASE=renderer.BASE/'four_transform'
renderer.original.BASE=renderer.BASE/'models'
args=sys.argv[sys.argv.index('--')+1:]
assert len(args)==1
if args[0]=='WorldTroopSkin_FoodCar':
    code=inspect.getsource(renderer.original.animated_glb)
    needle="(folder/(name+'.glb')).read_bytes()"
    assert code.count(needle)==1
    code=code.replace(needle,"(folder/(name+'_native_skin.glb')).read_bytes()")
    namespace=dict(renderer.original.__dict__);exec(compile(code,__file__,'exec'),namespace)
    renderer.original.animated_glb=namespace['animated_glb']
renderer.render(args[0])
if args[0]=='WorldTroopSkin_FoodCar':
    folder=renderer.BASE/'models'/args[0];p=folder/'playback_evidence_source_basis.json';d=json.loads(p.read_text(encoding='utf-8'));d['native_skin_restoration']=json.loads((folder/'native_skin_restoration.json').read_text(encoding='utf-8'));d['source_files_sha256']['WorldTroopSkin_FoodCar_native_skin.glb']=hashlib.sha256((folder/'WorldTroopSkin_FoodCar_native_skin.glb').read_bytes()).hexdigest();p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
