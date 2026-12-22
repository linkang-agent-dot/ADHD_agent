from pathlib import Path
import json,re

root=Path(r'C:\x3p-wt-bf-coupon-3740-df-20261109')
out=Path(__file__).parent
source=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\tools\assemble_slot_prefabs_offline.py').read_text(encoding='utf-8')
ns={}
exec('from collections import OrderedDict\nimport re,json\n'+source[source.index('def field('):source.index('old={name:')],ns)
nodes=[]
refs=[]
for rel in ['client/Assets/Res/UI/Prefab/Activity/UIActvTaskTemplate.prefab','client/Assets/Res/UI/Prefab/Activity/ActvTaskTemplate.prefab','client/Assets/Res/UI/Prefab/Activity/UIActvMainPanel.prefab']:
    path=root/rel
    if not path.exists():continue
    refs.append(str(path))
    p=ns['Prefab'](path.read_text(encoding='utf-8'))
    for full,g in p.paths.items():
        if not any(x in full for x in ['Root','List','Top','Page','text_count','Reward','btn_']):continue
        rect=p.body(p.gotrans[g])
        layout={k:re.search(r'^  '+k+r': (.*)$',rect,re.M)[1] for k in ['m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot'] if re.search(r'^  '+k+r': (.*)$',rect,re.M)}
        layout['components']=[p.body(c).split('m_Script:',1)[1].splitlines()[0].strip() for c in p.components[g] if 'm_Script:' in p.body(c)]
        nodes.append(dict(path=str(path)+'::'+full,parent_chain=full.split('/')[:-1],layout_owner='RectTransform; list content uses serialized layout component; no runtime layout claimed',layout=layout,binding_review='UIActvTaskTemplate OnAutoLoad binds Root/Animation/Top and Page/List; ActvTaskTemplate binds text_count/title and native claim/goto controls; UIActvMainPanel owns child-page mount and bottom tab lifecycle'))
rels=['UI/Actv/UIActvGiftCouponShop.cs','UI/Actv/UIActvGiftCouponTasks.cs','UI/Actv/UIActvTaskTemplate.cs','UI/Actv/ActvTaskTemplate.cs','UI/Tools/UIHelper.GiftCoupon.cs','UI/Gift/UIBtnPurchase.cs','UI/Gift/UIGiftCouponGuide.cs','UI/Main/UIGiftPack.cs','UI/Main/UIGiftPack.GiftCoupon.cs','UI/Recharge/UIRechargePackCommon.PackCommonItem.cs','UI/Common/UIItemObtain.GiftPack.cs','UI/Gen/Auto_UIActvGiftCouponShop.cs','UI/Gen/Auto_UIGiftCouponGuide.cs']
targets=[str(root/'client/Assets/Scripts'/r) for r in rels]
targets += [str(root/'client/Assets/Res/UI/Prefab/Activity'/r) for r in ['UIActvGiftCouponShop.prefab','UIGiftCouponGuide.prefab']]
inspection=out/'inspection.json'
inspection.write_text(json.dumps(dict(references=refs,targets=targets,nodes=nodes),ensure_ascii=False,indent=2),encoding='utf-8')
manifest=out/'gui-evidence.json'
m=json.loads(manifest.read_text(encoding='utf-8'));m['inspection']=str(inspection)
manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'Observed {len(nodes)} serialized nodes from {len(refs)} native prefabs; planned {len(targets)} files')
