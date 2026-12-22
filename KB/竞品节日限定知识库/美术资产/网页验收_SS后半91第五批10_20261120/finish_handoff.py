"""Finalize the exact approved SS10 only after fresh online and GUI acceptance."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;R=Path('C:/ADHD_agent/KB/竞品节日限定知识库');A=R/'美术资产';S=R/'scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(p,*args):
    v=subprocess.run([sys.executable,'-X','utf8',str(p),*map(str,args)],capture_output=True,encoding='utf-8',errors='replace')
    assert v.returncode==0,v.stdout+v.stderr
    return v.stdout
receipt=A/'SS后半91第五批10_线上交付_20261120.json';r=read(receipt);cfg=read(E/'batch.json')
assert r['result']=='PASS' and r['new_A_B_C_D']==[10,0,0,0]
assert set(r['keys'])=={'State_of_Survival-skin-'+v for v in cfg['ids']}
assert r['resource_gif_appearance_totals_4']==dict(city=483,march_skin=14,march_fx=0,city_fx=11)
assert sha('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')==r['page_sha256']
assert r['gui']['complete']['passed']
assert read(A/'网页接库_待接队列_20261119.json')['approved_pending_keys']==0
for source in read(E/'inputs/approved_manifest_union.json')['source_manifests']:
    assert sha(source['original_path'])==sha(source['path'])==source['sha256']
audit=read(E/'binary-backing-audit.json');assert audit['legacy_binary_count']==2556 and audit['legacy_binary_urls_preserved'] and audit['new_binary_count']==30
assert read(E/'E-freeze-integrity.json')['E_new_writes']==0
finish=json.loads(run('C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',E/'gui-evidence.json','--phase','finish'));assert finish['passed']
(E/'fresh-finish.json').write_text(json.dumps(finish,ensure_ascii=False,indent=2),encoding='utf-8')
method=E/'方法与接管.md';assert not method.exists()
method.write_text('''# SS后半91第五批10：接管要点

11-20 16:01精确10款获批，本批新增A10；SS主城合格GIF从151到161/314，余153配置待补，非声称314个独立在售外观。四款29200920/29200921/29201317/29201373挂主体偏小标签，不给其余款扩大标签，也不统一加“日间默认形态”。源manifest、原APK、宿主qualification/ready及历史legacy排除旗标不改写，媒体批准绑定冻结源和媒体SHA。

## 三种原源边界

86使用ss_back_legacy86_r9；87/25使用ss_back_unknown4_r9_keepawake；另7款使用ss_back_fxquality7_r10。原脚本闭包按组件PathID绑定。各批原SsOriginalCapture.apk与native_input SHA及实际capture_probe逐份复核，保持原prefab激活状态和原bundle闭包，不拿当前宿主源码替代已录APK。

86/87为原Animation启用、非空Default、PlayAutomatically=true的原Default启播，host没有手动Animation.Play；运行时legacy时钟未记录，因此不宣称已测时钟或已证明地图默认循环。历史legacy_only_86_excluded旗标保留，当前批准仅指本批实际媒体。原动态审计、原根bundle与原字段证据已冻结到网页来源凭据。

86/87/25保留原NightElement和默认激活态，没有调用世界昼夜切换、NightElement Enable/Disable/Refresh/Unload或资源请求。不推断Default态等于日间；详情保留“未触发世界昼夜切换”边界。

另7款按原NexgenDragon.FXQualityPlayer代码及原字段，运行R10 uninitialized-manager automaticPlay(2)分支，fxManagerInitialized=false、fxManualPlay=0。原manager getter/ctor没有Initialize，不宣称等价游戏SettingModule/世界品质设置。冻结host与player源码SHA和staged runtime-source一致；不使用当前UnityProject中的可变代码补证。详情标明“游戏内品质设置等价未证”。

## 接库与恢复

source-plan/batch/approved_scope/keys → inputs原manifest与逐款原源 → attachment预检和apply一次 → build-steps → binary-backing-audit → local/online/verified-scope/performance → gui-close → 父目录线上交付回执。仅这10个overlay及dynamic-cache key变化，其他key/原标签/旧媒体URL保留。

本批发现初始化漏冻结media-manifest-before，构建后审计中断。已从前一已验40005上传归档逐字节恢复，SHA70541cebc4e672ea2820662d68ec4ea74c7785ef45b6e7bf26d2ad8e08b8c444，见media-baseline-recovery.json；没有用当前生成清单充当before。prepare_ss_manifest_union现会在任何apply前冻结，build helper缺失基线就前置拒绝。已完成构建不要再apply或重建。

30个新增媒体316564442字节均落D，旧2556媒体URL保留。E保护19528文件本窗新增/更改/删除0。封面不超过6秒/3MiB，各款原生展示区间GIF和渲染帧MP4按需在详情加载；原区间依款为6、16.5、20、30或60秒，不统一声称60秒。原客户端实拍新增0。本窗没有设备、渲染、删除或移动。

接触表首中帧位于审查接触表/20261120/SS后半91第五批10/首中帧.png（实际D）；390px详情及接触表已肉眼查看。全站基线后的第2批，下一批第3批或22:11:41.816958+08先到触发全量回归，没有后台调度。
''',encoding='utf-8')
doc=A/'SS后半91第五批10_交付与接管_20261120.md';text=doc.read_text(encoding='utf-8');text+='\n[原Default启播、FXQuality受限分支和基线恢复](网页验收_SS后半91第五批10_20261120/方法与接管.md)。\n';doc.write_text(text,encoding='utf-8')
storage=Path('D:/gamelab_cache/skin_gallery_storage_20261120/D盘新增媒体_接管与恢复_20261120.md')
with storage.open('a',encoding='utf-8') as f:f.write('\n- SS后半第五批10：精确10已接；原Animation启播、FXQuality受限分支和媒体before清单恢复见[接管](C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/网页验收_SS后半91第五批10_20261120/方法与接管.md)。以后准备SS批时先冻结media-manifest-before，缺失则build前拒绝。\n')
free={v:round(shutil.disk_usage(v+':/').free/2**30,3) for v in 'CDE'}
msg=f'16:01精确SS10已接库上线，四款小主体标签按单保留。SS151→161/314，新增A10/B0/C0/D0；累计资源GIF A483/B14/C0/D11、A静图63，待接0。local+online逐key复制/源SHA/媒体播放/详情/390px/登录正反/严格性能/默认合格/共享回归及GUI{r["gui_views"]}finish-complete和最终fresh finish全PASS。原Default启播无手动Play/地图循环未证；原FXQuality未初始化管理器分支/游戏品质等价未证；原manifest及宿主历史旗标未改。新30媒体316564442B均D、2556旧URL保留，E保护19528文件0写入，本窗设备/渲染/删除/移动0。回执{receipt}；接触表美术资产/审查接触表/20261120/SS后半91第五批10/首中帧.png；SHA {r["page_sha256"]}。基线后第2批，下一批或22:11先到全站回归。C/D/E余GiB={free}。'
print(run('C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ef08-691e-78f2-a20e-5c4421016f27','--status','完成','--msg',msg))
print(json.dumps({'result':'FINAL_PASS','SS':161,'new_A_B_C_D':[10,0,0,0],'gui_views':r['gui_views'],'page_sha256':r['page_sha256'],'free_GiB':free},ensure_ascii=False))
