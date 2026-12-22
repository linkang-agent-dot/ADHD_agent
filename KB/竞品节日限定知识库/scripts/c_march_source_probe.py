"""Inspect cached source indexes and fetch bounded read-only gamelab evidence to E:."""
import argparse, json, os, subprocess
from pathlib import Path

CACHE = Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
DEST = Path(r'E:\CompetitorRender\C_01a1f6a7_20261120\sources')

def key():
    value = os.environ.get('GAMELAB_APP_KEY')
    if not value:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as env:
            value = winreg.QueryValueEx(env, 'GAMELAB_APP_KEY')[0]
    return value

def get(endpoint, filename, params=None, max_bytes=4*1024**2):
    DEST.mkdir(parents=True, exist_ok=True)
    out = DEST / filename
    if out.exists():
        return json.loads(out.read_text(encoding='utf-8')) if out.suffix == '.json' else out
    cmd = ['curl.exe','--silent','--show-error','--fail-with-body','--location','--connect-timeout','15','--max-time','55',
           '--max-filesize',str(max_bytes),'-H','@-','-o',str(out),'-w','%{json}']
    if params:
        cmd.append('-G')
        for k,v in params.items():
            cmd.extend(['--data-urlencode',f'{k}={v}'])
    cmd.append('https://gamelab.tap4fun.com'+endpoint)
    run = subprocess.run(cmd,input='Authorization: Bearer '+key()+'\n',capture_output=True,encoding='utf-8',errors='replace',timeout=60)
    meta = json.loads(run.stdout or '{}')
    receipt = {'endpoint':endpoint,'params':params,'http':meta.get('http_code'),'exit':run.returncode,'bytes':out.stat().st_size if out.exists() else 0,'error':run.stderr}
    out.with_suffix(out.suffix+'.receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(receipt,ensure_ascii=False),flush=True)
    if run.returncode:
        raise RuntimeError(receipt)
    return json.loads(out.read_text(encoding='utf-8')) if out.suffix=='.json' else out

def inspect():
    base = CACHE/'puzzles_and_survival'
    for name in ['city_audit/table_entries.json','march_motion/vfx/index.json','march_motion/raw_abpack1_entries.json','march_motion/native_index_entries_01a1f316.json','art_index/images.json']:
        path = base/name
        if not path.exists():
            continue
        data=json.loads(path.read_text(encoding='utf-8-sig'))
        print('INDEX',name,'type',type(data).__name__,'keys',list(data)[:15] if isinstance(data,dict) else 'list')
        rows = data.get('items',[]) if isinstance(data,dict) else data
        print('rows',len(rows),'first',str(rows[:1])[:700])
        hits=[r for r in rows if any(t in json.dumps(r,ensure_ascii=False).lower() for t in ['marchtail','tuowei','拖尾'])]
        print('matches',len(hits),str(hits[:25])[:3500])
    for game in ['wos','last_war','lastz','dark_war_survival','last_asylum','puzzles_and_survival','Top-Force','State_of_Survival']:
        base=CACHE/game
        files=[str(p.relative_to(base)) for p in base.rglob('*.csv') if any(w in p.name.lower() for w in ['decoration','skin','dress','march','exterior','type'])]
        print('TABLES',game,files[:35])

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['inspect','me','tables','pns-tail','pns-plan','pns-available','pns-code-index','pns-code']);args=ap.parse_args()
    if args.mode=='inspect': inspect()
    elif args.mode=='me':
        data=get('/api/me','auth.json');print('authenticated',bool(data.get('id')))
    elif args.mode=='tables':
        data=get('/api/projects/puzzles_and_survival/entries','pns_tables.json',{'path':'package_tables'})
        print([r for r in data['items'] if 'tail' in r['name'].lower()])
    elif args.mode=='pns-tail':
        import csv
        root=json.loads((DEST/'pns_tables.json').read_text(encoding='utf-8'))
        raw=next(r for r in root['items'] if r['name']=='raw')
        listing=get('/api/projects/puzzles_and_survival/entries','pns_raw_tables.json',{'path':'package_tables/raw'})
        row=next(r for r in listing['items'] if r['name']=='marchtail.csv')
        path=get(row['url'],'marchtail.csv')
        rows=list(csv.DictReader(path.open(encoding='utf-8-sig',newline='')))
        print('MARCHTAIL',rows)
        containers=json.loads(Path(r'D:\gamelab_cache\ui_review_20261117\pns_containers.json').read_text(encoding='utf-8'))
        print('CONTAINER_SHAPE',type(containers).__name__,str(list(containers.items())[:1])[:900])
        words=[r.get('worldformation','').lower() for r in rows if r.get('worldformation')]
        hits={k:v for k,v in containers.items() if any(w in k.lower() for w in words) or 'tuowei' in k.lower() or 'marchtail' in k.lower()}
        (DEST/'pns_tail_containers.json').write_text(json.dumps(hits,ensure_ascii=False,indent=2),encoding='utf-8')
        print('TAIL_CONTAINERS',len(hits),str(hits)[:4000])
    elif args.mode=='pns-plan':
        import csv, hashlib
        old=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119')
        version=json.loads((old/'Version.txt').read_text(encoding='utf-8-sig'))
        print('VERSION',list(version),'sample',str(version['abList'][:1])[:1500])
        manifest=json.loads((old/'ABAsset_2.json').read_text(encoding='utf-8'))
        names=dict(manifest['AssetBundleNames']);infos=dict(manifest['AssetBundleInfos'])
        tail=list(csv.DictReader((DEST/'marchtail.csv').open(encoding='utf-8-sig',newline='')))
        plans=[]
        for row in tail:
            if not row['worldformation']:continue
            target=row['worldformation'].lower()
            hits=[v for v in version['abList'] if Path(v['pathName']).stem.lower()==target]
            assert len(hits)==1,(target,hits)
            source=hits[0];guid=source['guidName'].removesuffix('.assetbundles')
            native=[(i,n) for i,n in names.items() if n==source['guidName'] or n==guid+'_'+source['abHash']+'.assetbundles']
            assert len(native)==1,(target,native)
            plans.append({'march_tail_id':row['id'],'itemChildType':row['itemChildType'],'worldformation':target,'matches':hits,'manifest_filename':native[0][1],'dependencies':infos[native[0][0]]['AssetBundleDependencies']})
        for row in plans: print('PLAN',row['march_tail_id'],row['worldformation'],row['manifest_filename'],'deps',row['dependencies'])
        result={'plans':plans,'version_sha256':hashlib.sha256((old/'Version.txt').read_bytes()).hexdigest()}
        (DEST/'pns_tail_dlc_plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        server=json.loads((old/'ztmslg_2022_server_live.json').read_text(encoding='utf-8'))
        print('CDNS',{k:v for k,v in server.items() if 'cdn' in k.lower()})
    elif args.mode=='pns-available':
        results=[]
        for typ in ['ui','2d','vfx']:
            data=get(f'/api/projects/puzzles_and_survival/assets/{typ}',f'pns_fresh_{typ}_tuowei.json',{'q':'tuowei','page':'1'})
            summary={'type':typ,'query':'tuowei','total':data.get('total'),'items':data.get('items',[])}
            results.append(summary);print('CATALOG',json.dumps(summary,ensure_ascii=False)[:2500])
        listing=json.loads((CACHE/'puzzles_and_survival/march_motion/native_index_entries_01a1f316.json').read_text(encoding='utf-8'))
        source=next(r for r in listing['items'] if r['name']=='containers.json')
        containers=get(source['url'],'pns_fresh_containers.json',max_bytes=12*1024**2)
        assert isinstance(containers,dict)
        import re
        hits={k:v for k,v in containers.items() if re.search(r'/tuowei\d+(?:_\d+)?\.(?:png|spriteatlas)$',k,re.I)}
        print('CURRENT_ORIGINAL_C_ATLASES',len(hits))
        results.append({'containers_count':len(containers),'original_c_atlases':hits})
        raw=get('/api/projects/puzzles_and_survival/entries','pns_fresh_raw_bundles.json',{'path':'raw/bundles'})
        print('RAW_BUNDLE_DIRECTORIES',[r['name'] for r in raw['items']])
        results.append({'raw_directories':raw['items']})
        (DEST/'pns_fresh_source_availability.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    elif args.mode=='pns-code-index':
        import re
        paths=list((CACHE/'puzzles_and_survival/march_motion').glob('*entries*.json'))+list((CACHE/'puzzles_and_survival/march_motion').glob('*1233.json'))
        paths+=list(Path(r'D:\gamelab_cache\ui_review_20261117').glob('pns_lua*.json'))
        matches=[]
        for p in paths:
            data=json.loads(p.read_text(encoding='utf-8-sig'))
            if not isinstance(data,dict):continue
            for row in data.get('items',[]):
                if re.search(r'cdn|download|version|resource|resmanager|prefabmanager|update|manager|launch',row.get('name',''),re.I):
                    matches.append({'index':str(p),'entry':row})
        (DEST/'pns_route_code_candidates.json').write_text(json.dumps(matches,ensure_ascii=False,indent=2),encoding='utf-8')
        for match in matches:print(json.dumps(match,ensure_ascii=False))
    else:
        matches=json.loads((DEST/'pns_route_code_candidates.json').read_text(encoding='utf-8'))
        for name in ['worldmapprefabmanager.lua','appversionupdate.lua','webresmanager.lua']:
            entry=next(m['entry'] for m in matches if m['entry']['name']==name)
            path=get(entry['url'],name)
            lines=path.read_text(encoding='utf-8').splitlines()
            print('CODE',name,len(lines))
            for i,line in enumerate(lines,1):
                if any(t in line.lower() for t in ['resipaddress','abhash','abasset','version.txt','packageversion','http','loadsprite','loadassetbundle','cdn']):print(i,line[:220])
