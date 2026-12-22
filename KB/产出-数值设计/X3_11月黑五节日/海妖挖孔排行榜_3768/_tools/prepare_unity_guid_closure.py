"""Read a pinned Git Unity asset graph; write only a new D: QA package and manifest."""
import argparse
import hashlib
import json
import posixpath
import re
import shutil
import subprocess
from collections import defaultdict, deque
from pathlib import Path

GUID=re.compile(rb'guid:\s*([0-9a-fA-F]{32})')
LFS=re.compile(rb'^version https://git-lfs.github.com/spec/v1\r?\noid sha256:([a-f0-9]{64})\r?\nsize (\d+)')


def digest(data): return hashlib.sha256(data).hexdigest()
def file_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo',type=Path,required=True)
    ap.add_argument('--target',type=Path,required=True)
    ap.add_argument('--ref',default='HEAD')
    ap.add_argument('--seed',required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--extra-lfs-root',type=Path,action='append',default=[])
    a=ap.parse_args(); repo=a.repo.resolve(); target=a.target.resolve(); out=a.out.resolve()
    assert out.drive.upper()=='D:' and not out.exists(),'Package must be a new D: directory'
    def git(*args):return subprocess.check_output(['git','-C',str(repo),*args])
    rev=git('rev-parse',a.ref).decode().strip()
    tree={}
    for rec in git('ls-tree','-r','-z',rev,'--','client').split(b'\0'):
        if rec:
            info,p=rec.split(b'\t',1); tree[p.decode('utf-8')]=info.split()[2].decode()
    assert a.seed in tree,a.seed
    # Only top-level meta GUID declarations are identity mappings, not nested references.
    grep=subprocess.run(['git','-C',str(repo),'-c','core.quotePath=false','grep','-n','-E',r'^guid: [0-9a-fA-F]{32}\r?$' ,rev,'--',':(glob)client/**/*.meta'],capture_output=True)
    assert grep.returncode==0,grep.stderr.decode('utf-8','replace')
    index=defaultdict(list)
    for line in grep.stdout.decode('utf-8').splitlines():
        m=re.match(r'^[^:]+:(.+\.meta):\d+:guid: ([a-fA-F0-9]{32})\s*$',line)
        assert m,('Unexpected git grep format',line[:150])
        index[m[2].lower()].append(m[1][:-5])
    common=Path(git('rev-parse','--git-common-dir').decode().strip())
    if not common.is_absolute():common=(repo/common).resolve()
    stores=[common/'lfs',*a.extra_lfs_root]
    records={}; edges=[]; unresolved=[]; builtins=[]; include_unknown=[]
    external={}; package_providers={}
    package_lock=json.loads(git('show',rev+':client/Packages/packages-lock.json'))['dependencies']
    queue=deque([a.seed]); visited=set(); payload_missing=[]
    def blob(p):return external[p].read_bytes() if p in external else git('cat-file','blob',tree[p])
    def resolve_include(p):
        if p in tree:return p
        m=re.match(r'^client/Packages/([^/]+)/(.*)$',p)
        if not m:return None
        name,tail=m.groups()
        # Unity resolves embedded packages by package.json name, not directory @version.
        manifests=[s for s in tree if re.match(r'^client/Packages/[^/]+/package.json$',s) and s.split('/')[2].split('@')[0]==name]
        for manifest_path in manifests:
            meta=json.loads(blob(manifest_path))
            if meta.get('name')!=name:continue
            alias=posixpath.dirname(manifest_path)+'/'+tail
            if alias in tree:
                package_providers[name]={'version':meta['version'],'provider':'tracked embedded package','root':posixpath.dirname(manifest_path)}
                return alias
        cache=target/'client/Library/PackageCache'
        expected=package_lock.get(name,{}).get('version')
        for folder in cache.glob(name+'@*'):
            manifest=folder/'package.json'
            if not manifest.is_file():continue
            meta=json.loads(manifest.read_text(encoding='utf-8-sig'))
            if meta.get('name')!=name or meta.get('version')!=expected:continue
            file=folder/tail
            if file.is_file():
                external[p]=file;tree[p]=None
                package_providers[name]={'version':meta['version'],'provider':'existing target PackageCache, version equals pinned source lock','root':str(folder),'package_json_sha256':file_sha(manifest)}
                return p
        return None
    def inspect(p,raw):
        ptr=LFS.match(raw); expected=ptr[1].decode() if ptr else digest(raw)
        result={'path':p,'git_blob':tree[p],'source_kind':'existing_target_package' if p in external else ('lfs' if ptr else 'git'),'source_sha256':expected,'source_bytes':int(ptr[2]) if ptr else len(raw)}
        local=external.get(p,target/p)
        result['target_actual_path']=str(local)
        if not local.is_file(): result['target_status']='missing'
        else:
            with local.open('rb') as f:prefix=f.read(200)
            if LFS.match(prefix):result['target_status']='lfs_pointer'
            else:
                result['target_sha256']=file_sha(local)
                result['target_status']='real_same' if result['target_sha256']==expected else 'real_different'
                if not ptr and result['target_status']=='real_different' and local.read_bytes().replace(b'\r\n',b'\n')==raw.replace(b'\r\n',b'\n'):
                    result['target_status']='eol_only'
        content=raw; origin=str(external[p]) if p in external else 'git:'+rev+':'+p
        if ptr:
            content=None; oid=ptr[1].decode()
            candidates=[repo/p,target/p]+[store/'objects'/oid[:2]/oid[2:4]/oid for store in stores]
            for candidate in candidates:
                if candidate.is_file() and candidate.stat().st_size==int(ptr[2]) and file_sha(candidate)==oid:
                    content=candidate.read_bytes();origin=str(candidate);break
            if content is None:
                payload_missing.append({'path':p,'oid':oid,'size':int(ptr[2])});origin=None
        result['source_real_available']=content is not None
        result['source_location']=origin
        records[p]=result
        return content
    while queue:
        p=queue.popleft()
        if p in visited:continue
        visited.add(p)
        if p not in tree:
            unresolved.append({'asset':p,'reason':'Resolved GUID names a folder or non-blob'});continue
        content=inspect(p,blob(p))
        meta=p+'.meta'; meta_data=blob(meta) if meta in tree else b''
        if meta_data:inspect(meta,meta_data)
        refs=set(g.lower().decode() for g in GUID.findall((content or b'')+b'\n'+meta_data))
        own=next((g.lower().decode() for g in re.findall(rb'^guid: ([0-9a-fA-F]{32})',meta_data,re.M)),None)
        for guid in sorted(refs):
            if guid==own:continue
            if re.fullmatch(r'0{16}[def]0{15}|0{32}',guid):builtins.append({'from':p,'guid':guid});continue
            matches=index.get(guid,[])
            if len(matches)!=1:
                unresolved.append({'from':p,'guid':guid,'matches':matches,'reason':'GUID missing' if not matches else 'GUID ambiguous'});continue
            dep=matches[0];edges.append({'from':p,'guid':guid,'to':dep});queue.append(dep)
        if content and Path(p).suffix.lower() in ('.shader','.cginc','.hlsl','.compute'):
            for inc_b in re.findall(rb'#include(?:_with_pragmas)?\s+["<]([^">]+)[">]',content):
                inc=inc_b.decode('utf-8')
                choices=[posixpath.normpath(posixpath.join(posixpath.dirname(p),inc)),posixpath.normpath('client/'+inc)]
                found=next((resolved for s in choices if (resolved:=resolve_include(s))),None)
                if found:edges.append({'from':p,'include':inc,'to':found});queue.append(found)
                elif '/' not in inc and inc in ('UnityCG.cginc','Lighting.cginc','AutoLight.cginc','HLSLSupport.cginc','UnityShaderVariables.cginc','UnityPBSLighting.cginc','UnityStandardUtils.cginc','UnityLightingCommon.cginc'):
                    builtins.append({'from':p,'include':inc,'reason':'Unity built-in shader include'})
                else:include_unknown.append({'from':p,'include':inc,'tried':choices})
    # Keep folder GUIDs stable without copying their contents.
    for p in list(records):
        for parent in Path(p).parents:
            rel=parent.as_posix()+'.meta'
            if rel in tree and rel not in records:inspect(rel,blob(rel))
    out.mkdir(parents=True)
    payload=[]; review=[]
    for p,rec in records.items():
        if rec['target_status'] in ('real_same','eol_only') or not rec['source_real_available']:continue
        category='review_only' if rec['target_status']=='real_different' else 'payload'
        dest=out/category/p;dest.parent.mkdir(parents=True,exist_ok=True)
        source=rec['source_location']
        if source.startswith('git:'):dest.write_bytes(blob(p))
        else:shutil.copy2(source,dest)
        assert file_sha(dest)==rec['source_sha256']
        rec[category]=str(dest)
        (review if category=='review_only' else payload).append(p)
    summary={status:sum(r['target_status']==status for r in records.values()) for status in ('real_same','eol_only','real_different','lfs_pointer','missing')}
    manifest={'source_repo':str(repo),'source_ref':rev,'target_root':str(target),'seed':a.seed,'guid_index_entries':len(index),'asset_count':len(visited),'records_count':len(records),'summary':summary,'records':list(records.values()),'edges':edges,'builtins':builtins,'package_providers':package_providers,'unresolved_guids':unresolved,'unresolved_includes':include_unknown,'missing_lfs_objects':payload_missing,'payload_files':payload,'payload_bytes':sum(records[p]['source_bytes'] for p in payload),'review_only_files':review,'review_only_do_not_overwrite_target':True,'target_modified':False,'runtime_tested':False}
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'guid_index.json').write_text(json.dumps(index,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k not in ('records','edges','builtins','review_only_files')},ensure_ascii=False))


if __name__=='__main__':main()
