import argparse,hashlib,json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).parent
sys.path.insert(0,str(ROOT.parent))
from mr_ops import request
ap=argparse.ArgumentParser();ap.add_argument('tag',choices=['master','df']);a=ap.parse_args();tag=a.tag
wt=Path(f'D:/X3Worktrees/cardbook-sea-entry-{tag}-20261120')
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode('utf-8-sig').strip()
sha=git('rev-parse','HEAD');tree=git('rev-parse','HEAD^{tree}');branch=git('branch','--show-current')
build=Path('D:/SeaEntryOriginal_20261120')/('master-v2' if tag=='master' else 'df-v3')
r=json.loads((build/'result.json').read_text(encoding='utf-8'))
assert r['tree']==tree and r['compiled'] and r['exit_code']==0 and not r['errors'],(tag,r['tree'],tree)
assert not git('status','--porcelain')
assert git('ls-remote','origin','refs/heads/'+branch).split()[0]==sha
assert not git('log',f'origin/{branch}..HEAD','--oneline')
base='277e60170f78f37bee7d3eb047afdad890ed7ebb' if tag=='master' else 'c9f29fb577bb39ccaa5570e15187ce86cdddbcb5'
expected={'client/Assets/Scripts/UI/Player/UIPlayerInfo.cs','client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs','client/Assets/Scripts/UI/CardBook/CardGroupItem.cs','client/Assets/Scripts/UI/CardBook/UICardBook.cs'}
assert set(git('diff','--name-only',base,sha).splitlines())==expected
for rel in expected:assert (wt/rel).read_text(encoding='utf-8-sig')==(build/'src'/rel).read_text(encoding='utf-8-sig')
assert not git('diff',base,sha,'--','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs')
iid=5953 if tag=='master' else 5954;target='master' if tag=='master' else 'dev_festival'
desc=f'''用户明确要求：从海域藏品里主动选黑五，也继续使用原主书架和原UICardBook章节详情。旧版只修默认入口，主动选黑五仍跳节日页；本版把海域藏品这条链补齐，其他独立活动入口保持既有行为。

## 行为与范围

- UIPlayerInfo：海域藏品入口填写KeepOriginalUI上下文，默认普通册优先保持。
- UICardBookEntrance：在该上下文中主动选黑五不再分流到Festival；同步本地选册，保证原卡包页跟随可见册；原回收页的货币按当前册配置选择。原来的自动/显式入口分流对其他调用仍有效。
- CardGroupItem → UICardBook：传递上下文，黑五六章继续使用原章节详情与卡片点击；实际卡面、奖励、数量、进度、倒计时仍读黑五册/组。
- 复用现役普通册背景和章节牌，避免11-16黑字黑底；原标题框274.4196×130、原90字号，按实际文本宽度单行适配，不改布局坐标、不按册ID特判。
- 净变更仅上述4个C#文件；Handbook.cs没有差异，删旧3行仍只在!5944与17行prefab同MR原子生效。未改配置/协议/服务端/Festival/Handbook。

## 验证

- 当前commit `{sha}` 对应Git tree冻结全量GameMainLogic编译exit0、0错误，{r['source_count']}源；日志 `{build.as_posix()}/compile.log`，输入与依赖SHA在同目录result.json。未使用其他tree的成功结果替代。
- git diff --check通过；正常hooks push、远端SHA=HEAD、未推提交0。
- **本版未实机，保持Draft。**此前50秒录像展示的是旧分流方案，已标历史，不能作为本版通过证据。新范围需临时叠4个C#并重录，正在向leader申请共享Unity时段与新增文件的专项授权。
- 重验重点：原页选黑五后仍Entrance/1081002/六章，原UICardBook首卡与翻章，黑五标题/章节可读，卡包选册/回收货币正确，切回普通册、退出重进与原返回路径。只浏览，不购买/领奖/回收/发许愿。

独立AO106113仍进Festival再到手册，因此!5944/!5941资源修复仍有必要，本MR不重复带入。master交zhangli、df由leader审查；本窗口不合任何MR、不发DLC。

最新接管：C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/黑五走原界面_用户确认/README.md
'''
m=request('GET',f'/projects/2859/merge_requests/{iid}');assert m['state']=='opened' and m['sha']==sha
body={'title':f'Draft: X3NEW-海域藏品主动选黑五仍走原界面（{target}）','description':desc}
if tag=='master':body['assignee_id']=1518
m=request('PUT',f'/projects/2859/merge_requests/{iid}',body);assert m['draft'] and m['sha']==sha
(ROOT/f'mr-{tag}.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/f'mr-{tag}.md').write_text(desc,encoding='utf-8')
(ROOT/f'diff-{tag}.patch').write_text(git('diff',base,sha)+'\n',encoding='utf-8')
shutil.copy2(build/'compile.log',ROOT/f'compile-{tag}.log')
receipt={'iid':iid,'target':target,'sha':sha,'tree':tree,'compile_errors':0,'source_count':r['source_count'],'draft':True,'net_files':sorted(expected),'remote_equals_head':True,'unpublished_commits':0,'runtime':'未实机：旧录像不满足用户最新范围'}
(ROOT/f'delivery-{tag}.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
p=ROOT/'gui-evidence.json';manifest=json.loads(p.read_text(encoding='utf-8'));manifest['targets']={name:hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in manifest['targets']}
if all((ROOT/f'delivery-{t}.json').exists() for t in ['master','df']):
    combined='\n\n'.join((ROOT/f'compile-{t}.log').read_text(encoding='utf-8') for t in ['master','df']);(ROOT/'build-combined.log').write_text(combined,encoding='utf-8');manifest['build']={'status':'pass','exit_code':0,'path':str(ROOT/'build-combined.log')}
p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False))
