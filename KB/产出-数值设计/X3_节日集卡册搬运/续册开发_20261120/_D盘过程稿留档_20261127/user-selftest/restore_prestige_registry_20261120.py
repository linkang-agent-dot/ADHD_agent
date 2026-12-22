"""Exact project PlayerPrefs registry restoration after native critical keys are restored/saved."""
import json
from pathlib import Path
import winreg
root=Path(r'D:\X3PrestigeMerge_Handbook_20261120\user-selftest');baseline=json.loads((root/'prefs-registry-private.json').read_text(encoding='utf-8'))
assert baseline['key']==r'Software\Unity\UnityEditor\hyperion\TavernLegend'
original={v['name']:v for v in baseline['items']}
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,baseline['key'],0,winreg.KEY_READ|winreg.KEY_WRITE) as key:
    current={};i=0
    while True:
        try:n,v,t=winreg.EnumValue(key,i)
        except OSError:break
        current[n]=(v,t);i+=1
    extra=sorted(set(current)-set(original))
    (root/'prefs-extra-private.json').write_text(json.dumps(extra,ensure_ascii=False,indent=2),encoding='utf-8')
    for n,item in original.items():
        value=bytes(item['value']) if item['type']==winreg.REG_BINARY else item['value']
        winreg.SetValueEx(key,n,0,item['type'],value)
    for n in extra:winreg.DeleteValue(key,n)
    winreg.FlushKey(key)
    checked={};i=0
    while True:
        try:n,v,t=winreg.EnumValue(key,i)
        except OSError:break
        checked[n]={'name':n,'value':list(v) if isinstance(v,bytes) else v,'type':t};i+=1
assert checked==original
receipt={'registry_exact':True,'baseline_keys':len(original),'only_test_created_keys_removed':len(extra)}
(root/'prefs-restore-receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8');print(json.dumps(receipt))
