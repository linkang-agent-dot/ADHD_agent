"""Keep current entry linked to the new frozen observation; old snapshots remain unchanged."""
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
p=R/'scripts/ss_current_handover_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig')
for old,new in [('当前剩余_1200/manifest.json','当前剩余_1239/manifest.json'),('2原PS/Animator动态未证/Shader待核','2根原Shader/原生15秒180帧全相同，未见独立动态'),('29201164/29201165源无动态组件，不自行造动。','29201164/29201165源无动态组件；补齐唯一原图集后各15秒180帧全RGB相同，原Shader未检出时间变量；原Shader动态核查2_1235有五点接触表和完整证据，未计合格、不推断完整客户端永久静态。')]:
 assert old in s,old;s=s.replace(old,new)
p.write_text(s,encoding='utf-8')
p=A/'方法与接管_当前.md';s=p.read_text(encoding='utf-8')
old='`当前剩余_1200/manifest.json`及逐款JSON：120根Night原运行语义未闭合、2根原PS/Animator动态未证且Shader待核、上述5根技术/视觉阻塞。未宣称缺源或静态。'
new='`当前剩余_1239/manifest.json`及逐款JSON：120根Night原运行语义未闭合、2根完整原PPtr闭合后各15秒180帧RGB相同、上述5根技术/视觉阻塞。29201164/29201165的原Shader无时间变量，原生五点接触表已看，主体完整但未见独立动态；证据见`原Shader动态核查2_1235/manifest.json`。结论限当前中性预览，不宣称完整客户端永久静态。旧1200快照不改。'
assert old in s;s=s.replace(old,new);p.write_text(s,encoding='utf-8')
exec(compile((R/'scripts/ss_current_handover_01a1f316_20261120.py').read_text(encoding='utf-8'),str(R/'scripts/ss_current_handover_01a1f316_20261120.py'),'exec'),{'__file__':str(R/'scripts/ss_current_handover_01a1f316_20261120.py'),'__name__':'__main__'})
