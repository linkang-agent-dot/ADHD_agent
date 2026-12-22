"""Read observed small client disassembly along the exact sticker-manager paths."""
import hashlib,json
from pathlib import Path
from collect_eight_game_assets import get,CACHE,ROOT
game='last_war';folder='core_map_sticker_20261119/'
root=json.loads((CACHE/game/folder/'lua_disasm_root.json').read_text(encoding='utf-8'))
def directory(parent,name,label):
    item=next(x for x in parent['items'] if x['name']==name and x['dir'])
    path=item['url'].removeprefix('/api/game-files/'+game+'/').rstrip('/')
    return get(game,'entries',folder+label+'.json',path=path)
dc=directory(root,'DataCenter','lua_datacenter')
sc=directory(root,'Scene','lua_scene')
branches=[(directory(dc,'LWSticker','lua_lwsticker'),{'LWSticker3DManager.lua.dis'}),(directory(dc,'ChatEmojiManager','lua_chatemoji'),{'StickerWithDecorationLinkManager.lua.dis'}),(directory(sc,'LWWorldMarch','lua_worldmarch'),{'MarchSticker.lua.dis'})]
sources=[]
for listing,names in branches:
    for item in listing['items']:
        if item['dir'] or item['name'] not in names:continue
        p=get(game,'download',folder+'client/'+item['name'],parse=False,url=item['url'],max_bytes=4*2**20)
        sources.append({'path':str(p),'url':item['url'],'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
p=ROOT/'美术资产/LastWar_行军表情_贴纸原链续查_20261119.json';d=json.loads(p.read_text(encoding='utf-8'));d['client_disassembly']=sources;d['client_lookup_status']='downloaded_pending_instruction_review';p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sources':sources,'branch_files':[[x['name'] for x in listing['items']] for listing,_ in branches]},ensure_ascii=False)[:3000])
