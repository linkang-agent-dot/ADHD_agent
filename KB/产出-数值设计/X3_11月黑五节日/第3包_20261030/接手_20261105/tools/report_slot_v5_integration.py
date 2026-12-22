"""Read-only review of the exact staged integration; writes evidence only to KB."""
from pathlib import Path
import subprocess, json, csv, io, html, hashlib, os, datetime

R=Path(__file__).resolve().parents[1]
D=R/'界面接手实现_20261106'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
M=Path('C:/x3-project')
S='19b150d0ac6fde28247d39da8c4895d80497da9e'
T='3cc61def0df120be16d53b48fe50c54344d50e94'
B='b776a1d4c8492dfc9d1315beaa7ed32cfc23c87e'
def git(*args,repo=W,check=True):
    return subprocess.run(['git','-C',str(repo),*args],env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'},capture_output=True,check=check).stdout
def sha(data):return hashlib.sha256(data).hexdigest()
def blob(ref,p):return git('show',f'{ref}:{p}',check=False)
def table(data,p):
    rows=list(csv.reader(io.StringIO(data.decode('utf-8-sig')),delimiter='\t'))
    start=3 if '/i18n/' in p else 6
    # This check concerns owned non-i18n numerical records. Text has its own L1 split-key audit.
    return rows[5],{row[0]:row for row in rows[start:] if row and row[0]}

assert git('rev-parse','HEAD').decode().strip()==S
assert git('rev-parse','MERGE_HEAD').decode().strip()==T
assert not git('ls-files','-u')
tree=git('write-tree').decode().strip()
numeric=[];exceptions=[];fail=[]
paths=git('diff','--name-only',B,S,'--','gdconfig/tsv').decode().splitlines()
for p in paths:
    if '/i18n/' in p:continue
    sb=blob(S,p);bb=blob(B,p);mb=blob(tree,p)
    sh,sr=table(sb,p);mh,mr=table(mb,p)
    if not bb:
        bh,br=sh,{}
    else:bh,br=table(bb,p)
    assert sh==mh,(p,'header changed')
    count=0
    for key,row in sr.items():
        old=br.get(key)
        if old==row:continue
        now=mr.get(key)
        if now is None:fail.append([p,key,'missing']);continue
        for col,value in enumerate(row):
            if old is not None and col<len(old) and old[col]==value:continue
            actual=now[col] if col<len(now) else None
            if actual==value:continue
            field=sh[col] if col<len(sh) else str(col)
            accepted=(p.endswith('ActvOnline__ActvOnline.tsv') and
                      ((key,field,value,actual) in [('103791','ActvType','504','507'),('103792','ActvType','505','508')]
                       or (key=='100652' and field=='RechargePointPackWhitelist')))
            if accepted:exceptions.append({'path':p,'key':key,'field':field,'source':value,'merged':actual})
            else:fail.append([p,key,field,value,actual])
        count+=1
    numeric.append({'path':p,'source_changed_records':count})
assert not fail,fail[:15]

compiled=json.loads((D/'整合后代码编译/compile_receipt.json').read_text(encoding='utf-8'))
cs_delta=git('diff','--name-only',compiled['frozen_tree'],tree,'--','*.cs').decode().splitlines()
assert not cs_delta,cs_delta
assert compiled['exit_codes']==[0,0],compiled['exit_codes']
assert json.loads((D/'整合后_server_compile.json').read_text(encoding='utf-8'))['exit']==0
assert json.loads((D/'最新目标整合导表/导表回执.json').read_text(encoding='utf-8'))['exit_code']==0
dep=W/'client/Assets/Editor/Config/tableResInfo.txt'
assert dep.read_bytes()==(W/'gdconfig/Tools/table_exporter/tableResInfo.txt').read_bytes()
assert git('show',':client/Assets/Editor/Config/tableResInfo.txt')==dep.read_bytes()

# A planning manifest only: no snapshot/apply/stop/recompile is performed on shared main.
owned=git('diff','--name-only',B,S).decode().splitlines()
overlay=[]
for p in owned:
    candidate=blob(tree,p);base=blob(B,p);dest=M/p
    current=dest.read_bytes() if dest.is_file() else b''
    norm=lambda x:x.replace(b'\r\n',b'\n')
    if norm(current)==norm(candidate):action='already_equal'
    elif norm(current)==norm(base):action='replay_after_fresh_backup'
    else:action='three_way_reconcile_after_handoff'
    overlay.append({'path':p,'action':action,'candidate_sha256':sha(candidate),'shared_sha256':sha(current),'shared_exists':dest.is_file()})
main={'head':git('rev-parse','HEAD',repo=M).decode().strip(),'branch':git('branch','--show-current',repo=M).decode().strip(),
      'dirty_entries':len(git('status','--porcelain=v1','-z',repo=M).split(b'\0'))-1}
from collections import Counter
overlay_counts=dict(Counter(x['action'] for x in overlay))
(D/'共享主仓接入_只读清单.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'candidate_tree':tree,'main':main,'counts':overlay_counts,'files':overlay,'shared_mutations':[]},ensure_ascii=False,indent=2),encoding='utf-8')

diff=git('diff','--cached','--no-ext-diff','--no-color').decode('utf-8',errors='replace')
(D/'待审核_staged.diff').write_text(diff,encoding='utf-8')
summary={'at':datetime.datetime.now().astimezone().isoformat(),'source_checkpoint':S,'target':T,'merge_base':B,'candidate_tree':tree,
 'numeric_preservation':numeric,'allowed_non_numerical_migrations':exceptions,'compiled_cs_delta':cs_delta,
 'client_exit_codes':compiled['exit_codes'],'server_exit':0,'export_exit':0,'tableResInfo_sha256':sha(dep.read_bytes()),
 'shared_main':main,'shared_overlay_counts':overlay_counts,'shared_mutations':[],'runtime_accepted':False,
 'merge_commit_created':False,'pushed_ui':False,'stage_diff_sha256':sha((D/'待审核_staged.diff').read_bytes())}
(D/'合并审阅.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

esc=html.escape
stats=git('diff','--cached','--stat').decode('utf-8',errors='replace')
changes=[('主界面','复用福箱原生角色展示、功能入口、排行榜胶囊和大奖记录；转轮显示三行，累计奖励九档横排直接领取。'),
 ('展示与切换','普通／至尊展示视频、套装与CG入口；首次至尊展示按角色保存状态。'),
 ('大奖记录','复用福箱消息及持久化，只记录标记为大奖的实际到账结果，重试不重复写入。'),
 ('资源','已定稿背景、四种道具图标和普通皮展示视频接入；三个转轮新图暂用推荐A版，未替用户定稿。'),
 ('数值','已确认的奖池、宝箱概率、BP、累充、抢购、3000／5000阶段门槛及回收保持；没有新增数值决策。'),
 ('双方融合','保留服务器团购505；老虎机主／每日按正式登记迁507／508。协议保留双方，活动字段82、礼包券字段16，官方生成版本2655。')]
checks=[('本地官方导表','exit 0，重新读回宝箱权重'),('客户端离线编译','两阶段 exit 0；当前全部C#与已编译快照一致'),('服务端编译','exit 0'),('累计数值守恒',f'{sum(x["source_changed_records"] for x in numeric)}条源改动记录逐字段核对，仅允许类型迁移及全局白名单融合'),('双向丢行审计','L1：35张表，无丢行'),('协议','3247个消息编号无冲突；使用官方生成器，版本2655'),('真实Unity／运行／录屏','尚未执行，不能视为GUI完成')]
rows=lambda xs:''.join('<tr><th>'+esc(a)+'</th><td>'+esc(b)+'</td></tr>' for a,b in xs)
page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>老虎机v5·合并审核</title><style>
body{margin:0;background:#f5f3ed;color:#18283b;font:16px/1.65 system-ui,"Microsoft YaHei",sans-serif}main{max-width:1120px;margin:auto;padding:36px 28px}h1{font-size:32px;margin:0 0 10px}h2{font-size:23px;margin-top:30px}p{margin:10px 0}header{border-left:5px solid #ac7a31;padding:8px 20px;background:white}.badge{display:inline-block;background:#fff0cb;padding:4px 12px;margin:8px 8px 4px 0;border-radius:5px}table{border-collapse:collapse;width:100%;background:white}th,td{border:1px solid #ddd8cc;padding:10px 14px;text-align:left;vertical-align:top}th{width:185px;color:#654a24}pre{font:12px/1.5 Consolas,monospace;background:#152333;color:#e5edf6;padding:16px;overflow:auto;max-height:75vh}code{overflow-wrap:anywhere}summary{cursor:pointer;padding:12px;background:#e9e3d6}details{margin-top:14px}a{color:#155c98}.note{padding:16px;border:1px solid #cdbb95;background:#fff9eb}
</style><main><header><h1>星璃老虎机 v5 · 合并审核</h1><p>界面接手已落代码，数值保持用户确认版。此页供提交整合结果前审阅。</p><span class="badge">本地候选 · 未提交合并</span><span class="badge">实机与连续录屏待做</span></header>'''
page+='<h2>本轮交付范围</h2><table>'+rows(changes)+'</table><h2>新鲜验证</h2><table>'+rows(checks)+'</table>'
page+='<h2>共享 Unity 的接入边界</h2><p class="note">共享主仓尚未写入。本次要接入同版的客户端源码、协议、资源和配置，并允许现有Unity刷新重编，随后生成prefab、启动同版本地服和连续录屏。必须先正式交回共享窗口；不另开Unity，不换客户端DLL，不切共享分支，结束按本轮新原像还原。</p>'
page+='<p>共享现场（只读观测）：'+esc(main['branch'])+' @ '+esc(main['head'][:12])+'，'+str(main['dirty_entries'])+' 条在途状态。逐文件清单已归档；正式交回时需重新冻结，当前观测不是可直接覆盖的快照。</p>'
page+='<h2>提交前需要确认的具体结果</h2><p>允许把下列候选创建为合并提交，追加到现有WIP分支；MR继续WIP，不合入dev_festival、不部署beta。随后在正式交回共享Unity后执行上述受控接入和实机验收。</p><p>源界面检查点 <code>'+S+'</code><br>目标 <code>'+T+'</code><br>候选树 <code>'+tree+'</code></p>'
page+='<details><summary>展开完整 staged diff（本次合并所有暂存内容）</summary><pre>'+esc(diff)+'</pre></details><details><summary>展开文件统计</summary><pre>'+esc(stats)+'</pre></details><p>独立协议与DK复查、数值守恒、编译、导表和共享主仓只读清单均归档在本页同目录；尚未生成运行验收证据。</p></main></html>'
(D/'合并审核.html').write_text(page,encoding='utf-8')
print(json.dumps({'report':str(D/'合并审核.html'),'candidate_tree':tree,'preserved_records':sum(x['source_changed_records'] for x in numeric),'allowed_migrations':exceptions,'shared_plan':overlay_counts,'shared_mutations':[]},ensure_ascii=False))
