import argparse,json,subprocess,sys,urllib.parse
from pathlib import Path
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent))
from mr_ops import request

def git(wt,*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode('utf-8-sig').strip()
def save(name,obj):(ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def short(m):return {k:m.get(k) for k in ['iid','web_url','state','draft','sha','source_branch','target_branch']}
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['old-ready','new-create','verify']);a=ap.parse_args()
user=request('GET','/user');assert user['id']==1021 and user['username']=='linkang'
save('api-user.json',{'username':user['username'],'id':user['id']})
versions=json.loads((ROOT/'versions.json').read_text(encoding='utf-8'))
if a.phase=='old-ready':
    routes=json.loads((ROOT/'手册仍可达_静态证据.json').read_text(encoding='utf-8'))
    assert all(len(r)==4 for r in routes.values())
    res=[]
    for iid,sha in [(5944,'4245483e4d9d5500edec6cf119bcd7f9551603e2'),(5941,'440cb1102fcec3840a00fd91bd4de0ecce872cfb')]:
        m=request('GET',f'/projects/2859/merge_requests/{iid}')
        assert m['state']=='opened' and m['sha']==sha,short(m)
        marker='## 13:45新指令：手册仍可达，恢复审查'
        if marker not in m['description']:
            note=f'''{marker}

leader linkang-25已授权：普通海域藏品入口恢复旧普通册UI，但保留AO106113的节日独立入口。当前两目标分支：UIActvCardBookFestivalEntry.OpenFestivalAlbum → UICardBookFestival；Festival点章、FestivalAlbumNavigation.Handbook、DailyPack缺黑金资格均仍Show<UICardBookHandbook>。因此首格缺监听仍需本17行预绑定，本MR恢复审查，旧暂停说明仅为历史。

新入口改动另建Draft MR，未实机；本资源方案的既有11-20普通/黑金/切章/9格点击实机证据保持有效，仅证明本资源修复，不代替新入口实测。master新入口MR也按指令撤掉!5940旧3行，与!5944的相同删除不矛盾。master交zhangli、df交leader审查，本窗口不合并。

静态证据：C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/海域藏品入口修复_1345/手册仍可达_静态证据.json

---
'''
            body={'title':m['title'].removeprefix('Draft: '),'description':note+m['description']}
            if iid==5944:body['assignee_id']=1518
            m=request('PUT',f'/projects/2859/merge_requests/{iid}',body)
        elif m.get('draft'):
            m=request('PUT',f'/projects/2859/merge_requests/{iid}',{'title':m['title'].removeprefix('Draft: ')})
        assert m['draft'] is False and m['sha']==sha
        res.append(short(m))
    save('手册MR恢复审查.json',res);print(json.dumps(res,ensure_ascii=False))
elif a.phase=='new-create':
    out=[]
    for tag,v in versions.items():
        wt=Path(v['worktree']);target=v['target'];sha=git(wt,'rev-parse','HEAD');branch=git(wt,'branch','--show-current')
        build=Path(f'D:/SeaEntry_20261120/{tag}/result.json');r=json.loads(build.read_text(encoding='utf-8'))
        assert r['compiled'] and r['exit_code']==0 and not r['errors'] and r['tree']==git(wt,'rev-parse','HEAD^{tree}')
        remote=git(wt,'ls-remote','origin','refs/heads/'+branch).split()[0];assert remote==sha
        assert not git(wt,'log',f'origin/{branch}..HEAD','--oneline')
        desc=f'''海域藏品按钮在上次选择节日册或新册优先时，把自动选册结果当显式BookId传给UICardBookEntrance，绕过普通册自动过滤，导致跳到节日册。本MR恢复普通入口：有普通册时从玩家信息“海域藏品”进入原主书架，再由原CardGroupItem进入原UICardBook详情；当前普通册为1081001，未硬编码册号。

## 改动与影响

- UIPlayerInfo.cs:421：选册结果经UICardBookEntrance.ResolveOrdinaryEntryBookId筛选，窗口与新册提示共用最终ID。
- UICardBookEntrance.cs:450：抽出既有普通册优先筛选供两入口复用，原try/finally事件抑制、排序、只剩节日册兜底均保留。
- 不回退51ee；主动选择节日册、AO106113活动页签/日历直达、HUD组宿主、黑金功能保持既有行为。不改CardMgr全局选册、配置、协议或服务端。
'''
        if tag=='master':desc+='- 按leader13:45指令删除!5940旧OnLoad补引用3行（UICardBookHandbook.cs）。本MR共3个C#文件；!5944也有相同删除，合并时保留删除，不再恢复旧方案。撤旧代码必须与!5944的17行资源修复同批发DLC，避免只发代码撤回而丢掉克隆卡位的现有补救。\n'
        desc+=f'''
## 验证

- 本commit冻结Git源全量GameMainLogic离线编译exit0、0错误，{r['source_count']}源文件。日志：D:/SeaEntry_20261120/{tag}/compile.log；输入SHA与tree回执：同目录result.json。
- 原筛选逻辑仅抽方法，不改节日判据/排序；git diff --check通过。没有启动Unity，也未向共享工程复制DLL。
- **未实机**：共享Unity当前B在用，已向leader申请排队/交接及专项临时C#叠加验证，尚未获交接；原首格资源测试视频不能当成本入口MR已实测。

## 关联手册修复

AO106113仍进UICardBookFestival，而点章节/底栏手册/每日礼包资格跳转仍到UICardBookHandbook。因此按leader判据，手册17行仍需合入：df !5941 / master !5944已去Draft审查，本MR不重复带prefab。原UICardBook.prefab虽已有监听，不能证明节日手册不再需要修。

证据与接管：C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/海域藏品入口修复_1345/README.md
master交zhangli，df交leader审查后合；本窗口不合并、不发DLC。服务器不动，客户端相关热更代码随DLC生效（手册资源另随关联MR的AB）。
'''
        (ROOT/f'mr-{tag}.md').write_text(desc,encoding='utf-8')
        route='/projects/2859/merge_requests'
        found=request('GET',route+'?'+urllib.parse.urlencode({'state':'opened','source_branch':branch}));assert len(found)<=1
        body={'title':f'Draft: X3NEW-海域藏品默认恢复原普通册界面（{target}）','description':desc}
        if tag=='master':body['assignee_id']=1518
        if found:m=request('PUT',route+'/'+str(found[0]['iid']),body)
        else:m=request('POST',route,body|{'source_branch':branch,'target_branch':target,'remove_source_branch':False})
        assert m['sha']==sha and m['draft'] and m['state']=='opened'
        save(f'mr-{tag}.json',m);out.append(short(m))
    save('入口MR回执.json',out);print(json.dumps(out,ensure_ascii=False))
else:
    out=[]
    for iid in [5944,5941]+[x['iid'] for x in json.loads((ROOT/'入口MR回执.json').read_text(encoding='utf-8'))]:
        m=request('GET',f'/projects/2859/merge_requests/{iid}');out.append(short(m))
    save('MR最终回读.json',out);print(json.dumps(out,ensure_ascii=False))
