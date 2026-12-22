import json,re,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookDailyPack_单文件同步';inv=json.loads((HERE/'inventory.json').read_text(encoding='utf-8'));repo=r'C:\x3-project'
checks=[('GiftUtils privilege and resolve',r'public.*(GetPrivilegeBuyAllPackID|ResolveBuyAllPackID)\(',['client/Assets/Scripts/CSSharedHotfix/Game/Gift/GiftUtils.cs'],2),('PrivilegeMeta.CheckPrivilege',r'public.*CheckPrivilege\(',['client/Assets/Scripts/Entity/Player/PrivilegeMeta.cs'],1),('GiftMeta.GetGiftInfoByID/ReqBuyGift',r'public.*(GetGiftInfoByID|ReqBuyGift)\(',['client/Assets/Scripts/Entity/Player/Gift'],2),('PayMeta.IsGoldBrickMode',r'public.*IsGoldBrickMode',['client/Assets/Scripts/Entity/Player/PayMeta.cs'],1),('UIHelper price and fit',r'public.*(FitTextSingleLine|GetGiftFormattedPriceByPrice)\(',['client/Assets/Scripts/UI/Tools/UIHelper*.cs'],2),('FestivalAlbumNavigation.Refresh',r'public.*Refresh\(',['client/Assets/Scripts/UI/CardBook/FestivalAlbumNavigation.cs'],1),('SlotItem.BindData',r'public.*BindData\(',['client/Assets/Scripts/UI/CardBook/UICardBookDailyPack.SlotItem.cs'],1)]
proof={}
for target in ['dev','master']:
    result=[]
    for label,pattern,paths,minimum in checks:
        p=subprocess.run(['git','-C',repo,'grep','-n','-E',pattern,inv['refs'][target],'--',*paths],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        lines=p.stdout.decode('utf-8','replace').splitlines();assert p.returncode==0 and len(lines)>=minimum,(target,label,lines)
        result.append({'dependency':label,'declarations':lines})
    proof[target]={'new_dependency_delta':[],'reason':'Only deletion of one tracing invocation; all retained source bytes equal target. Named target declarations checked before copying.','declarations':result}
(HERE/'dependency_check.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
raw=(HERE/'source_UICardBookDailyPack.prefab').read_text(encoding='utf-8-sig');objects={};rects={}
for match in re.finditer(r'^--- !u!(\d+) &(-?\d+)\r?\n(.*?)(?=^--- !u!|\Z)',raw,re.M|re.S):
    kind,ident,block=match.groups()
    if kind=='1':
        m=re.search(r'^  m_Name: (.*)$',block,re.M)
        if m:objects[ident]=m.group(1)
    if kind=='224':
        go=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',block);parent=re.search(r'm_Father: \{fileID: (-?\d+)\}',block)
        if go and parent:rects[ident]={'go':go.group(1),'parent':parent.group(1),'block':block}
def names(ident):
    r=rects[ident];return (names(r['parent']) if r['parent'] in rects else [])+[objects.get(r['go'],r['go'])]
nodes=[]
for ident,r in rects.items():
    chain=names(ident);path='/'.join(chain)
    if path.endswith('Root/Middle/BuyAll') or path.endswith('Root/Middle/BuyAll/Btn'):
        layout={k:re.search(r'^  '+k+r': (.*)$',r['block'],re.M).group(1) for k in ['m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot'] if re.search(r'^  '+k+r': (.*)$',r['block'],re.M)}
        assert layout
        nodes.append({'path':path,'parent_chain':chain[:-1],'layout_owner':'Existing prefab RectTransform '+ident,'layout':layout,'binding_review':'UICardBookDailyPack.OnLoad binds Root/Middle/BuyAll subnodes; RefreshBuyAll computes existing price/privilege state. Only the PackViewTracer.Seen invocation is removed; node/layout/click/state bindings stay byte-identical.'})
assert nodes,'expected existing buy-all prefab nodes not found'
planned=[str(Path(fr'D:\x3p-wt-cardbook-daily-{t}-20261112')/inv['file']) for t in ['dev','master']]
inspection={'references':[str(HERE/'source_UICardBookDailyPack.prefab'),str(HERE/'source_UICardBookDailyPack.cs'),str(HERE/'dependency_check.json')],'targets':planned,'nodes':nodes,'success_criteria':['Only one file per target and exact df source blob','No new dependency symbols; target named members exist','Fresh offline client compile zero errors','MRs created and closed/reopened; runtime outside requested MR migration scope']}
(HERE/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
ledger=json.loads((HERE/'gui-evidence.json').read_text(encoding='utf-8'));ledger['inspection']=str(HERE/'inspection.json');ledger['acceptance_scope']='Single file migration / dependencies / offline compile / MRs only. Runtime GUI not verified; no GUI complete claim.'
(HERE/'gui-evidence.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8');print('dependency checks passed for both target baselines; observed prefab nodes',len(nodes))
