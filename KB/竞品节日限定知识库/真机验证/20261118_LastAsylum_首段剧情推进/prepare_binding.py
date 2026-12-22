"""Inspect existing original UI sources; no device control or D writes."""
import json
from pathlib import Path
case=Path(__file__).parent
data=Path(r'D:\gamelab_cache\_awm\20261117\last_asylum_smoke')
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
apk=read(case/'md_guidebigdialogue_apk_nodes.json')
hot=read(data/'story_source/md_guidebigdialogue_nodes.json')
path='MD_GuideBigDialogue/BottomAnchor/TweenContent/m_BgClick'
facts=[]
for source in [apk,hot]:
    n=next(n for n in source['nodes'] if n['path']==path)
    widget=next(c['fields'] for c in n['components'] if c['script']=='UISprite')
    box=next(c['fields'] for c in n['components'] if c['type']=='BoxCollider')
    root=next(n for n in source['nodes'] if n['path']=='MD_GuideBigDialogue')
    inject=next(c['fields']['injects'] for c in root['components'] if c['script']=='ObjectContainer')
    assert next(x['o']['m_PathID'] for x in inject if x['n']=='m_BgClick')==n['game_object']
    lua=next(c['fields']['luaPath'] for c in root['components'] if c['script']=='LuaWindows')
    assert lua=='UIs.Guide.GuideBigDialogue'
    facts.append({'path':path,'active':n['active'],'transform':n['transform'],
        'widget':{k:widget[k] for k in ['mWidth','mHeight','mPivot','mDepth','autoResizeBoxCollider']},
        'box':{k:box[k] for k in ['m_Size','m_Center','m_Enabled']},'lua':lua})
assert facts[0]==facts[1],'Do not assume APK/exported UI use the same click target'
assert facts[0]['box']['m_Size']['x']==4000 and facts[0]['box']['m_Size']['y']==4000
assert facts[0]['widget']['mWidth']==4000 and facts[0]['widget']['mHeight']==4000
scene=read(data/'story_source/startup_level0_nodes.json')
r=next(n for n in scene['nodes'] if n['path']=='UI Root')
camera=next(c['fields'] for n in scene['nodes'] if n['path']=='UI Root/Camera' for c in n['components'] if c['type']=='Camera')
assert camera['orthographic'] and camera['orthographic size']==1 and camera['m_NormalizedViewPortRect']==dict(x=0,y=0,width=1,height=1)
scale=r['transform']['m_LocalScale']['y']
proof={'original_and_exported_click_fields_equal':True,'original_bundle_bytes_identical':False,
    'click_target':facts[0],'callback':'GuideBigDialogue.OnAwake: m_BgClick -> OnClickBg -> NextDialog (500ms guard)',
    'static_projection':{'root_scale':scale,'orthographic_size':1,'viewport':[0,0,1,1],
        'bg_center_local_y':-815+240,'half_size_local':2000,
        'center_inside_static_box':abs(-815+240)<2000,
        'candidate':'Current full Unity surface center, only after current first Plague Doctor dialogue matches. No screenshot-derived button point.'},
    'limits':'UIRoot custom runtime scaling and current hotfix identity are not certified. Original APK/exported background binding and large collider agree. One ordinary dialogue advance only; observe immediately, no blind repeats.'}
save(case/'dialog-binding.json',proof)
old=read(case.parent/'20261117_LastAsylum_长窗口更新/inspection.json')
nodes=[n for n in old['nodes'] if n['path']=='com.google.android.gms.optional_games:id/signin_cancel_button']
nodes.append({'path':path,'parent_chain':['UI Root','Layer_UI','MD_GuideBigDialogue','BottomAnchor','TweenContent'],
    'layout_owner':'Original MD_GuideBigDialogue UISprite and BoxCollider, source UIAnchor bottom + TweenContent y240',
    'layout':proof['static_projection']|{'widget_size':[4000,4000]},
    'binding_review':proof['callback']+'. APK and exported target fields agree; only act on matching first dialogue game frame with current own lease. No age/account/store input.'})
inspection=case/'inspection.json'
save(inspection,{'references':[str(case/'dialog-binding.json'),str(case/'prefab-origin.json'),str(case/'md_guidebigdialogue_apk_nodes.json'),str(data/'story_source/md_guidebigdialogue_nodes.json'),str(data/'story_source/startup_level0_nodes.json'),str(data/'story_source/lua/luascript/uis/guide/guidebigdialogue.lua')],
    'targets':[str(data/'input_s21_long'/n) for n in ['run.sh','guest_probe.py','apk-inputs.sha256']], 'nodes':nodes})
m=read(case/'gui-evidence.json');assert not m['runtime'];m['inspection']=str(inspection);save(case/'gui-evidence.json',m)
print('Original/exported click fields equal; one-dialogue scope inspected; no device action')
