"""从已有官方 registry 定位，走 Google 官方 CSV 导出补齐 P2 数值模型原表。"""
import csv, hashlib, io, json, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
from research import ROOT,SRC,save

def download(no):
    registry=list(csv.reader((SRC/'p2_slot_config_registry_20261029T170639Z.csv').open(encoding='utf-8-sig')))
    row=next(r for r in registry if len(r)>3 and r[1].startswith(str(no)+'_'))
    dst=ROOT/'sources/p2'/(str(no)+'_live.csv')
    if not dst.exists():
        r=requests.get('https://docs.google.com/spreadsheets/d/'+row[3]+'/export',params={'format':'csv'},timeout=90)
        r.raise_for_status()
        assert 'text/csv' in r.headers.get('content-type',''),r.headers.get('content-type')
        dst.write_bytes(r.content)
    raw=dst.read_bytes()
    print(no,len(raw),flush=True)
    return {'table':no,'sheet':row[3],'gid':0,'source':'official CSV export, current config; historical window deployment not version-frozen',
            'sha256':hashlib.sha256(raw).hexdigest(),'local':str(dst.relative_to(ROOT))}

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(download,[2176,2177,2124,2135]))
    save(ROOT/'evidence/p2_live_manifest.json',out)
    import openpyxl
    f=SRC/'p2_slot_config_2112_20261029T165940Z.xlsx'
    wb=openpyxl.load_workbook(f,read_only=True,data_only=True)
    ws=wb['activity_config_qa'];rows=ws.iter_rows(values_only=True);headers=next(rows)
    picked=[]
    for row in rows:
        if any(v is not None and ('钓鱼' in str(v) or 'actv_fishing' in str(v) or 'fishing_bp' in str(v)) for v in row):
            picked.append({str(k):v for k,v in zip(headers,row) if k is not None})
    save(ROOT/'sources/p2/2112_fishing_rows.json',picked)
    print('2112 snapshot fishing',len(picked))
