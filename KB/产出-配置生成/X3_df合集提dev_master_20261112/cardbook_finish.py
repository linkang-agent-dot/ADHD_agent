import hashlib,json,subprocess,urllib.request,winreg
from pathlib import Path
ROOT=Path(__file__).resolve().parent;HERE=ROOT/'CardBookDailyPack_单文件同步';inv=json.loads((HERE/'inventory.json').read_text(encoding='utf-8'))
def load(n):return json.loads((HERE/n).read_text(encoding='utf-8'))
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,headers={'PRIVATE-TOKEN':token})
    with urllib.request.urlopen(req,timeout=60) as r:return json.load(r)
proof={};rows=[];targets={}
for t in ['dev','master']:
    c=load(f'{t}_compile_receipt.json');p=load(f'{t}_publish_receipt.json');k=load(f'{t}_commit_receipt.json');wt=Path(c['wt']);file=inv['file']
    def git(*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode().strip()
    assert git('branch','--show-current')==p['branch'] and git('rev-parse','HEAD')==p['sha'] and not git('status','--porcelain')
    assert git('diff','--name-only',c['base'],'HEAD').splitlines()==[file] and git('diff','--numstat',c['base'],'HEAD')=='0\t3\t'+file
    assert git('rev-parse','HEAD:'+file)==inv['objects']['dev_festival'][file]
    digest=hashlib.sha256((wt/file).read_bytes()).hexdigest();assert digest==inv['source_sha256'];targets[str(wt/file)]=digest
    assert c['errors']==0 and c['process_exit']==0 and str(wt/file) in Path(c['log']).with_name('client.rsp').read_text(encoding='utf-8')
    remote=git('ls-remote','origin','refs/heads/'+p['branch']).split()[0];assert remote==p['sha']
    m=api(f"merge_requests/{p['iid']}?with_merge_status_recheck=true");assert m['sha']==remote and m['state'] in ['opened','merged'] and not m.get('draft')
    notes=api(f"merge_requests/{p['iid']}/notes?per_page=20&sort=desc")
    ai=[{'id':n['id'],'author':n['author']['username'],'created_at':n['created_at'],'body':n['body']} for n in notes if n['author']['username'] in ['pf-robot','chenxiaoli'] and remote[:12] in n['body']]
    proof[t]={'iid':m['iid'],'url':m['web_url'],'tip':remote,'state':m['state'],'has_conflicts':m['has_conflicts'],'draft':m.get('draft'),'merge_status':m['merge_status'],'source_blob_exact':inv['objects']['dev_festival'][file],'source_sha256':digest,'one_file_0_add_3_delete':True,'compile_exit':c['exit'],'compile_errors':c['errors'],'warnings_total':c['warnings_total'],'closed_then_reopened':p['closed_then_reopened'],'ai_new_source_comments':ai,'merged_at':m.get('merged_at'),'merge_commit_sha':m.get('merge_commit_sha')}
    (HERE/f'{t}_mr_remote.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    rows.append(f"| {t} | [!{m['iid']}]({m['web_url']}) | `{remote}` | {m['state']} / 非Draft / 无冲突={not m['has_conflicts']} |")
(HERE/'final_verification.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
ledger=load('gui-evidence.json');ledger['targets']=targets;ledger['build']={'status':'pass','path':load('dev_compile_receipt.json')['log'],'exit_code':0,'master_log':load('master_compile_receipt.json')['log'],'scope':'Both final target source files offline compilation passed; no runtime UI or telemetry event verification'}
(HERE/'gui-evidence.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
text='''# 集卡每日礼包业务类df单文件同步：接管入口

用户要求：!5490/!5483保持原状，从各自最新origin/dev、origin/master另开fix，只把df版本UICardBookDailyPack.cs逐字节补齐，核依赖、离线编译0错后提两个小MR并close→reopen，不自行合并。

| 目标 | MR | 已核远端tip | 状态 |
|---|---|---|---|
'''+ '\n'.join(rows)+f'''

## 改了什么、为什么

两基线该CS blob均为44b62b8efcb，df为579e86d81fa85f4e0a9c8421f4efe67e91027827。差异只有RefreshBuyAll删除3行（1行注释＋2行PackViewTracer.Seen调用）；没有新类型/成员引用。该项会减少这次刷新曝光上报，未证明它属于重复曝光，也未验证其它入口上报，不将其描述为新增包装。

当前已带df完整字节，SHA256 `{inv['source_sha256']}`。UICardBookDailyPack.prefab三支blob均4e86220944f；UIBlackGoldSkinPack.cs均bd45c112343，保持原状。购买、权益、价格和控件代码的保留部分与目标旧版逐字节一致。

## 验证与证据

- inventory.json与两份source.diff：固定dev8a6ab5addcb/masterd14618a7230/dfc7a875ec3b1，只有1个删除块、0增3删；源文件快照及blob已存。
- dependency_check.json：先核两目标GiftUtils（权益/全购解析）、PrivilegeMeta.CheckPrivilege、GiftMeta（查询/购买）、PayMeta.IsGoldBrickMode、UIHelper（价格/单行适配）、导航Refresh、SlotItem.BindData声明均存在。保留代码无新增依赖。
- inspection.json：从三支相同prefab抽取真实BuyAll与Btn RectTransform父链、锚点/位置/尺寸/pivot，并核OnLoad/RefreshBuyAll绑定；gui_sop inspect通过。布局/实机不作为本单MR迁移的完成声明。
- dev_compile_receipt.json：7583源/343引用；master_compile_receipt.json：7599源/343引用。两侧均exit0、0错误，各307警告（305 CS＋2分析器，未逐条证明既有）。日志分别D:/X3Export/cardbook-daily-df-sync-<dev|master>-20261112/client_build/client_compile.log；client.rsp含最终被测源路径。
- commit_receipt与final_verification.json：相对各自基线只1CS、0增3删，HEAD blob与df完全相同，工作区干净；ls-remote/API源SHA一致。正常提交/推送钩子通过，未绕过。
- 推送前fetch：目标新增HeroChat资源/表/版本项，不涉及本次文件；只读merge-tree无冲突，证据publish_receipt.json。未把目标更新的文件搬入本MR。
- 两份publish_receipt.json记录每单close→reopen及API确认；新AI只按匹配当前SHA的评论记结果，未返回则pending。未自行合并。

编译命令：`python C:/ADHD_agent/KB/方法论/tools/x3_client_offline_compile.py --root D:/x3p-wt-cardbook-daily-<dev|master>-20261112 --out D:/X3Export/cardbook-daily-df-sync-<dev|master>-20261112/client_build`。

## 发布与未验边界

客户端CS须随DLC交付。本单不改配置、资源或prefab，因此未跑ExportTable；未操作共享Unity，实机显示/按钮/曝光BI、真包均未验，GUI ledger runtime保持pending，不报GUI完成。原合集两个MR没有被本任务修改。

## 复用与历史

现役脚本cardbook_inventory.py→cardbook_inspect.py→cardbook_setup_compile.py→cardbook_commit_publish.py→cardbook_finish.py在上级目录。先确认源blob和依赖差集，复用离线编译，再独立小MR；不复拷已经相同的资源文件。
稀疏客户端WT必须检出仓根/scripts/（正常提交视频校验器在那里）；首次遗漏导致两提交被钩子拦截，已补官方脚本正常重试，保留*_commit_missing_script.log。补校验脚本没有改变CS编译输入，不重复编译。
'''
(HERE/'README.md').write_text(text,encoding='utf-8');print(json.dumps({t:{k:d[k] for k in ['iid','tip','state','has_conflicts','merge_status']} for t,d in proof.items()},ensure_ascii=False))
