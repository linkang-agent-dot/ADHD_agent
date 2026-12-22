"""WOS source-only diagnostics; keeps versions distinct and never downloads APKs."""
import argparse,hashlib,json,re,struct,sys
from pathlib import Path
from datetime import datetime

ROOT=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
STAGE=ROOT/'美术资产/交付暂存/A主城_20261119/WOS_01a1f6a7'
SOURCE=Path(r'E:\CompetitorRender\WOS_01a1f6a7_20261120\sources')
OLD=ROOT/'美术资产/交付暂存/A主城_20261119/WOS_01a1f316'

def save(name,data):
    STAGE.mkdir(parents=True,exist_ok=True)
    (STAGE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')

def local():
    sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
    import UnityPy
    manifest=json.loads((OLD/'manifest.json').read_text(encoding='utf-8'))
    samples=[]
    for row in manifest['records']:
        p=Path(row['new_raw_path']);raw=p.read_bytes()
        assert len(raw)==60
        env=UnityPy.load(raw)
        bundles=[{'name':name,'type':type(bundle).__name__,'files':list(getattr(bundle,'files',{}))} for name,bundle in env.files.items()]
        samples.append({'id':row['id'],'path':str(p),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
                        'hex':raw.hex(),'ascii':repr(raw),'objects':len(env.objects),'bundles':bundles,'expected_index':row['original_index']})
    save('60字节原响应鉴定.json',{'at':datetime.now().astimezone().isoformat(),'samples':samples,
        'finding':'十根是相同UnityFS6/2020.3.30f1空Bundle，解析对象0、嵌套文件0；不是URL重定向、JSON描述文件或可渲染资源。来源为何被替成空包尚未证实。'})
    print('EMPTY_BUNDLES',len(samples),'unique_sha',len({r['sha256'] for r in samples}),'objects',[r['objects'] for r in samples],'bundle',samples[0]['bundles'])
    module_path=Path(r'D:\gamelab_cache\wos\probe_20261116\code_module_map.json')
    modules=json.loads(module_path.read_text(encoding='utf-8'))
    candidates=[]
    pattern=re.compile(r'cdn|assetbundle|hotupdate|download|res(?:ource)?(?:url|path)|patchversion|splitversion|versionurl|bundleurl|resourceversion',re.I)
    for ident,info in modules.items():
        tokens=list(info.get('keys',{}))+list(info.get('globals',{}))+info.get('strings_head',[])+info.get('class_names',[])
        hits=sorted({t for t in tokens if isinstance(t,str) and pattern.search(t)})
        if hits:candidates.append({'hash':ident,'classes':info.get('class_names'),'decompiled':info.get('decompiled'),'lines':info.get('lines'),'hits':hits})
    candidates.sort(key=lambda r:(-len(r['hits']),r['hash']))
    save('原Lua下载规则候选.json',{'source':str(module_path),'candidates':candidates})
    for row in candidates[:30]:print('MODULE',json.dumps(row,ensure_ascii=False)[:1500])

def fetch():
    from c_march_source_probe import get
    import c_march_source_probe
    c_march_source_probe.DEST=SOURCE
    candidates=json.loads((STAGE/'原Lua下载规则候选.json').read_text(encoding='utf-8'))['candidates']
    listing=get('/api/projects/wos/entries','wos_code_lua_entries.json',{'path':'code/lua'},max_bytes=2*1024**2)
    names={r['name']:r for r in listing['items'] if not r['dir']}
    selected=candidates[:12]
    for row in selected:
        name=row['hash']+'.lua'
        if name not in names:print('NOT_LISTED',name);continue
        path=get(names[name]['url'],name,max_bytes=2*1024**2)
        lines=path.read_text(encoding='utf-8').splitlines()
        hits=[{'line':i,'text':line[:350]} for i,line in enumerate(lines,1) if re.search(r'https?://|cdn|assetbundle|hotupdate|download|patch|version|bundleurl',line,re.I)]
        print('LUA',row['hash'],row['classes'],len(lines),json.dumps(hits[:24],ensure_ascii=False))

def remote_root():
    import c_march_source_probe as reader
    reader.DEST=SOURCE
    data=reader.get('/api/projects/wos/entries','wos_root_current.json')
    print('ROOT_ENTRIES',[(r['name'],r['dir']) for r in data['items']])

def projects():
    import c_march_source_probe as reader
    reader.DEST=SOURCE
    data=reader.get('/api/projects','gamelab_projects_current.json')
    rows=data['items'] if isinstance(data,dict) else data
    found=[r for r in rows if re.search(r'wos|whiteout|寒霜',r.get('dir','')+' '+r.get('name',''),re.I)]
    print('PROJECT_MATCHES',json.dumps(found,ensure_ascii=False))

def boundary():
    import zipfile
    apk=Path(r'D:\gamelab_cache\wos\probe_20261116\base.apk')
    with zipfile.ZipFile(apk) as archive:
        member='assets/bin/Data/Managed/Metadata/global-metadata.dat'
        data=archive.read(member)
        metadata={'archive':str(apk),'member':member,'bytes':len(data),'header_hex':data[:16].hex(),
                  'header_ascii':data[:4].decode('ascii','replace'),'sha256':hashlib.sha256(data).hexdigest(),
                  'native_libraries_in_this_archive':[n for n in archive.namelist() if n.endswith('libil2cpp.so')]}
    index_path=Path(r'D:\gamelab_cache\art_inventory_20261117\wos_134_index\assets_1.34.19.json')
    index=json.loads(index_path.read_text(encoding='utf-8'))
    print('INDEX_SHAPE',type(index).__name__,'len',len(index),'sample',str(list(index.items())[:1])[:600])
    manifest=json.loads((OLD/'manifest.json').read_text(encoding='utf-8'))
    first=manifest['records'][0]
    p=Path(first['new_raw_path']);raw=p.read_bytes()
    receipt_path=p.with_suffix(p.suffix+'.receipt.json')
    receipt=json.loads(receipt_path.read_text(encoding='utf-8'))
    original_url='https://gamelab.tap4fun.com'+receipt['endpoint']
    roots=[];exact=[]
    for k,v in index.items():
        if 'castle_dress_1' in str(k).lower():roots.append({'key':k,'value':v})
        if isinstance(v,dict) and Path(v.get('path','')).name==first['original_index']['path']:
            exact.append({'key':k,'value':v})
    manifests=[]
    old_source=Path(r'D:\gamelab_cache\wos\dlc_probe_01a1f316_20261120')
    for name in ['patch_1.33.9_304_27','split_1.33.9_304_27']:
        path=old_source/name;value=json.loads(path.read_bytes())
        manifests.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                          'top_fields':list(value),'urls':re.findall(r'https?://[^\s"<>]+',path.read_text(encoding='utf-8'))})
    lua=list(Path(r'D:\gamelab_cache\wos\probe_20261116\lua').glob('*.lua'))
    network=[]
    for name in ['wos_code_lua_entries.json.receipt.json','wos_root_current.json.receipt.json','gamelab_projects_current.json.receipt.json']:
        path=SOURCE/name
        if path.exists():network.append(json.loads(path.read_text(encoding='utf-8')))
    result={'at':datetime.now().astimezone().isoformat(),'metadata':metadata,
        'cached_lua_count':len(lua),'cached_lua_names':[p.name for p in lua],
        'independent_134_index':{'path':str(index_path),'sha256':hashlib.sha256(index_path.read_bytes()).hexdigest(),'top_entries':len(index),'matching_keys_sample':roots[:3],'exact_first_filename_matches':exact},
        'device_133_incremental_manifests':manifests,
        'first_city_probe':{'id':first['id'],'name':first['name'],'logical_asset':first['logical_asset'],
            'expected':first['original_index'],'local_path':str(p),'actual_bytes':len(raw),'actual_md5':hashlib.md5(raw).hexdigest(),
            'actual_sha256':hashlib.sha256(raw).hexdigest(),'old_fetch_url':original_url,'old_fetch_receipt':str(receipt_path),
            'size_match':len(raw)==first['original_index']['size'],'md5_match':hashlib.md5(raw).hexdigest()==first['original_index']['md5']},
        'new_gamelab_http_receipts':network,'official_cdn_url_verified':False,'qualified_A_B_C':[0,0,0],
        'status':'blocked_source_rules_unavailable','ready_for_gallery':False,'new_apk_downloads':0,'new_apk_installs':0,
        'boundary':'1.33.9原客户端/增量patch与1.34.19安装包索引分开。HTPX元数据不能当明文C#方法体；未绕壳、未执行游戏、未猜CDN。'}
    save('版本_取源入口与单根核验.json',result)
    print('BOUNDARY',json.dumps({'metadata_header':metadata['header_ascii'],'cached_lua':len(lua),'old_fetch_url':original_url,
        'first_city':result['first_city_probe'],'remote_http':[r['http'] for r in network]},ensure_ascii=False))

def live_apks():
    import c_march_source_probe as reader
    reader.DEST=Path(r'E:\CompetitorRender\WOSLive_01a1f6a7_20261120\sources')
    listing=reader.get('/api/projects/wos/entries','gamelab_wos_apks_current.json',{'path':'apk'})
    print('CURRENT_WOS_APKS',[(r['name'],r['url']) for r in listing['items']])

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['local','fetch','root','projects','boundary','live-apks']);args=ap.parse_args()
    {'local':local,'fetch':fetch,'root':remote_root,'projects':projects,'boundary':boundary,'live-apks':live_apks}[args.mode]()
