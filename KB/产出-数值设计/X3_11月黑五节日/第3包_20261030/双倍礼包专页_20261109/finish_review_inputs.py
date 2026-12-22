"""Record visually reviewed candidates and distinguish user decisions from design defaults."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
p=ROOT/'decisions.json'
d=json.loads(p.read_text(encoding='utf-8'))
if 'user_decisions' in d:d['design_rules']=d.pop('user_decisions')
d['confirmed_by_user']=['19SKU采用','独立双倍礼包专区与原入口两选项引导','P2先领券；仅持有对应可用券时弹','同类多价格按R级预展示，并可切换档位']
d['design_defaults']=['明确原SKU优先于R级默认','关窗不下单、专区不重复弹引导','原价购买本笔不用券','沿用成功结算扣券及原等级/周期/限购/链档条件']
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
selection=dict(status='待用户确认；未改游戏代码配置',views=[
dict(title='01 · 双倍礼包专区｜首屏、示例低档',state='六类礼包集中展示；治疗、加速、传奇信物有多价位切换，其他三类本轮为单档。',
     path=str(ROOT/'candidates/01_双倍礼包专区_首屏_原生收敛/01_双倍礼包专区_首屏_原生收敛_1.png'),
     alternative=str(ROOT/'candidates/01_双倍礼包专区_首屏/01_双倍礼包专区_首屏_2.png'),
     source_task='20261109-115525-48f5',
     note='候选图保留正确的六卡和三处切档；价格已用原生白字方向，“购买”二字仍为深色。图为布局/样式候选，最终字体和按钮直接使用现役组件。'),
dict(title='02 · 同一专区｜下滑后的其余礼包',state='剩余四类：船只养成、海妖驯养、异国美酒、地牢药水。三处切档，船只养成本轮只有一个SKU。',
     path=str(ROOT/'candidates/02_下滑_保留三处切档/02_下滑_保留三处切档_1.png'),
     alternative=str(ROOT/'candidates/02_双倍礼包专区_下滑/02_双倍礼包专区_下滑.png'),
     source_task='20261109-120255-ed47',note='与首屏共同覆盖10类礼包；R级价位映射未在本轮自设。'),
dict(title='03 · 原礼包入口｜已领券且当前礼包可用',state='双倍购买：转入专区定位此$19.99异国美酒档。原价购买：继续原流程并明确不用券。关闭：取消本次选择。',
     path=str(ROOT/'candidates/03_引导弹窗_仅原生关闭键/03_引导弹窗_仅原生关闭键.png'),
     alternative=str(ROOT/'candidates/03_原礼包购买引导_有可用券/03_原礼包购买引导_有可用券_1.png'),
     source_task='20261109-120255-8057',note='保留原礼包暗罩，弹窗使用圆形原生方向关闭键；跳转不扣费，支付成功结算才扣券。')])
for v in selection['views']:
    assert Path(v['path']).is_file() and Path(v['alternative']).is_file()
(ROOT/'review_selection.json').write_text(json.dumps(selection,ensure_ascii=False,indent=2),encoding='utf-8')
review=dict(scope='scoped_static_review，不是完整GSheet策划案或游戏实机验收',reviewer='/root/coupon_hub_design_check',
    passed=True,blocking_failures=[],checks_passed=8,
    warning='初审将用户原话与推断来源混列，主对话已将confirmed_by_user/design_defaults/design_rules分开并更新README；不宣称独立复验9/9',
    evidence=['19SKU/10类与原始数据一致','全部19价格与结构32项数量字段一致','原入口有券引导/双倍专区直接买/原价不用券/关闭不下单','6类多价位切档，保留原限购链档周期','无自设R阈值；清楚标未实施'],
    visual_review=dict(all_first_pass_candidates_viewed=6,all_native_refine_candidates_viewed=6,all_final_touch_candidates_viewed=4,
        selected=[v['path'] for v in selection['views']],
        limitations=['首屏购买二字仍深色，非像素精确原生组件截图','其他未采用候选有多余切档或漏关闭，不展示为主图，原图全保留']),
    remaining=['用户确认候选视觉','R级默认档映射','后续实现与实机验收'])
(ROOT/'independent_review.json').write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding='utf-8')
print('review_selection.json ready: 3 states, 19 approved SKUs')
