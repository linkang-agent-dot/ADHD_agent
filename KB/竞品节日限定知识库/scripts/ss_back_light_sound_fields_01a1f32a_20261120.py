"""Read original light/sound fields and source hierarchy; source-only evidence."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_u2d_fields_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');a=s.index("ids={'29200810'");b=s.index(';records=[]',a);s=s[:a]+"ids={'29201233','29201327','29201328','29201386'}"+s[b:]
old="{'U2DSpriteMesh','U2DTextMesh','RendererSortingLayerModifier','RendererSortingOrderModifier'}";assert s.count(old)==1;s=s.replace(old,"{'UniversalAdditionalLightData','PlaySoundHelper'}").replace("{'MeshFilter','MeshRenderer'}","{'Light'}").replace('U2D10/原U2D字段与网格.json','灯与声音/原组件字段.json');exec(compile(s,str(p),'exec'))
p=Path(__file__).with_name('ss_back_u2d_hierarchy_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8').replace('U2D10/原U2D字段与网格.json','灯与声音/原组件字段.json').replace('U2D10/原U2D有效激活与回调范围.json','灯与声音/原组件激活状态.json').replace("if r['class'].startswith('U2D')","if True");exec(compile(s,str(p),'exec'))
