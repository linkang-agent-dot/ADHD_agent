"""Close the approved final Last War city effect after the due full regression."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
    v=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace');assert v.returncode==0,v.stdout+v.stderr;return v.stdout
dest=A/'D甜意绽放40013_线上交付_20261120.json';r=read(dest)
assert r['result']=='PASS' and r['keys']==['last_war-skin-40013'] and r['new_A_B_C_D']==[0,0,0,1]
assert r['resource_gif_appearance_totals_4']==dict(city=483,march_skin=14,march_fx=0,city_fx=12)
assert sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256'] and r['gui']['complete']['passed']
scope=read(E/'approved_scope.json');source=scope['sources'][0];assert sha(source['original_path'])==sha(source['path'])==source['sha256']
producer=scope['producer_approved'];assert sha(producer['path'])==producer['sha256'] and read(producer['path'])['source_submission_sha256']==source['sha256']
assert read(E/'sequential-regression.json')['result']=='PASS'
policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0 and policy['last_full_web_regression_page_sha256']==r['page_sha256']
assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
matrix=read(A/'核心四类_进度矩阵_20261120.json')['matrix'];lw=next(v for v in matrix if v['game']=='Last War' and v['category']=='city_fx');assert lw['resource_gif_appearances']==lw['eligible_source_configurations']==12
group=next(v for v in read(E/'verified-scope-online/verification.json')['construction_groups'] if v['game']=='Last War' and v['category']=='city_fx');assert group['approved']==12 and group['pending']==0
assert read(E/'binary-backing-audit.json')['legacy_binary_urls_preserved'] and read(E/'E-freeze-integrity.json')['E_new_writes']==0
run(S/'render_reviewed_media_contacts.py','--evidence-dir',E)
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed']
(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists()
method.write_text('''# 40013甜意绽放：LW主城特效收齐

11-20 16:03精确批准40013，前11款已上线，本批只新增此key。默认已验D从11到12，Last War有实际外显的主城特效12/12收齐：40001/02/03/04/05/06/07/09/10/11/12/13。原表13行含40000无特效基线，原包没有40008行，不补造缺口。完成只指该包这12款，不代表其他游戏D已齐，也不由资源存在反推当前在售。

原报审批02 manifest及独立producer批准副本分别冻结并校对source_submission_sha256，原PENDING/ready=false不改写。使用原特效挂原默认回退世界城体ModelGo/Normal、45度/FOV10固定机位、V28受光及原LOD引用重放；正常保留原特效和原Shader/源材质，不把40005的R3零容量例外泛放本款。原request、input、冻结APK、84原帧、probe和边缘审计绑定同一源版本，6秒封面2089309字节标节选，完整源区间MP4与原帧留档，非原客户端装备/购买实拍，不宣称随机粒子严格回相。

这是全站基线后的第3批，因此按既定规则跑当前key本地/线上复制与播放、390px、登录正反、性能，再跑全站native --check-copy、ABC和旧增量回归；GUI finish/complete通过后基线清零。72个旧实拍证据文件仅硬链接复用存储，当前浏览器仍下载并核SHA、交互和播放，不拿缓存代替新鲜验证。后续第3批或新截止时间先到再全站回归，无后台调度。

恢复入口：approved_scope/keys/inputs冻结原源和批准 → attachment预检/apply一次 → build/local/full-local-all → accept_reviewed_gallery_batch（cfg.close_script=close_lw_configured_batch.py）→ sequential-regression → gui-close/线上交付回执。不要重跑apply或重传已接批；新批用新命名空间并先冻结media-manifest-before。该full helper通过cfg选择通用close，原混合20款的旧专用close仍保留默认兼容。

本轮首个线上性能样本手机3.6036秒超过2秒，未当作通过；原失败保留performance-online-first-failure/verification.json。相同页面新隔离390px诊断0.3534秒，cold-mobile-diagnostic.json保留导航/资源时序，只作诊断不代验收；当时延迟没有可靠归因。未改页面、未重传媒体，使用accept_reviewed_gallery_batch --resume-after-publish核部署SHA后重跑原严格检查：最新桌面0.544秒、手机0.273秒，主体3774157字节；该次全站回归其余项续跑并通过。判据不放宽，失败记录不删除，不能据复测把首个失败改写为通过，也不能承诺任何网络下均小于2秒。

新媒体及元数据/TEMP只写D，E保护目录只读；原有key、标签、媒体URL及原始源不变。本窗设备、渲染、删除、移动均0。接触表是原GIF首帧＋中帧，实际D的contacts/city_fx_new_首中帧.png，KB入口为审查接触表/20261120/D甜意绽放40013/。同名GIF不凭ID继承旧批准，后续重渲版本仍需独立批准。
''',encoding='utf-8')
marker='<!-- d40013-final-method -->';doc=A/'D甜意绽放40013_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');assert marker not in text;text+='\n'+marker+'\n[LW主城特效12/12、原源边界与全站回归恢复](网页验收_D甜意绽放40013_20261120/方法与接管.md)。\n';doc.write_text(text,encoding='utf-8')
p=A/'D主城特效_核查与补齐清单_20261120.md';text=p.read_text(encoding='utf-8-sig');assert marker not in text;first,rest=text.split('\n',1);note='**当前完成状态：** LW主城特效已验并上线12/12，40013甜意绽放已补齐。精确12款：40001/02/03/04/05/06/07/09/10/11/12/13；40000无特效基线另计，无40008原表记录。其他游戏缺口以矩阵为准，不代表全库D完成。[最终交付](D甜意绽放40013_交付与接管_20261120.md) · [回执](D甜意绽放40013_线上交付_20261120.json)。下文D11及40013待接为历史。';p.write_text(first+'\n\n'+marker+'\n'+note+'\n'+rest,encoding='utf-8')
free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'16:03已批40013甜意绽放已增量上线：D11→12，LW主城特效12/12全齐（原表13含40000无特效基线，无40008行）；仅1key改变，前11及其余媒体URL/标签保留。local+online本key复制/来源SHA/媒体播放/390px/登录/性能、默认合格、第三批全站native --check-copy/ABC/既有增量回归及GUI{r["gui_views"]}finish-complete和fresh finish全PASS。累计资源GIF A483/B14/C0/D12、A静图63，SS161/314不变，待接0，DW4候选仍待审。回执{dest}；接触表美术资产/审查接触表/20261120/D甜意绽放40013/city_fx_new_首中帧.png。全站基线已清零，下次第3批或{policy["next_full_web_regression_due_at"]}先到。E保护19528文件0写入，设备/渲染/删除/移动0；C/D/E余GiB={free}。'
msg+='首轮手机3.604s未过记录已留，页面未改、未重传；严格复测桌面0.544s/手机0.273s，主体3.774MB；瞬时延迟未归因，详见本批方法与接管。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg))
print(json.dumps({'result':'FINAL_PASS','new_D':1,'D':12,'LW_D_complete':'12/12','gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))
