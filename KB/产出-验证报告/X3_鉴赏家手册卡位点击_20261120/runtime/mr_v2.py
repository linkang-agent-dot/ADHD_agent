import argparse,json,sys,time,subprocess
from pathlib import Path
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent))
from mr_ops import request
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=['prepare','ready']);a=ap.parse_args()
ready=a.phase=='ready'
state=[]
old=request('GET','/projects/2859/merge_requests/5940')
if old['state']=='merged' and old['title'].startswith('Draft:'):
    request('PUT','/projects/2859/merge_requests/5940',{'title':old['title'].removeprefix('Draft: ')})
for tag,target,branch,wt in [('master','master','fix/cardbook-handbook-prefab-master-20261120','D:/X3Worktrees/cardbook-handbook-prefab-master-20261120'),('df','dev_festival','fix/cardbook-handbook-click-df-20261120','D:/X3Worktrees/cardbook-handbook-click-df-20261120')]:
    commit=subprocess.check_output(['git','-C',wt,'rev-parse','HEAD']).decode().strip()
    title=('' if ready else 'Draft: ')+f'X3NEW-修复手册首格及全部卡位点击（{target}序列化预绑定）'
    desc='''手册首格仍打不开详情的实机修复。旧!5940的OnLoad补字段只修了8个克隆，首格复用的Slot模板Start已在OnLoad之前执行，监听为0；实机已推翻旧3行方案。master旧MR在实测时已合入，本次为后续修复；df更新原!5941。

## 最终改动

- `client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab:29624`：仅在手册内的MiniGameCard嵌套实例覆写MiniGameCardItem.TriggerListener，指向该实例自己的既有EventTriggerListener；5行property override+12行stripped引用记录，共17增，不改变任何布局/显隐/资源/其他控件。
- 删除旧`UICardBookHandbook.cs:111-113`的3行OnLoad补引用。master本MR是17增3删（2文件）；df相对目标分支净变更只有prefab17增（1文件）。共享MiniGameCard.prefab、MiniGameCardItem均不改。
- B续册并行：以后只需吸收手册prefab这处引用，不要保留旧OnLoad 3行；无需整文件同步C#。

## 验证与生效

- Unity AssetDatabase真实反序列化确认asset bound=True且引用==同节点EventTriggerListener（非外部prefab资产的组件）。
- 双支离线GameMainLogic全量编译0错误、306 warning，源分别7723/7728；本次使用已冻结分支源码，仅overlay已恢复原逻辑的UICardBookHandbook.cs，未把验证DLL复制进共享Unity。日志D:/HandbookClick_20261120/master-v2/client_compile.log与df-v2/client_compile.log。
- 服务器不动；客户端发DLC，包含手册资源AB与相关热更代码回退。未自行合/未发DLC。
'''
    if ready:
        r=json.loads((ROOT/'smoke-results.json').read_text(encoding='utf-8'))
        desc+='\nUnity3080/32693真实运行验证通过（游戏Play，非离线截图）：'+json.dumps(r,ensure_ascii=False)+'。原生pointerDown/up/click，录屏同案runtime/鉴赏家手册_卡位点击验证.mp4，普通/黑金/切章/切回已验；全9格监听与逐格点击回读见coverage.json。未发聊天、支付或领奖。\n'
    else:
        desc+='\n**当前Draft，正在做资源版的Play实机复验，不能以旧3行版本的编译通过当作本版GUI通过。**\n'
    desc+='\n证据入口：C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/README.md。master交zhangli；df由leader审查后合，本窗口不合。\n'
    found=request('GET','/projects/2859/merge_requests?'+__import__('urllib.parse',fromlist=['urlencode']).urlencode({'source_branch':branch,'state':'opened'}))
    found=[x for x in found if x['target_branch']==target]
    assert len(found)<=1
    if found:mr=request('PUT',f"/projects/2859/merge_requests/{found[0]['iid']}",{'title':title,'description':desc})
    else:
        body={'source_branch':branch,'target_branch':target,'title':title,'description':desc,'remove_source_branch':False}
        if tag=='master':body['assignee_id']=1518
        mr=request('POST','/projects/2859/merge_requests',body)
    (ROOT/f'mr-v2-{tag}.json').write_text(json.dumps(mr,ensure_ascii=False,indent=2),encoding='utf-8')
    state.append({'iid':mr['iid'],'state':mr['state'],'sha':mr['sha'],'branch':branch,'url':mr['web_url'],'draft':mr.get('draft',mr.get('work_in_progress'))})
print(json.dumps(state,ensure_ascii=False))
