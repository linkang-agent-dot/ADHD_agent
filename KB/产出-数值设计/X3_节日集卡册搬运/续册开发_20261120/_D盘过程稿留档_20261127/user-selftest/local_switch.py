"""User-invoked LOCAL 3080 switch only. Never edits TSV or a production service."""
from datetime import datetime
from pathlib import Path
import hashlib,json,re,shutil,sys
from prestige_runtime_20261120 import ROOT,MAIN,OWNER,call
assert len(sys.argv)==2 and sys.argv[1] in ['on','off'],'Usage: local_switch.py on|off'
assert json.loads(OWNER.read_text(encoding='utf-8-sig'))['current_owner']=='用户(linkang) 自测·续册','Not the user selftest environment'
mode=sys.argv[1];sys.path.insert(0,r'D:\X3PrestigeCarryoverRuntime_20261120\fixture-export\python_pb')
import CardGallaryBook_pb2
book=CardGallaryBook_pb2.CCardGallaryBook();book.ParseFromString((ROOT/'fixture-export/ProtoGen/CardGallaryBook.bytes').read_bytes());assert book.Configs[1081002].PrestigeOpen==1
book.Configs[1081002].PrestigeOpen=1 if mode=='on' else 0
data=book.SerializeToString(deterministic=True);digest=hashlib.md5(data).hexdigest().encode()
for p in [MAIN/'client/Assets/Res/Config/ProtoGen']+[MAIN/f'server/{s}/bin/Debug/net8.0/Assets/Res/Config/ProtoGen' for s in ['GameServer','MapServer','CenterServer']]:
    assert p.is_dir();(p/'CardGallaryBook.bytes').write_bytes(data)
    manifest=p/'AllTableDataMd5.txt'
    content,count=re.subn(rb'(?m)^CardGallaryBook\.bytes(\s*:\s*)[^\r\n]+',lambda m:b'CardGallaryBook.bytes : '+digest,manifest.read_bytes());assert count==1
    manifest.write_bytes(content)
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import x3_gm
stamp=datetime.now().strftime('%H%M%S');result=x3_gm.send_cmds(['!gm ReloadGameServer'],wait=12,port=26080)
(ROOT/f'user-switch-{mode}-{stamp}-server.log').write_text(result,encoding='utf-8')
call('UnityEditor.AssetDatabase.ImportAsset("Assets/Res/Config/ProtoGen/CardGallaryBook.bytes",UnityEditor.ImportAssetOptions.ForceUpdate); GameCommon.Cfg.CCardGallaryBook.Reload();return "LOCAL1081002 Open="+GameCommon.Cfg.CCardGallaryBook.I(1081002).PrestigeOpen+" Play="+UnityEditor.EditorApplication.isPlaying;',f'user-switch-{mode}-{stamp}-client')
print('Only local fixture switched',mode,'; close/reopen the book page. Formal TSV/production unchanged.')
