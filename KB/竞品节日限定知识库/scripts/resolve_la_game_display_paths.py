import json
from collect_eight_game_assets import CACHE
p=CACHE/'last_asylum';catalog=json.loads((p/'models_all.json').read_text(encoding='utf-8'))['items'];cs=json.loads((p/'city_presentation/original_index/containers.json').read_text(encoding='utf-8'))
print('containers shape',type(cs).__name__,str(next(iter(cs)))[:140])
for token in ['build_pifu_guiyixiaowu','build_pifu_shuishanghuati','build_pifu_huanxiangzhicheng','build_pifu_haidaochuan']:
 print('\nTOKEN',token,'models',[(x['name'],x['id']) for x in catalog if token in x['name'].lower()])
 matches=[(k,v) for k,v in cs.items() if token in k.lower()] if isinstance(cs,dict) else [x for x in cs if token in str(x).lower()]
 print('source entries',json.dumps(matches[:20],ensure_ascii=False)[:3500],len(matches))
