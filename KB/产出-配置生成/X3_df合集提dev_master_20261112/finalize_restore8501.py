import hashlib,json,subprocess,urllib.request,winreg
from pathlib import Path
ROOT=Path(__file__).resolve().parent;HERE=ROOT/'restore8501'
def load(n):return json.loads((HERE/n).read_text(encoding='utf-8'))
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
def api(path,method='GET',data=None):
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/'+path,method=method,headers={'PRIVATE-TOKEN':token,'Content-Type':'application/json'},data=json.dumps(data,ensure_ascii=False).encode() if data else None)
    with urllib.request.urlopen(req,timeout=60) as r:return json.load(r)
receipts={t:load(f'{t}_publish_receipt.json') for t in ['df','dev','master']};rows=[];verification={}
for t,r in receipts.items():
    c=load(f'{t}_commit_receipt.json');a=load(f'{t}_table_audit.json');e=load(f'{t}_export_receipt.json');wt=Path(c['wt']);tip=c['tip'];iid=r['iid']
    assert tip==r['sha']==subprocess.check_output(['git','-C',str(wt),'rev-parse','HEAD']).decode().strip()
    assert not subprocess.check_output(['git','-C',str(wt),'status','--porcelain']).strip()
    remote=subprocess.check_output(['git','-C',str(wt),'ls-remote','origin','refs/heads/'+c['branch']]).decode().split()[0];assert remote==tip
    table='gdconfig/tsv/ActvExchange__ActvExchange.tsv';assert hashlib.sha256((wt/table).read_bytes()).hexdigest()==a['after_table_sha256']
    changed=subprocess.check_output(['git','-C',str(wt),'diff','--name-only',c['parent'],tip]).decode().splitlines();assert changed==[table]
    assert e['exit']==0 and all(e['success_signatures'].values())
    # A df configuration-only fix does not have a newly compiled client artifact.
    if t=='df':
        c['client_source_and_assets_unchanged_from_previous_compile']=False
        c['client_source_and_assets_unchanged_from_parent']=True
        c['compile_scope']='not applicable: TSV only, no new CS compilation performed for df small MR'
        (HERE/'df_commit_receipt.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')
    if t in ['dev','master']:
        old=json.loads((ROOT/('dev_tsv_independent_audit_R1.json' if t=='dev' else 'master_tsv_independent_audit_R2_fullproof.json')).read_text(encoding='utf-8'))
        stable=[x for x in old['tables'] if x['path']!=table]
        assert len(stable)==29
        for x in stable:assert hashlib.sha256((wt/x['path']).read_bytes()).hexdigest()==x['sha256']
        c['other_29_tsv_fingerprints_stable']=True
    m=api(f'merge_requests/{iid}?with_merge_status_recheck=true');assert m['sha']==tip and m['state'] in ['opened','merged'] and not m.get('draft')
    if t=='df':
        oldtext='本轮未动CS/资源，沿用前轮同字节源码的离线编译0错和协议全生成证据；不重跑30表全量审计。'
        replacement='本df小MR仅恢复3行配置，未改CS/资源/协议，不另做客户端编译；两个合集的代码与前轮相同，沿用其原编译及协议证据。'
        body=m['description'].replace(oldtext,replacement)
        if body!=m['description']:
            m=api(f'merge_requests/{iid}','PUT',{'description':body})
            assert m['description']==body
        (HERE/'df_mr_description.md').write_text(m['description'],encoding='utf-8')
    (HERE/f'{t}_mr_remote.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
    notes=api(f'merge_requests/{iid}/notes?per_page=20&sort=desc')
    ai=[{'id':n['id'],'author':n['author']['username'],'at':n['created_at'],'body':n['body']} for n in notes if n['author']['username'] in ['pf-robot','chenxiaoli'] and (tip[:12] in n['body'] or tip in n['body'])]
    verification[t]={'iid':iid,'tip':tip,'remote_sha':remote,'state':m['state'],'draft':m.get('draft'),'has_conflicts':m['has_conflicts'],'merge_status':m['merge_status'],'merge_commit_sha':m.get('merge_commit_sha'),'merged_at':m.get('merged_at'),'merged_by':m.get('merged_by') or m.get('merge_user'),'changed_from_parent':changed,'table_sha_stable':True,'other_29_tsv_stable':t!='df','new_source_ai_comments':ai,'closed_then_reopened':r['closed_then_reopened']}
    rows.append(f"| {'dev_festival小修' if t=='df' else t+'合集'} | [!{iid}]({m['web_url']}) | `{tip}` | {m['state']} / 非Draft / 冲突={m['has_conflicts']} |")
(HERE/'final_verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
if not (ROOT/'README_before_restore8501.md').exists():(ROOT/'README_before_restore8501.md').write_bytes((ROOT/'README.md').read_bytes())
text='''# 黑五df内容同步与8501补回：最终交接

已按用户/leader19:40定稿补回8501的3条挖孔货架。三处均已推送并close→reopen，本窗口未自行合并、未部署。最终读回df小MR已于19:53由负责人合入dev_festival（merge bcd7c9cb1d9）；dev/master仍交用户或zhangli审合。

| 目标 | MR | 已核实远端tip | 当前状态 |
|---|---|---|---|
'''+ '\n'.join(rows)+'''

## 本轮修复与决定

- 恢复850101/850102/850103，源为origin/master固定12f1c9e8d25的完整字节行；原ID/字段/限购200、20、0全保留。df从最新f5fbe3c开fix分支，只1表3增；两合集追加同一修复，不开重复合集。
- 原因：108501/108502仍IsOn1、ContentID8501；UIDigKeysShop按ContentID读货架。df3388bff854c钓鱼商店重建误把此3行当钓鱼旧行删掉，造成挖孔补给站空表。
- 用户/leader采纳ad note892465结论：8502换号、删旧竿和Catch改判定为可接受取舍，Reward删组与ResourceMgr缺符号为误报。本案先前“其余风险待定”状态已被本次决定取代；不再要求重复线上查询。本轮只修8501。
- MESSAGE2671已在两合集，补回3行时保持原字节，不重复升号。df源亦已2671；TABLE/MIN均不变。无需额外版本提交或重复推送。

## 验证

| 项 | 证据 |
|---|---|
| 官方行同步 | restore8501/source_view.json：本地仅3增source-view，原master3行逐字节加入df基线，再用x3_row_sync_branch同步三处，dry/apply全部0；无cherry-pick。 |
| 单表双向字节审计 | 三份table_audit.json：3增0删0改原行，剔除恢复3行后整表与改前字节完全相同；3行SHA同master原行，8502仍16行；AO→Content8501→Item引用有效。 |
| 三处完整本地Export | 三份export_receipt.json均exit0；protoc/localization/MD5三成功签名齐，独立验收读取日志0 ERROR/0 Traceback；表SHA稳定。 |
| 增量范围 | 各commit_receipt.json：相对父提交仅ActvExchange一表，CS/资源/导表器/VersionControl均未变；两个合集其余29表SHA与原独立审计一致。 |
| 编译/协议 | dev/master沿用final_compile.json（0错）与protocol_regeneration_r2.json（官方compare0/幂等）；本轮同字节CS/协议不重编、不重跑30表审计。df小MR纯TSV，无新客户端编译项。 |
| 独立验收 | restore8501/task_checker.json：5/5通过，涵盖3WT分支、逐字节原值、非目标字节、引用及新导表。 |
| 推送/MR | 三份publish_receipt.json及final_verification.json：ls-remote=当前tip，MR源SHA读回一致、opened非Draft；每单close→reopen已核实，新AI若未返回匹配当前SHA的评论则仍记pending。 |

Export命令（每份回执含实际命令/cwd/exit/日志）：
`python C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/run_daily_recharge_dev_export.py D:/X3Export/restore8501-<df|dev|master>-20261112-r1 <相应WT>`
有效cwd：该WT/gdconfig/Tools/table_exporter；日志为各out/ExportTable.log。没有Jenkins/jolt，没有占共享Unity。

## 原合集范围与发布待办

两合集保留11个源MR、10个唯一merge：!5441、!5451、!5465、!5471、!5450、!5350、!5327（含!5194）、!5466、!5478、!5479，依赖5441→5478→5479已满足；每侧净287文件，包含30表。8501本轮修复叠加在其上，原完整路径清单在最新MR描述。

dev !5490替代!5443/!5456/!5467/!5472，旧4单由leader关闭。本窗口不处理、不合MR。

- !5478：打包负责人补核Res/Audio/HeroClubQte进包登记并真打包。
- 艾琳娜边框留白不透明仍待df资源复核。
- 实机播放、领取、每日刷新、QTE音频释放/帧注销未验；GUI ledger仍runtime pending，不报告GUI完成。
- !5327涉及非Hotfix DataModel和网络协议，需完整服务端构建及相应进程部署重启；2671客户端与服务端配套交付。CS/资源DLC或整包由发布owner判定，Text单独热更不足以带每日任务名前缀。
- 公开版本且ENABLE_CHECK_MSG_VERSION开启时不等消息版本回1001013；源码默认false，实际线上开关未核。该静态发布事实不随本次兼容取舍改变。

## 接管入口与历史

当前FINAL：本README；restore8501/下source_view、三处table_audit/export_receipt/commit_receipt/publish_receipt、final_verification与task_checker；最新MR描述和远端快照也在该目录。
原迁移三门禁、完整源清单、逐cell独立审计保留在根目录；本轮只为ActvExchange追加授权3行，其他输入通过SHA/净diff桥接继承。旧README完整留为README_before_restore8501.md。compat_review/兼容自查结论.md是修前历史，已由本轮修复及用户定稿取代，不能再用它阻止已接受的其余取舍。

字节恢复范式：官方row_sync不支持ID过滤时，先用独立临时index构造“基线＋精确源行”的本地Git源视图，断言3增0删，再用官方工具应用；绝不倒放整张表/逆cherry-pick误带其它旧行。脚本prepare_restore8501.py、restore8501_rows.py可复用，证据包含源固定SHA与每行SHA。
'''
(ROOT/'README.md').write_text(text,encoding='utf-8');(HERE/'README.md').write_text(text,encoding='utf-8')
print(json.dumps({t:{k:d[k] for k in ['iid','tip','state','has_conflicts','merge_status']} for t,d in verification.items()},ensure_ascii=False))
