import json,sys,psutil
from pathlib import Path
from prestige_runtime_20261120 import ROOT,OWNER,SESSION
assert json.loads(OWNER.read_text(encoding='utf-8'))['current_owner']==SESSION
mode=sys.argv[1];assert mode in ['original','test']
original=json.loads((ROOT/'process-baseline-private.json').read_text(encoding='utf-8'))
starts=None if mode=='original' else json.loads((ROOT/'test-start-receipt.json').read_text(encoding='utf-8'))['servers']
for old in original:
    if old['name'] not in ['GameServer.exe','MapServer.exe']:continue
    pid=old['pid'] if starts is None else starts[old['name']]['pid']
    p=psutil.Process(pid)
    assert p.name()==old['name'] and p.cmdline()==old['cmdline'] and p.cwd().casefold()==old['cwd'].casefold()
    p.terminate();p.wait(timeout=20)
    print('Stopped owned',old['name'],pid)
