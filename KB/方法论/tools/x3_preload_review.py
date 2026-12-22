"""X3 客户端预载差异检查。仅查 Git 对象，不替代 Unity 收集与旧包测试。"""
import argparse, subprocess, re, sys
from pathlib import PurePosixPath
from collections import Counter

ROOT = 'client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/'
MARK = 'client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset'
RAW = 'client/Tools/DLC/sync_raw_dirs.txt'
SHIP = 'Assets/Res/Unit/WorldMap/Ship/'
LISTS = ['PackageSlimOnDemand.txt','NativeUiOnDemand.txt','NativeUiMixedOnDemand.txt','HeroClubSkinOnDemand.txt','DateTravelOnDemand.txt','SirenDialogueOnDemand.txt','client/Tools/SlimPackage/android_ondemand.txt']

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',default='C:/x3-project')
    ap.add_argument('--target',required=True)
    ap.add_argument('--head',required=True)
    ap.add_argument('--source',help='原始功能分支，用于发现迁移时漏带的单文件清单')
    args=ap.parse_args()
    def git(*cmd):
        return subprocess.check_output(['git','-C',args.repo,*cmd]).decode('utf-8-sig','replace')
    def ref(name):
        return git('rev-parse','--verify','--end-of-options',name+'^{commit}').strip()
    head,target=ref(args.head),ref(args.target)
    base=git('merge-base',target,head).strip()
    paths=set(git('diff','--no-renames','--name-only','--diff-filter=AM',base,head,'--','client/Assets/Res').splitlines())
    files={p[7:] for p in paths if not p.endswith('.meta')}
    print('target',target[:12],'base',base[:12],'head',head[:12],'resources',len(files))
    def read(rev,p):
        return git('show',rev+':'+p)
    def items(v):
        return [l.strip() for l in v.splitlines() if l.strip() and not l.lstrip().startswith('#')]
    def entries(rev):
        paths=[s if s.startswith('client/') else ROOT+s for s in LISTS]
        return {p:items(read(rev,p)) for p in git('ls-tree','-r','--name-only',rev,'--',*paths).splitlines()}
    err=[];warn=[]
    xml=read(head,MARK)
    keys=re.findall(r'^    - ([a-f0-9]{32})$',xml,re.M)
    pairs=re.findall(r'^    - guid: (\w+)\s+markType: (\d+)',xml,re.M)
    if not keys or keys!=[x for x,y in pairs] or len(keys)!=len(set(keys)):
        err.append('BundleMarkConfig keys/values 数量、顺序或唯一性不符，或序列化格式变化')
    marks=dict(pairs)
    rules=entries(head);before=entries(base)
    added={x for p,v in rules.items() for x in set(v)-set(before.get(p,[]))}
    if args.source:
        src=entries(ref(args.source))
        for p,v in src.items():
            for x in files.intersection(v)-set(rules.get(p,[])):
                warn.append('源分支单图或单文件规则未同位迁入，核实替代规则 '+x)
    raw=items(read(head,RAW))
    layout=read(head,ROOT+'NativeAppearanceLayout.cs')
    strict='slimModels' in layout and 'ResidentReason' in layout
    print('NativeAppearanceLayout.slimModels',strict)
    troops=read(head,'gdconfig/tsv/UnitTroop__UnitConfigTroop.tsv')
    paths_model=read(head,'client/Assets/Res/Config/DisplayKey/Path_Model.asset')
    model_keys={p:k for k,p in re.findall(r'- key: (\S+)\s+objPath: ([^\n]+)',paths_model)}
    tree=set(git('ls-tree','-r','-z','--name-only',head,'--','client/Assets/Res').split('\0'))
    for p in sorted(files|added):
        full='client/'+p
        if p.endswith('/'):
            if not any(x.startswith(full) for x in tree):err.append('空清单目录 '+p)
            continue
        if full not in tree or full+'.meta' not in tree:
            err.append('文件、大小写或 meta 不匹配 '+p);continue
        owners=[k for k,v in rules.items() for x in v if x.lower()==p.lower() or (x.endswith('/') and p.lower().startswith(x.lower()))]
        if len(owners)>1:err.append('清单重叠 '+p+' '+str(owners))
        if p.endswith('.mp4') and not any(p.startswith(x.rstrip('/')+'/') for x in raw):
            warn.append('需确认裸流镜像覆盖 '+p)
        if p.startswith(SHIP) and p.endswith('.prefab'):
            slim=any(k.endswith(('PackageSlimOnDemand.txt','android_ondemand.txt')) for k in owners)
            dk=model_keys.get(p)
            if slim and strict and (not dk or dk not in troops):
                err.append('外观清单需投放配置，未找到 UnitConfigTroop 对应 DK '+p)
            folder=PurePosixPath(p).parent
            meta=read(head,'client/'+str(folder)+'.meta')
            guid=re.search(r'^guid: (\w+)',meta,re.M)[1]
            if not slim and marks.get(guid)!='1':warn.append('需核对船皮继承标记和投放配置 '+p)
            if p.split('/')[-2]!=PurePosixPath(p).stem:warn.append('船皮目录与文件名不一致 '+p)
            for x in sorted(tree):
                if x.startswith('client/'+str(folder)+'/') and x.endswith('.meta') and x[:-5] not in tree:
                    g=re.search(r'^guid: (\w+)',read(head,x),re.M)
                    if g and marks.get(g[1])=='0':warn.append('子目录覆盖为 INSTALL '+x)
            print('ship',dk,'slim',slim,'folderMark',marks.get(guid),'guid',guid)
    for x in err:print('ERROR',x)
    for x in warn:print('REVIEW',x)
    print('errors',len(err),'review',len(warn),'仅静态预检')
    return 1 if err else 0

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
