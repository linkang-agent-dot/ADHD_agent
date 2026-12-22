from dw_native_fetch import fetch
from concurrent.futures import ThreadPoolExecutor
import json
paths=['lua_src/listing/Scene/WorldTroopManager','lua_src/listing/Scene/WorldTroopManager/TroopState','lua_src/listing/DataCenter/WorldCameraManager','lua_src/listing/DataCenter/DecorationDataManager','lua_src/listing/UI/UIDecoration']
def one(p):
 d=fetch('entries','directories/'+p.replace('/','__')+'.json',path=p);return {'path':p,'items':[(x['name'],x['dir']) for x in d['items']]}
with ThreadPoolExecutor(max_workers=4) as pool:
 for r in pool.map(one,paths):print(json.dumps(r,ensure_ascii=False))
