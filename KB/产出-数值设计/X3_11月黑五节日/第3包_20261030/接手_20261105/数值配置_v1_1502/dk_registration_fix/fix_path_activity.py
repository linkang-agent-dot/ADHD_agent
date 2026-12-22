"""Repair only the eight unpaired slot keys, without regenerating any asset.

The complete original keys prefix and the complete values section must remain
byte-identical. No Unity, git/index mutations, generated constants or whitelist.
"""
from pathlib import Path
import datetime, hashlib, json, os, re, subprocess, sys

E=Path(__file__).resolve().parent
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
TARGET='client/Assets/Res/Config/DisplayKey/Path_Activity.asset'
DISPLAY='client/Assets/Editor/Config/DisplayKey/Display_Activity.asset'
CONSTANTS='client/Assets/Scripts/Config/DisplayKeyConfig.cs'
KEYS=['DK_img_Activity_slot_'+s for s in ['machine','button_bar','button_round','button_small','title','result_tray','shop','close']]
ENV=dict(os.environ,GIT_OPTIONAL_LOCKS='0')


def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git','-C',str(W),*args],env=ENV)
def dump(name,obj):(E/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def parse(raw):
    assert raw.count(b'    values:')==1
    prefix,values=raw.split(b'    values:',1)
    keys=[x.decode() for x in re.findall(rb'^    - (DK_[^\r\n]+)\r?$',prefix,re.M)]
    vkeys=[x.decode() for x in re.findall(rb'^    - key: (DK_[^\r\n]+)\r?$',values,re.M)]
    return prefix,values,keys,vkeys


def linkage(raw):
    _,values,keys,vkeys=parse(raw)
    ds=(W/DISPLAY).read_bytes();cs=(W/CONSTANTS).read_bytes()
    links=[];protected={DISPLAY:sha(ds),CONSTANTS:sha(cs)}
    for key in KEYS:
        blocks=re.findall(rb'^  - key: '+re.escape(key[3:].encode())+rb'\r?\n(?:(?!^  - key:).)*',ds,re.M|re.S)
        assert len(blocks)==1,(key,'display_count',len(blocks))
        block=blocks[0]
        guid=re.search(rb'^    guid: ([0-9a-f]{32})\r?$',block,re.M).group(1).decode()
        export=re.search(rb'^    exportCode: (\d+)\r?$',block,re.M).group(1).decode()
        assert export=='1',(key,'exportCode')
        matches=re.findall(rb'^    - key: '+re.escape(key.encode())+rb'\r?\n      objPath: ([^\r\n]+)',values,re.M)
        assert len(matches)==1,(key,'objPath_count')
        obj=matches[0].decode('utf-8');p=W/'client'/obj;meta=Path(str(p)+'.meta')
        asset=p.read_bytes();mb=meta.read_bytes()
        is_png=asset.startswith(b'\x89PNG\r\n\x1a\n')
        lfs=re.fullmatch(rb'version https://git-lfs.github.com/spec/v1\r?\noid sha256:([0-9a-f]{64})\r?\nsize ([0-9]+)\r?\n?',asset)
        assert is_png or lfs,(key,'Neither PNG nor valid LFS pointer')
        mg=re.findall(rb'^guid: ([0-9a-f]{32})\r?$',mb,re.M)
        assert len(mg)==1 and mg[0].decode()==guid,(key,'guid/meta mismatch')
        assert re.search(rb'^  textureType: 8\r?$',mb,re.M),(key,'not Sprite')
        const=re.findall(rb'public const string '+re.escape(key.encode())+rb'\s*=\s*"'+re.escape(key.encode())+rb'"\s*;',cs)
        assert len(const)==1,(key,'constant missing/duplicate')
        protected[str(p.relative_to(W)).replace('\\','/')]=sha(asset)
        protected[str(meta.relative_to(W)).replace('\\','/')]=sha(mb)
        links.append(dict(key=key,index=vkeys.index(key),displayBareKey=key[3:],guid=guid,objPath=obj,
                          assetSHA256=sha(asset),metaSHA256=sha(mb),exportCode=1,
                          constantNameAndValueExact=True,effectiveSetStaticSource='DisplayKeyConfig public const string',
                          hasSerializedKey=key in keys,textureType=8,
                          localPNGMaterialized=is_png,
                          lfsObjectSHA256=lfs.group(1).decode() if lfs else None,
                          lfsObjectBytes=int(lfs.group(2)) if lfs else None))
    assert len({x['guid'] for x in links})==8
    return links,protected


def main():
    assert git('branch','--show-current').decode().strip()=='work/bf-slot-df-b776-20261105'
    before=(W/TARGET).read_bytes();prefix,values,keys,vkeys=parse(before)
    assert len(keys)==2103 and len(vkeys)==2111
    assert keys==vkeys[:2103]
    assert vkeys[-8:]==KEYS
    assert not set(keys)&set(KEYS)
    assert len(keys)==len(set(keys)) and len(vkeys)==len(set(vkeys))
    links,protected=linkage(before)
    index=Path(git('rev-parse','--git-path','index').decode().strip())
    if not index.is_absolute():index=W/index
    index_hash=sha(index.read_bytes());head=git('rev-parse','HEAD').decode().strip()
    before_file=E/'Path_Activity.before.asset';assert not before_file.exists(),'Do not replace pre-image'
    before_file.write_bytes(before)
    dump('inspection.json',dict(capturedAt=datetime.datetime.now().astimezone().isoformat(),scope='Static serialized dictionary repair, no UI layout or art edits',
        target=TARGET,beforeSHA256=sha(before),beforeKeys=len(keys),beforeValues=len(vkeys),
        originalPairsAligned=True,missingKeys=KEYS,links=links,protectedSHA256=protected,
        rootCause='OnAfterDeserialize uses min(keys.Count,values.Count) and adds keys[i] -> values[i]; tail 8 values were unreachable',
        runtimeVisualVerified=False,unityUsed=False))
    nl=b'\r\n' if b'\r\n' in prefix else b'\n'
    inserted=b''.join(b'    - '+key.encode()+nl for key in KEYS)
    after=prefix+inserted+b'    values:'+values
    # A second read detects concurrent writes before the sole WT mutation.
    assert (W/TARGET).read_bytes()==before
    assert all(sha((W/p).read_bytes())==h for p,h in protected.items())
    (W/TARGET).write_bytes(after)
    actual=(W/TARGET).read_bytes();p2,v2,k2,vk2=parse(actual)
    links_after,_=linkage(actual)
    checks=dict(keys2111=len(k2)==2111,values2111=len(vk2)==2111,
                everyIndexAligned=k2==vk2,allKeysUnique=len(k2)==len(set(k2)),
                original2103KeysUnchanged=k2[:2103]==keys,
                oldPrefixByteExact=p2==prefix+inserted,
                completeValuesByteExact=v2==values,
                onlyEightKeyLinesInserted=actual[:len(prefix)]+actual[len(prefix)+len(inserted):]==before,
                allEightGuidMetaObjpathConstValid=all(x['hasSerializedKey'] for x in links_after),
                protectedDisplayConstantsAssetsMetaUnchanged=all(sha((W/p).read_bytes())==h for p,h in protected.items()),
                indexUnchanged=sha(index.read_bytes())==index_hash,headUnchanged=git('rev-parse','HEAD').decode().strip()==head)
    assert all(checks.values()),checks
    dump('audit.json',dict(capturedAt=datetime.datetime.now().astimezone().isoformat(),worktree=str(W),target=TARGET,
        sourceBeforeSHA256=sha(before),sourceAfterSHA256=sha(actual),beforeKeys=2103,beforeValues=2111,afterKeys=len(k2),afterValues=len(vk2),
        valuesSHA256=sha(values),insertedKeyLines=KEYS,insertedByteCount=len(inserted),checks=checks,passed=True,
        links=links_after,protectedSHA256=protected,gitHead=head,indexSHA256=index_hash,
        onlyWTWrite=TARGET,noCommitPush=True,noUnity=True,noRuntimeVisualClaim=True,
        officialGateResults='Recorded separately in official_gates.json'))
    print(json.dumps({'passed':True,'sourceAfterSHA256':sha(actual),'keys':len(k2),'values':len(vk2),'insertedLines':len(KEYS)},ensure_ascii=False))


if __name__=='__main__':main()
