from pathlib import Path
import json,re,hashlib

root=Path(r'C:\x3p-wt-bf-coupon-3740-df-20261109')
out=Path(__file__).parent
old=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\tools\assemble_slot_prefabs_offline.py').read_text(encoding='utf-8')
ns={};exec('from collections import OrderedDict\nimport re,json\n'+old[old.index('def field('):old.index('old={name:')],ns)
Prefab=ns['Prefab'];checks=[]
def check(name,condition,detail=''):
    checks.append(dict(name=name,passed=bool(condition),detail=detail))
base=root/'client/Assets/Res/UI/Prefab/Activity'
shop=Prefab((base/'UIActvGiftCouponShop.prefab').read_text(encoding='utf-8'))
guide=Prefab((base/'UIGiftCouponGuide.prefab').read_text(encoding='utf-8'))
for prefab,name in [(shop,'shop'),(guide,'guide')]:
    check(name+'_root_canvas',any(prefab.docs[i][0]=='223' for i in prefab.components[prefab.root]))
    missing=[]
    for ident,(_,body) in prefab.docs.items():
        for m in re.finditer(r'\{fileID: (-?\d+)(,\s*guid:[^}]*)?\}',body):
            if not m[2] and m[1]!='0' and m[1] not in prefab.docs:missing.append((ident,m[1]))
    check(name+'_local_reference_integrity',not missing,str(missing[:6]))
for i in range(1,4):
    path='Root/Animation/Categories/Tab'+str(i)
    check('category_'+str(i)+'_active','m_IsActive: 1' in shop.body(shop.go(path)))
    check('category_'+str(i)+'_listener_enabled',any('1da2a900e79078449848779d2f553a64' in shop.body(c) and 'm_Enabled: 1' in shop.body(c) for c in shop.components[shop.go(path)]))
for family in range(1,11):
    path='Root/Animation/Page/List/View/Content/Card'+str(family)
    required=['Title','Limit','Points/Count','Purchase','Left','Right','Highlight','Viewed','Coupon']
    required += [f'Rewards/Slot{i}/{name}' for i in range(8) for name in ['Icon','Quality','Count','Double']]
    required += ['Dots/Dot'+str(i) for i in range(5)]
    check('family_'+str(family)+'_bindings',all(shop.rootname+'/'+path+'/'+x in shop.paths for x in required))
    purchase=shop.go(path+'/Purchase')
    check('family_'+str(family)+'_nested_purchase_prefab',any('m_TransformParent: {fileID: '+shop.gotrans[purchase]+'}' in body for kind,body in shop.docs.values() if kind=='1001'))
for path in ['Root/DoubleBuy','Root/OriginalBuy','Root/Return']:
    check('guide_'+path+'_active','m_IsActive: 1' in guide.body(guide.go(path)))
for rel in ['Entity/Player/Gift/GiftMeta.GiftCoupon.cs','Entity/Player/PayMeta.GiftCoupon.cs','UI/Actv/UIActvGiftCouponShop.cs','UI/Actv/UIActvGiftCouponTasks.cs','UI/Gift/UIGiftCouponGuide.cs','UI/Main/UIGiftPack.GiftCoupon.cs','UI/Tools/UIHelper.GiftCoupon.cs']:
    p=root/'client/Assets/Scripts'/rel
    check('meta_'+rel,p.with_suffix('.cs.meta').exists())
    text=p.read_text(encoding='utf-8')
    check('no_legacy_selector_'+rel,'UIGiftCouponSelect' not in text and 'BonusItemIDs' not in text and 'Multiplier' not in text)
resource=json.loads((out/'coupon_resource.json').read_text(encoding='utf-8'))
check('coupon_rgba_source_byte_identical',resource['source_equal'] and resource['alpha_zero']>0)
report=dict(passed=all(c['passed'] for c in checks),checks=checks,runtime_passed=False)
(out/'client_static_validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(passed=report['passed'],checks=len(checks),failed=[c for c in checks if not c['passed']]),ensure_ascii=False))
