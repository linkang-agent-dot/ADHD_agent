from pathlib import Path
import json
root=Path('C:/Users/linkang/.agents/skills/x3-media');p=root/'state/tasks/20261113-182857-b3f2.json';d=json.loads(p.read_text(encoding='utf-8'));assert d['status']=='pending'
d['params']['prompt']=d['params']['prompt'].replace('deep rose-magenta enamel with warm rose-gold rim','deep fresh emerald GREEN enamel with a restrained green-silver metallic rim').replace('highest-tier symmetric fine filigree with two tiny pink gem accents at the ends','simple clean symmetric beveled frame with modest engraved end caps; ordinary/common quality, no gemstones')
d['params']['quality']='normal_green';d['params']['output_filename']='FishingAtlas_frame_quality_normal_green.png';d['params']['postprocess']+=' 实际映射quality1普通绿色。可用skill现有本地alpha bbox去空白+等比fit/pad后处理，不裁主体、不重绘、不调色。'
d['goal']='普通品质=绿色；窄横向信息标签框体，真实Alpha，空白深绿文字区。用户确认色阶绿蓝紫橙。'
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
case=Path(__file__).parent
(case/'quality-label-final-mapping.json').write_text(json.dumps({'1_green':'20261113-182857-b3f2','2_blue':'20261113-182856-0c13','3_purple':'20261113-182857-18d8','4_orange':'pending new orange task; old8f01 gold rejected as final'},ensure_ascii=False,indent=2),encoding='utf-8')
print('green task revised before submission')
