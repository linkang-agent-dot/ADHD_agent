"""Close the three approved partitions and refresh the handoff from fresh proofs."""
import json,re,shutil,subprocess,sys
from datetime import datetime,timedelta
from pathlib import Path
from gallery_external_media import sha
from core_appearance_scope import progress,compliant,verified_motion,identity

R=Path(__file__).resolve().parent.parent;A=R/'美术资产';E=A/'网页验收_LW后半第3批20_20261120';SID='01a1ef08-691e-78f2-a20e-5c4421016f27'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def run(script,*args):
    p=subprocess.run([sys.executable,'-X','utf8',str(script),*map(str,args)],capture_output=True,encoding='utf-8');assert p.returncode==0,p.stdout+p.stderr;return p.stdout
def prepend(p,block):
    text=p.read_text(encoding='utf-8-sig');assert '<!-- lw-approved48-current -->' not in text
    first,rest=text.split('\n',1);p.write_text(first+'\n\n<!-- lw-approved48-current -->\n'+block+'\n<!-- /lw-approved48-current -->\n'+rest,encoding='utf-8')

def main():
    assert read(E/'sequential-regression.json')['result']=='PASS'
    run(R/'scripts/collect_lw_partition_acceptance.py','--evidence-dir',E,'--receipt',A/'LW后半第3批20_上线_20261120.json','--include-full')
    tool=Path(r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py')
    if (E/'gui-close.json').exists():
        close=read(E/'gui-close.json');assert json.loads(run(tool,'check','--manifest',E/'gui-evidence.json','--phase','finish'))['passed']
    else:
        close={'finish':json.loads(run(tool,'check','--manifest',E/'gui-evidence.json','--phase','finish')),'complete':json.loads(run(tool,'complete','--session-id',SID))}
    assert all(v['passed'] for v in close.values());write(E/'gui-close.json',close)
    run(R/'scripts/finalize_lw_partition.py','--receipt',A/'LW后半第3批20_上线_20261120.json')
    page=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html');page_sha=sha(page);now=datetime.now().astimezone()
    scope=read(A/'LW后半48_批准范围冻结_20261120/approved_scope.json');keys=set(scope['approved_keys']);assert len(keys)==48
    records=read(A/'八款游戏皮肤索引.json')['records'];rows=[r for r in records if r['key'] in keys];assert len(rows)==48
    assert all(compliant(r) and verified_motion(r) and r['source_level']=='原主城Timeline还原 GIF' and (r.get('dynamic_review') or {})['has_dynamic']=='是' for r in rows)
    assert len({identity(r) for r in rows})==48
    warnings={r['key'].rsplit('-',1)[-1]:(r.get('preview_image') or {}).get('quality_warning') for r in rows if (r.get('preview_image') or {}).get('quality_warning')};assert set(warnings)=={'16184','16189'}
    full=[E/'full-native-local/verification.json',E/'full-native-online/online-verification.json',E/'full-abc-local/verification.json',E/'full-abc-online/online-verification.json',E/'full-delta-local/verification.json',E/'full-delta-online/online-verification.json',E/'local/verification.json',E/'online/verification.json',E/'performance-online/verification.json']
    for p in full:
        d=read(p);assert d['result']=='PASS'
        for v in d['views']:assert v['tested_targets'][str(page)]==page_sha
    matrix=progress(records);totals={c:sum(v['resource_gif_appearances'] for v in matrix if v['category']==c) for c in ['city','march_skin','march_fx']};assert list(totals.values())==[65,14,0]
    static=sum(v['verified_static_appearances'] for v in matrix);static_configurations=sum(v['verified_static_configurations'] for v in matrix);assert (static_configurations,static)==(63,62)
    run(R/'scripts/core_appearance_scope.py')
    perf=read(E/'performance-online/verification.json');free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in ['C','D']}
    receipt={'result':'PASS','accepted_at':now.isoformat(),'url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','page_sha256':page_sha,'page_bytes':page.stat().st_size,'approved_keys':sorted(keys),'new_A_B_C':[48,0,0],'resource_gif_appearance_totals':totals,'verified_static_A':static,'approved_scope':str(A/'LW后半48_批准范围冻结_20261120/approved_scope.json'),'approved_scope_sha256':sha(A/'LW后半48_批准范围冻结_20261120/approved_scope.json'),'partition_counts':[8,20,20],'partition_receipts':[str(A/p) for p in ['LW后半8_分批上线_20261120.json','LW后半第2批20_上线_20261120.json','LW后半第3批20_上线_20261120.json']],'warnings':warnings,'featured_middle_excerpt_ids':['16148','16168','16173','16178','16188','16189','16194'],'all_full_versions_in_details':True,'proofs':[{'path':str(p),'sha256':sha(p)} for p in full],'gui':close,'gui_views':len(read(E/'gui-evidence.json')['runtime']),'performance':perf['performance'],'free_GiB':free,'new_original_client_captures':0,'original_client_captures_retained':36,'root_device_leases':0,'root_renders':0,'deleted_files':0,'remaining_approved_keys':0,'scope_note':'48 native resource host displays accepted by leader; two smaller subjects retain warning. Not original-client captures or strict independent-particle LCM phase return.'}
    receipt['verified_static_A_configurations']=static_configurations
    dest=A/'LW后半48_线上交付_20261120.json';write(dest,receipt)
    p=A/'网页接库_批验收节奏_20261119.json';policy=read(p);assert policy['published_batches_since_full_regression']==3 or (policy['published_batches_since_full_regression']==0 and policy['last_full_web_regression_page_sha256']==page_sha)
    policy.update(last_full_web_regression_at=now.isoformat(),last_full_web_regression_page_sha256=page_sha,full_web_regression_proofs=[str(v) for v in full],published_batches_since_full_regression=0,next_full_web_regression_due_at=(now+timedelta(hours=2)).isoformat());write(p,policy)
    run(R/'scripts/record_skin_demo_deployment.py','--receipt',E/'index-upload-response.json','--change','LW后半48已批配置全部上线，三分批及全站回归通过','--proof',E/'online/verification.json','--proof',E/'full-native-online/online-verification.json','--proof',E/'performance-online/verification.json')
    handoff=A/'LW后半48_交付与接管_20261120.md'
    handoff.write_text(f'''# LW后半48：交付与接管

48配置／48外观已全部接入[图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)，分8＋20＋20三次上线。新增A48/B0/C0；累计资源GIF A65/B14/C0，另A静图63配置／62外观（LW两配置同root合并）。16184/16189按批准保留“主体偏小·待重取景”，未冒充已重构图。

批准范围以[冻结清单](LW后半48_批准范围冻结_20261120/approved_scope.json)为准：制作方00:51原报告43＋J5五款与leader00:52批准48闭合，末项16200；后来滚动清单69及更多行不自动获批。源字节与两份原始授权已快照；不回读可变清单决定范围。[线上机器回执](LW后半48_线上交付_20261120.json)。

7款按原manifest的中段6秒节选作封面，原速、原SHA保留；全部全长GIF和原渲染帧MP4进详情，后者明确“非原客户端实拍”。LA实拍仍36段，不增加计数。GIF不宣称独立随机粒子严格LCM回相，采用已批准原生展示区间。已确认没问题的惊魂号等旧素材未重做。

网页仍为唯一写者01a1ef08负责。来源/动态凭据按key懒加载，列表媒体按视口加载；主页面{page.stat().st_size/1e6:.2f}MB，线上冷首屏桌面{perf['performance'][0]['cold_first_screen_seconds']}s／390px {perf['performance'][1]['cold_first_screen_seconds']}s，隔离Chromium、公司登录正反stub，无带宽限速，不代表真实账号登录。新增key封面/详情/复制/下载/手机端逐批PASS，第3批触发的全站native＋ABC＋既有增量本地/线上回归PASS，GUI finish/complete PASS（{receipt['gui_views']}状态）。

接触表在审查接触表/20261120：LW后半明确8_首中帧.png、LW后半第2批20_首中帧.png、LW后半第3批20_首中帧.png。均为原GIF首帧＋中帧，仅辅助审查，动态完整表现看线上详情。两批20接触表已本窗口目检。

复用方法：attach_lw_half_explicit_subset.py --scope-file 冻结清单 --keys-file 分批清单 --evidence-dir 本批目录，先预检再--apply；同目录只apply一次，保留overlay_before。build_eight_skin_catalog→build_resource_hub→prepare_skin_demo→本地增量验收→prepare_gallery_media_delta→上传差量媒体→最后上传index→线上增量/性能→collect_lw_partition_acceptance→GUI finish/complete→finalize_lw_partition。第3批或2小时触发全站回归，不因旧派单复核重置计数。run_lw_partition_final_regression.py是本48末批的固定验收，其他批次勿照抄expected-A65。

媒体实际在[C盘缓存](图库媒体缓存迁移_接管_20261120.md)，D两条media目录是指向同一C目标的目录连接；原D两棵目录及tar全部保留。上传tar放C本批目录，不删连接或递归清目标。本轮删除0，租机0，渲染0；收口C余{free['C']}GiB／D余{free['D']}GiB。

当前已批准待接0，DW4补件仍仅候选待审；本轮未领回渲染/AWM任务。后续从[实时队列](网页接库_待接队列_20261119.json)接下一批正式验收清单，超过本次48的新LW素材等待独立接库指令。标准末尾“变身/Timeline循环的封面取段”保留，本轮未重写标准。
''',encoding='utf-8')
    for p,prefix in [(A/'原资源动态还原_接管.md',''),(R/'README.md','美术资产/'),(R/'进度.md','美术资产/')]:
        prepend(p,f'**当前执行状态（{now:%m月%d日%H:%M}）：** LW后半48配置／48外观全部上线，按8＋20＋20分批验收；7中段6秒封面及全长详情保留，16184/16189标“主体偏小·待重取景”。新增A48/B0/C0；累计资源GIF A65/B14/C0，另A静图63配置／62外观。当前已批待接0，DW4候选仍待审。页面8.58MB，390px/复制/登录正反及全站回归、GUI finish/complete通过。本窗仅接库，设备0、渲染0。[交付与下一步]({prefix}LW后半48_交付与接管_20261120.md) · [机器回执]({prefix}LW后半48_线上交付_20261120.json)。以下带旧时间的状态均为历史批次。')
    p=A/'LA_真机展示/原客户端续取证/已验实拍清单_20261119.md';prepend(p,'本轮LW后半48份原资源渲染帧MP4已挂详情，均明确非原客户端实拍；本表LA仍36段，新增实拍0。封面按原资源GIF及已批准原速节选，不更改原实拍字节。[交付凭据](../../LW后半48_线上交付_20261120.json)。')
    print(json.dumps({'result':'PASS','new':[48,0,0],'totals':totals,'gui_views':receipt['gui_views'],'receipt':str(dest),'free_GiB':free},ensure_ascii=False))

if __name__=='__main__':main()
