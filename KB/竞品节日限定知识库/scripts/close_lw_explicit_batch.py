"""Close a fully tested explicit-ID batch and publish its small handoff records."""
import argparse,json,shutil,subprocess,sys
from datetime import datetime
from pathlib import Path
from gallery_external_media import sha
from core_appearance_scope import progress

R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');SID='01a1ef08-691e-78f2-a20e-5c4421016f27'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def run(script,*args):
    p=subprocess.run([sys.executable,'-X','utf8',str(script),*map(str,args)],capture_output=True,encoding='utf-8');assert p.returncode==0,p.stdout+p.stderr;return p.stdout
def prepend(p,body):
    text=p.read_text(encoding='utf-8-sig');marker='lw-approved13-current';assert '<!-- '+marker+' -->' not in text
    heading,rest=text.split('\n',1);p.write_text(heading+'\n\n<!-- '+marker+' -->\n'+body+'\n<!-- /'+marker+' -->\n'+rest,encoding='utf-8')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--expected-A',type=int,required=True);a=ap.parse_args();e=a.evidence_dir
    scope=read(e/'approved_scope.json');packet=read(e/'attachment.json');keys=set(scope['approved_keys']);assert set(packet['keys'])==keys
    before=read(e/'overlay_before.json');after=read(C/'native_appearance_overlays.json');assert {k for k in set(before)|set(after) if before.get(k)!=after.get(k)}==keys,'Only approved keys may change'
    matrix=progress(read(A/'八款游戏皮肤索引.json')['records']);totals={c:sum(v['resource_gif_appearances'] for v in matrix if v['category']==c) for c in ['city','march_skin','march_fx']};assert list(totals.values())==[a.expected_A,14,0]
    warning_ids={v['key'].rsplit('-',1)[-1] for v in packet['actions'] if v['quality_warning']};assert warning_ids==set(scope['quality_warning_ids'])
    run(R/'scripts/collect_lw_partition_acceptance.py','--evidence-dir',e,'--receipt',a.receipt,'--extra-proof',e/'shared-regression/online-verification.json')
    tool=Path(r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py');finish=json.loads(run(tool,'check','--manifest',e/'gui-evidence.json','--phase','finish'));assert finish['passed']
    close=read(e/'gui-close.json') if (e/'gui-close.json').exists() else {'finish':finish,'complete':json.loads(run(tool,'complete','--session-id',SID))};assert close['complete']['passed'];write(e/'gui-close.json',close)
    run(R/'scripts/finalize_lw_partition.py','--receipt',a.receipt)
    run(R/'scripts/core_appearance_scope.py')
    run(R/'scripts/record_skin_demo_deployment.py','--receipt',e/'index-upload-response.json','--change','01:15精确13款已验上线，16215待重取景，16216及后未接','--proof',e/'online/verification.json','--proof',e/'performance-online/verification.json','--proof',e/'shared-regression/online-verification.json')
    r=read(a.receipt);now=datetime.now().astimezone();r.update(gui=close,resource_gif_appearance_totals=totals,verified_static_configurations=sum(v['verified_static_configurations'] for v in matrix),verified_static_appearances=sum(v['verified_static_appearances'] for v in matrix),approved_scope=str(e/'approved_scope.json'),approved_scope_sha256=sha(e/'approved_scope.json'),quality_warning_ids=sorted(warning_ids),preserved_prior_keys_verified=True,excluded_later_ids_unmodified=True,root_device_leases=0,root_renders=0,new_original_client_captures=0,free_GiB={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in ['C','D','E']},contact_sheet=str(A/'审查接触表/20261120/LW新增13_首中帧.png'));write(a.receipt,r)
    queue=read(A/'网页接库_待接队列_20261119.json');assert queue['approved_pending_keys']==0
    policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==1
    perf=r['performance'];doc=A/'LW新增13_交付与接管_20261120.md'
    doc.write_text(f'''# LW新增13：01:15精确批准批

{len(keys)}配置／{len(keys)}外观已全部接入[图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)。批准ID：16202、16204、16205、16206、16207、16208、16209、16210、16211、16212、16213、16214、16215。16215保留“主体偏小·待重取景”；16216及以后未接。此13是此前48之后的新批准，未覆盖或改写旧48冻结清单。

新增A13/B0/C0，累计资源GIF A{totals['city']}/B{totals['march_skin']}/C{totals['march_fx']}；另A静图63配置／62外观，同root合并与默认行军分账保留。前后overlay差集严格等于本13key，全部旧key不变。原客户端参考仍36段；本批GIF及渲染帧MP4来自原资源中性宿主，非原客户端实拍，不宣称随机粒子严格LCM回相。

[机器回执]({a.receipt.name}) · [精确批准与源快照](网页验收_LW新增13_20261120/approved_scope.json) · [接触表](审查接触表/20261120/LW新增13_首中帧.png)。原manifest已增长，接库只读本批冻结字节，不能把后续追加行当获批。每款has_dynamic、原root、Shader/Timeline/动画/粒子依据均随详情凭据保留；封面≤6秒／3MiB，全长GIF和原渲染帧MP4在详情。

本批local/online逐key资源SHA、复制、封面下载、详情、390px、16215警告及登录正反通过；媒体懒加载/凭据按需加载、既有LA/LZ/LW增量回归通过；GUI {r['gui_views']}状态finish/complete PASS。页面{(C/'demo/index.html').stat().st_size/1e6:.2f}MB，线上冷首屏桌面{perf[0]['cold_first_screen_seconds']}s、390px {perf[1]['cold_first_screen_seconds']}s（隔离Chromium、登录与剪贴板stub，无带宽限速）。接触表首/中帧已目检，泰语名称字体已补，原名未改。

接库方法复用attach_lw_half_explicit_subset.py：scope支持EXPLICIT_APPROVED_IDS、keys文件expected_count、quality_warning_ids及真实派单authority_label，不再强制20或硬写旧48授权。必须先预检再apply，同一批apply一次；其他key保留。verify_lw_half_explicit_subset.py的expected-A需按该批实际累计设置（本批78），不要硬抄旧65。collect_lw_partition_acceptance.py可--extra-proof追加共享验收凭据，性能报告按固定路径读取，不按列表末项猜类型。

当前已批待接0，DW4补件仅候选待审。第3批后全站回归已在前一轮完成；本13是其后第1批，下一次到第3批或{policy['next_full_web_regression_due_at']}先到触发，不是后台自动任务。本窗仅接库／批验，租机0、渲染0；当前C余{r['free_GiB']['C']}GiB、D余{r['free_GiB']['D']}GiB。媒体实际在C缓存，D目录连接不动；旧3tar在E归档，见[迁移回执](已上传tar迁移E_20261120.json)。
''',encoding='utf-8')
    for p,prefix in [(A/'原资源动态还原_接管.md',''),(R/'README.md','美术资产/'),(R/'进度.md','美术资产/')]:
        prepend(p,f'**当前执行状态（{now:%m月%d日%H:%M}）：** 01:15精确13款（16202～16215中的指定ID）已接库，16215标“主体偏小·待重取景”，16216及以后未接；此前48全部保留。新增A13/B0/C0，累计资源GIF A78/B14/C0，静图63配置／62外观。增量key复制／390px／登录正反、共享回归与GUI{r["gui_views"]}状态PASS；已批待接0，DW4候选仍待审。[本批交付与下一步]({prefix}{doc.name}) · [回执]({prefix}{a.receipt.name})。以下较早状态为历史；01:03时未审的8款现已纳入本13批准。')
    p=A/'LA_真机展示/原客户端续取证/已验实拍清单_20261119.md';prepend(p,'LW新增13款原资源GIF及渲染帧MP4已接详情，明确非原客户端实拍；LA实拍仍36段，本批新增0。[本批回执](../../'+a.receipt.name+')。')
    print(json.dumps({'result':'PASS','new':[len(keys),0,0],'totals':totals,'gui_views':r['gui_views'],'free_GiB':r['free_GiB'],'receipt':str(a.receipt)},ensure_ascii=False))

if __name__=='__main__':main()
