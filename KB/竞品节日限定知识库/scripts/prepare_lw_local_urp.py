"""Copy existing local URP packages into the owned preview, without network resolution."""
import json, shutil
from pathlib import Path

PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119')
CLIENT=Path(r'C:\x3-project\client')
assert (PROJECT/'Assets/OriginalPreview/LwCityPlayer.cs').exists()
assert shutil.disk_usage(PROJECT).free >= 5*1024**3
names=['com.unity.render-pipelines.universal','com.unity.render-pipelines.core',
       'com.unity.shadergraph','com.unity.render-pipelines.universal-config',
       'com.unity.burst','com.unity.mathematics','com.unity.searcher','com.unity.ugui',
       'com.unity.editorcoroutines']
sources={}
for name in names:
    matches=[]
    for parent in [CLIENT/'Packages',CLIENT/'Library/PackageCache']:
        matches.extend(p for p in parent.glob(name+'@*') if (p/'package.json').exists())
    assert len(matches)==1,(name,matches)
    sources[name]=matches[0]
manifest=json.loads((PROJECT/'Packages/manifest.json').read_text(encoding='utf-8-sig'))
receipts=[]
for name,source in sources.items():
    package=json.loads((source/'package.json').read_text(encoding='utf-8-sig'))
    for dep,version in package.get('dependencies',{}).items():
        assert dep.startswith('com.unity.modules.') or dep in sources,(name,dep,version)
        if dep.startswith('com.unity.modules.'):manifest['dependencies'][dep]=version
    dest=PROJECT/'Packages'/name
    shutil.copytree(source,dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.git','Tests','Tests~','Samples~','Documentation~'))
    manifest['dependencies'][name]='file:'+name
    receipts.append({'name':name,'version':package['version'],'source':str(source),'destination':str(dest),'bytes':sum(p.stat().st_size for p in dest.rglob('*') if p.is_file())})
(PROJECT/'Packages/manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
(PROJECT/'outputs/local-urp-packages.json').write_text(json.dumps(receipts,indent=2),encoding='utf-8')
print(json.dumps({'packages':len(receipts),'copied_bytes':sum(r['bytes'] for r in receipts),'free_D':shutil.disk_usage(PROJECT).free}))
