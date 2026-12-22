"""Assemble the dedicated coupon prefab from native confirm and inspected nodes.

Only WT files; no Editor/bridge/server. Uses the same geometry as the Builder.
"""
from pathlib import Path
import json,hashlib

KB=Path(__file__).resolve().parent.parent
# Import only the parser/editor definitions. The slot generation loop is never run.
source=(KB/'tools/assemble_slot_prefabs_offline.py').read_text(encoding='utf-8').split("old={name:")[0]
ns={"__file__":str(KB/'tools/assemble_slot_prefabs_offline.py')}
exec(compile(source,'owned_yaml_definitions','exec'),ns)
Prefab=ns['Prefab'];WT=ns['WT'];BASE=ns['BASE'];OUT=ns['OUT']
spec=json.loads((WT/'client/Assets/GameMainLogicEditor/SlotMachine/GiftCouponGuiLayout.json').read_text(encoding='utf-8'))
prototype=Prefab(ns['head']('client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab'))
rules=Prefab(ns['head']('client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachineRules.prefab'))
prefab=Prefab((BASE/'Map/UIConfirmPopup.prefab').read_text(encoding='utf-8'));prefab.rename('UIGiftCouponSelect')
sources={'container':(prototype,'Root/SlotPanel/Cost',False),'text':(prototype,'Root/SlotPanel/Cost/Count',False),'image':(prototype,'Root/SlotPanel/Cost/Icon',False),'button':(prototype,'Root/SlotPanel/Spin',True),'grid':(prototype,'Root/SlotPanel/Preview/Content',False),'scroll':(rules,'Root/RulePanel/Rules',False)}
image=prototype.go('Root/SlotPanel/Cost/Icon');image_component=prototype.component(image,'m_Sprite:');renderer=next(i for i in prototype.components[image] if prototype.docs[i][0]=='222')
mask=prototype.component(prototype.go('Root/SlotPanel/Reel0'),'m_Softness:')
def ensure_image(go):
    if prefab.component(go,'m_Sprite:') is None:
        if not any(prefab.docs[i][0]=='222' for i in prefab.components[go]):prefab.add_component(go,prototype,renderer)
        prefab.add_component(go,prototype,image_component)
    prefab.image(go,dict(color=[0,0,0,0],sprite='',raycast=True))
view=spec['views'][0]
for props in view['nodes']:
    parent,name=props['path'].rsplit('/',1);src,path,deep=sources[props['kind']]
    go=prefab.clone(src,path,prefab.go(parent),name,deep);prefab.rect(go,props,True)
    kind=props['kind']
    if kind=='button':
        prefab.image(go,dict(sprite=spec['styles']['button'],color=[1,1,1,1],raycast=True))
        child=prefab.go(props['path']+'/Text');prefab.rect(child,dict(pos=[0,0],size=[props['size'][0]-20,props['size'][1]-12]),True)
        prefab.text(child,dict(text=props.get('text',''),font=props.get('font',30),color=[.22,.14,.07,1]))
    elif kind=='text':prefab.text(go,props)
    elif kind=='image':prefab.image(go,dict(sprite='',raycast=False,color=[1,1,1,1]));prefab.image(go,props)
    elif kind=='grid':prefab.grid(go,{'fitX':0,'fitY':0,**props})
    elif kind=='scroll':ensure_image(go)
    if props.get('clip'):prefab.add_component(go,prototype,mask)
for props in view['edits']:
    go=prefab.go(props['path']);prefab.rect(go,props);prefab.image(go,props);prefab.text(go,props);prefab.grid(go,props)
for props in view['nodes']:
    if props['kind']=='scroll':
        go=prefab.go(props['path']);component=prefab.component(go,'m_ScrollSensitivity:');viewport=prefab.go(props.get('viewport',props['path']))
        ensure_image(viewport)
        prefab.set(component,'m_Content','{fileID: '+prefab.gotrans[prefab.go(props['content'])]+'}')
        prefab.set(component,'m_Viewport','{fileID: '+prefab.gotrans[viewport]+'}')
        prefab.set(component,'m_Horizontal',0);prefab.set(component,'m_Vertical',1)
target=BASE/'Gift/UIGiftCouponSelect.prefab';target.parent.mkdir(exist_ok=True);prefab.save(target)
meta=target.with_suffix('.prefab.meta')
if not meta.exists():meta.write_text('fileFormatVersion: 2\nguid: 3d8e16bc122e4ebd823a9066672548da\nPrefabImporter:\n  externalObjects: {}\n',encoding='utf-8')
result=dict(path=str(target),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),nodes=len(prefab.paths),documents=len(prefab.docs),layout_sha256=hashlib.sha256((OUT/'coupon_layout_spec.json').read_bytes()).hexdigest(),unity_used=False,runtime_passed=False)
(OUT/'coupon_prefab_assembly.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
