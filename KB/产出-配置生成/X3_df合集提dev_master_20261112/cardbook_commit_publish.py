import argparse,hashlib,json,os,shutil,subprocess,time,urllib.parse,urllib.request,winreg
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookDailyPack_单文件同步';inv=json.loads((HERE/'inventory.json').read_text(encoding='utf-8'))
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['dev','master']);t=ap.parse_args().target
c=json.loads((HERE/f'{t}_compile_receipt.json').read_text(encoding='utf-8'));wt=c['wt'];branch=c['branch'];file=inv['file']
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(*args):return subprocess.check_output(['git','-C',wt,*args],env=env).decode().strip()
assert c['errors']==0 and c['process_exit']==0 and git('branch','--show-current')==branch and git('rev-parse','HEAD')==c['base']
assert git('diff','HEAD','--name-only').splitlines()==[file] and hashlib.sha256((Path(wt)/file).read_bytes()).hexdigest()==inv['source_sha256']
assert git('diff','HEAD','--numstat')=='0\t3\t'+file
subprocess.run(['git','-C',wt,'add','--',file],check=True,env=env)
msg=HERE/f'{t}_commit_message.txt';msg.write_text('X3NEW-集卡每日礼包业务类同步df现行版本\n\n仅UICardBookDailyPack.cs逐字节同步df579e86d81fa，删除RefreshBuyAll原曝光调用3行；目标依赖存在，离线客户端编译0错。\n',encoding='utf-8')
commitlog=HERE/f'{t}_commit.log'
if commitlog.exists() and not (HERE/f'{t}_commit_missing_script.log').exists():shutil.copyfile(commitlog,HERE/f'{t}_commit_missing_script.log')
with commitlog.open('wb') as f:p=subprocess.run(['git','-C',wt,'commit','-q','-F',str(msg)],stdout=f,stderr=subprocess.STDOUT,env=env)
assert p.returncode==0,'normal commit hook failed: '+str(commitlog)
tip=git('rev-parse','HEAD');assert git('diff','--name-only',c['base'],tip).splitlines()==[file]
assert git('rev-parse','HEAD:'+file)==inv['objects']['dev_festival'][file] and not git('status','--porcelain')
commit={'tip':tip,'base':c['base'],'target':t,'branch':branch,'file':file,'source_blob':inv['objects']['dev_festival'][file],'normal_commit_exit':0,'commit_log':str(commitlog),'compile_receipt':str(HERE/f'{t}_compile_receipt.json')}
(HERE/f'{t}_commit_receipt.json').write_text(json.dumps(commit,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run(['git','-C',wt,'fetch','origin',t],check=True,env=env)
newtarget=git('rev-parse','origin/'+t);incoming=git('diff','--name-only',c['base'],newtarget).splitlines()
assert file not in incoming,'target file changed after pin; reassess before push'
preview=subprocess.run(['git','-C',wt,'merge-tree','--write-tree','HEAD','origin/'+t],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
assert preview.returncode==0,'latest target conflict: '+preview.stdout.decode('utf-8','replace')[:1000]
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path,method='GET',data=None):
    request=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None)
    with urllib.request.urlopen(request,timeout=60) as r:return json.load(r)
assert api('')['path_with_namespace']=='x3/x3-project'
pushlog=HERE/f'{t}_push.log'
with pushlog.open('wb') as f:p=subprocess.run(['git','-C',wt,'push','-u','origin',branch],stdout=f,stderr=subprocess.STDOUT,env=env)
assert p.returncode==0,'normal push hook failed: '+str(pushlog)
remote=git('ls-remote','origin','refs/heads/'+branch).split()[0];assert remote==tip
body=f'''将集卡每日礼包业务类与df现行版本统一：刷新一键全购栏时移除一次PackViewTracer.Seen曝光上报。最终文件逐字节等于df `{inv['refs']['dev_festival']}` 中的blob `{inv['objects']['dev_festival'][file]}`。

范围：仅`{file}`，0增3删（1行注释＋2行调用）。现有黑金包装逻辑、prefab及UIBlackGoldSkinPack.cs三分支已一致；本MR只补该单文件版本差异，来源为用户指定的!5171后续遗留核对。!5490/!5483未修改。

依赖：没有新增类型/成员；保留代码与目标原版逐字节一致。已先核目标GiftUtils、PrivilegeMeta、GiftMeta、PayMeta、UIHelper、FestivalAlbumNavigation与SlotItem的所用公开成员存在。离线客户端编译覆盖最终文件：exit0/0错误，{c['sources']}源/{c['refs']}引用，共{c['warnings_total']}条警告（未逐条证明既有）。日志`{c['log']}`。

编译命令：`{' '.join(c['command'])}`。基线`{c['base']}`；提交`{tip}`；推送前fetch后目标`{newtarget}`，只读merge-tree无冲突。新源和最新目标字节保护证据在本案目录。

此项会减少RefreshBuyAll中的这次曝光上报，未验证是否另有同入口BI上报；未把它说成“新增包装”或“修复重复曝光”。不改购买/权益/价格路径。客户端CS需随DLC交付；未实机/未真包，不操作共享Unity；不自动合并。

完整证据：C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/CardBookDailyPack_单文件同步/README.md。
'''
matches=api('merge_requests?state=all&source_branch='+urllib.parse.quote(branch,safe=''));assert len(matches)<=1
payload={'title':f'X3NEW-集卡每日礼包业务类同步df版本（{t}）','description':body}
m=api(f"merge_requests/{matches[0]['iid']}",'PUT',payload) if matches else api('merge_requests','POST',{**payload,'source_branch':branch,'target_branch':t,'remove_source_branch':False})
for attempt in range(10):
    m=api(f"merge_requests/{m['iid']}")
    if m['sha']==tip:break
    time.sleep(1)
assert m['sha']==tip and m['state']=='opened' and not m.get('draft')
assert m['description'].rstrip('\n')==body.rstrip('\n')
(HERE/f'{t}_mr_description.md').write_text(body,encoding='utf-8')
closed=api(f"merge_requests/{m['iid']}",'PUT',{'state_event':'close'});assert closed['state']=='closed'
(HERE/f'{t}_reopen_inflight.json').write_text(json.dumps({'iid':m['iid'],'tip':tip,'state':'closed'}),encoding='utf-8')
reopened=api(f"merge_requests/{m['iid']}",'PUT',{'state_event':'reopen'});assert reopened['state']=='opened'
final=api(f"merge_requests/{m['iid']}?with_merge_status_recheck=true");assert final['state']=='opened' and final['sha']==tip and not final.get('draft')
(HERE/f'{t}_mr_remote.json').write_text(json.dumps(final,ensure_ascii=False,indent=2),encoding='utf-8')
receipt={k:final.get(k) for k in ['iid','web_url','sha','state','draft','has_conflicts','merge_status','detailed_merge_status']};receipt.update(target=t,branch=branch,remote_sha=remote,closed_then_reopened=True,push_exit=0,push_log=str(pushlog),source_blob=inv['objects']['dev_festival'][file],latest_target=newtarget,latest_target_incoming_files=incoming,read_only_merge_preview_tree=preview.stdout.decode().strip(),new_ai_result='pending')
(HERE/f'{t}_publish_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False),flush=True)
subprocess.run(['python',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca6d-19d3-7783-97f3-bc8895e25ca7','--status','已提交','--msg',f"集卡每日礼包单文件{t} MR!{final['iid']} {final['web_url']} tip{tip}，远端ls-remote/API一致；仅1CS 0增3删、逐字节等df579e86d81fa，无新依赖，离线编译0错。已close→reopen、opened非Draft，新AI待回，未合。未动5490/5483；日志/证据CardBookDailyPack_单文件同步/。"],check=True)
