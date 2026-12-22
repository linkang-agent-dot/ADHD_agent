from pathlib import Path
import hashlib,json,os,subprocess,sys,winreg
root=Path(__file__).parent;wt=Path(r'D:\X3Worktrees\cardbook-prestige-20261120');sha='2e99c69f7f71b89e23a44f5a667db2839e0c458d'
def source(p):return subprocess.check_output(['git','-C',str(wt),'show',sha+':'+p]).decode('utf-8-sig')
paths={
'period':'server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.PrestigePeriod.cs',
'callback':'client/Assets/TFWCore/Script/Common/Manager/Handler/Server~/HandlerManager.Callback.cs',
'entity':'server/ServerCommon/Modules/Entity/EntityModule.cs',
'player':'server/GameServer/Entity/ServerPlayer.cs',
'type':'client/Assets/TFWCore/Script/Common/Manager/TypeManager.cs',
'queue':'client/Assets/Scripts/CSShared/Common/ExpireQueue.cs'}
sources={k:source(p) for k,p in paths.items()}
needles={'period':['CreateEntityCallback<int>','private void InitPrestigePeriods'], 'callback':['public void Redirect(ReloadContext','mCallback = (T)Delegate.CreateDelegate','public Action<T> CreateEntityCallback<T>','public void RedirectEntityCallback'], 'entity':['HandlerManager.Instance.RedirectEntityCallback'], 'player':['class ServerPlayer : ComponentBasedSessionEntity<IPlayerMeta>'], 'type':['public Type GetCompType'], 'queue':['public void Clear()','public void Destroy()']}
rows=[]
for key,patterns in needles.items():
    lines=sources[key].splitlines()
    for needle in patterns:
        found=[i+1 for i,l in enumerate(lines) if needle in l];assert len(found)==1,(needle,found)
        rows.append({'file':paths[key],'line':found[0],'needle':needle})
        p=root/'ai-callback-source'/paths[key];p.parent.mkdir(parents=True,exist_ok=True);p.write_text(sources[key],encoding='utf-8')
def link(needle):
    r=next(r for r in rows if r['needle']==needle)
    return f"[{Path(r['file']).name}:L{r['line']}](https://git.tap4fun.com/x3/x3-project/-/blob/{sha}/{r['file']}#L{r['line']})"
log=(root/'test-game.stdout.log').read_text(encoding='utf-8',errors='replace').splitlines()
hits=[{'line':i+1,'text':l} for i,l in enumerate(log) if any(x in l for x in ['RedirectEntityCallback: 828 callbacks','Reload Finished, usedTime: 527ms','reload[1] success'])]
assert len(hits)==3
(root/'ai-callback-evidence.json').write_text(json.dumps({'source_commit':sha,'source_lines':rows,'runtime_log':str(root/'test-game.stdout.log'),'log_sha256':hashlib.sha256((root/'test-game.stdout.log').read_bytes()).hexdigest(),'runtime_reload_excerpt':hits,'scope':'Source proves callback redirect; runtime log proves actual reload with 828 managed callbacks succeeded. No claim of separately inspecting this one delegate target.'},ensure_ascii=False,indent=2),encoding='utf-8')
body=f'''对当前commit `{sha}` 的 note904305 自查：**此条为误报，保持现有框架托管回调，不添加销毁钩子。**

1. 续册队列传入的是 `HandlerManager.Instance.CreateEntityCallback<int>(Player, ExpirePrestigePeriod)`，见{link('CreateEntityCallback<int>')}；不是把原始Hotfix委托直接挂给队列。
2. {link('public Action<T> CreateEntityCallback<T>')} 把原委托放入常驻框架 `EntityCallbackAction<T>`，登记弱引用，返回包装回调。ServerPlayer为`ComponentBasedSessionEntity<IPlayerMeta>`（{link('class ServerPlayer : ComponentBasedSessionEntity<IPlayerMeta>')}）；ShopCardGalleryMeta为其组件，具名非嵌套方法满足CheckCallback条件。
3. 每次热更 `EntityModule.OnReloading` 都调用{link('HandlerManager.Instance.RedirectEntityCallback')}，遍历已登记包装；{link('public void Redirect(ReloadContext')} 按实体ID/组件FullName取新实例及同签名方法，并在{link('mCallback = (T)Delegate.CreateDelegate')} **替换包装内部旧委托**。因此ExpireQueue可复用，实际回调已重定向新Hotfix实例。`ExpireQueue<int>`/包装本身均在常驻主程序集，不是旧Hotfix类型。
4. `Clear`确实不清callback，但“无OnPreReload销毁→仍绑定旧实例”的推断忽略了上述统一Redirect。反而若只按建议在PreReload销毁，而不改变当前OnReload按重载表条件初始化的行为，纯代码热更可能不重建截止定时器，不能直接套该建议。
5. 本轮真实本地热更（R3档、续册截止存在）日志：`ready-runtime-2010/test-game.stdout.log` L{hits[0]['line']}：`RedirectEntityCallback: 828 callbacks, 18 ms`；L{hits[1]['line']}：`Reload Finished, usedTime: 527ms`；L{hits[2]['line']}：`reload[1] success`。热更后R3/券资源/截止与防重校验不变。此日志证明实际重载和托管回调批次成功；未声称单独反射抓取这一个委托目标。

源码快照/精确行号/日志SHA：`D:/X3PrestigeMerge_Handbook_20261120/ready-runtime-2010/ai-callback-evidence.json`。该报告注明“仅diff”，未读框架。master同内容!5957新AI note904306为“无问题”。请leader据完整链路复核此误报；本窗未合MR，默认开关0。'''
(root/'df-ai-callback-reply.md').write_text(body,encoding='utf-8')
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
url=gitlab_mr.API+'/projects/2859/merge_requests/5948';mr=gitlab_mr._req('GET',url);assert mr['sha']==sha and mr['state']=='opened'
receipt=root/'df-ai-callback-reply-receipt.json';assert not receipt.exists(),'Avoid duplicate external comments'
note=gitlab_mr._req('POST',url+'/notes',{'body':body});readback=gitlab_mr._req('GET',url+'/notes/'+str(note['id']))
assert readback['body'].rstrip()==body.rstrip()
receipt.write_text(json.dumps({'id':note['id'],'url':mr['web_url']+'#note_'+str(note['id']),'sha':sha,'body_verified':True,'created_at':note['created_at']},ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified false-positive evidence replied:',note['id'])
