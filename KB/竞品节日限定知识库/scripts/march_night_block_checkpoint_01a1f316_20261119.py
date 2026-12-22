"""Persist verified partial delivery and external blockers; do not claim completion."""
import json,shutil
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班';P=R/'美术资产/交付暂存/P&S_行军_20261119/01a1f316_夜班'
C=Path(r'D:\gamelab_cache\pns_night_01a1f316_20261119');A=Path(r'D:\gamelab_cache\_awm\20261119\pns_night_01a1f316_cdn_results')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
now=datetime.now().astimezone().isoformat()
receipt=read(A/'return_receipt.json');assert receipt['terminal_state']=='passed' and receipt['cleanup_verified_by_worker'].endswith('uninstalled com.global.ztmslg')
lease=read(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json'))['devices']['RFCW70RHYGA'];assert lease['state']=='released' and lease['current_owner'] is None
probe=read(A/'out/resource_cdn_probe.json');config=read(C/'ztmslg_2022_server_live.json')
assert 'https://ztmslg-config.37games.com/2022/server.json' in probe['public_resource_urls_no_query'] and 'com.global.ztmslg' in config['appshop']
orig=read(C/'Version.txt');device=read(A/'out/resource_Version.txt');version_same=orig==device
result={'at':now,'game':'Puzzles & Survival','nondefault_count':65,'atlas_count':80,'qualified_A_B_C':[0,0,0],'source_version_device_semantically_matches_offline':version_same,'native_job':'20261119-130243-2144f1','native_game_result':'Cannot resolve destination host, no world walk obtained','native_job_passed_means':'probe script exit0; not successful game loading','actual_public_config':'https://ztmslg-config.37games.com/2022/server.json','actual_cdn':config['cdn'],'declared_backup_cdn':config['cdn2'],'legacy_metadata_literal':'puzzles-config.37games.com/server.json is not this package runtime endpoint','first_bundle_results':read(C/'bundle_guid_probe_results.json'),'hash_filename_results':read(C/'bundle_probe_results.json'),'version_file_result':'20s timeout, zero bytes, curl28','source_manifest':str(P/'原walk图集真实文件名与依赖.json'),'device_probe':str(A/'out/resource_cdn_probe.json'),'cleanup_receipt':str(A/'return_receipt.json'),'phone_registration_released':True,'retained_own_AWM_jobs':[],'next_unblock_condition':'取得本包实际完整动态资源URL或可用原atlas包；先核原Version md5，再批量，不能用默认/图标代替。'}
write(P/'当前阻塞与真机回执.json',result)
shutil.copy2(C/'device_2105_safe.png',P/'真机_域名解析失败.png')
shutil.copy2(A/'return_receipt.json',P/'真机_卸包还机回执.json')
(P/'README.md').write_text('''# P&S非默认行军：当前接管入口

65条非默认绑定80原walk图集，全部匹配原Version和AssetBundleManifest。**尚未取得非默认walk Sprite，新增合格A/B/C=0/0/0。** 原walk图集定位清单.json保留原CSV ID、GUID、abHash、MD5；原walk图集真实文件名与依赖.json补齐GUID_abHash.assetbundles真实名及依赖闭包。默认步兵与图标不顶替。

## 已核实当前卡点

原包job20261119-130243-2144f1在mac13/RFCW70RHYGA启动；真机报“Cannot resolve destination host”。探针exit0仅代表采集脚本执行完，不代表游戏进世界或行军动画通过。详情当前阻塞与真机回执.json；原画面真机_域名解析失败.png。

关键修正：metadata里的puzzles-config是遗留公用字面量，不是本包实际执行入口。原包PID资源URL实际为https://ztmslg-config.37games.com/2022/server.json，本机GET200，appshop对应com.global.ztmslg；cdn=https://ztmslg-cdn.hwrescdn.com/2022/hw/android/，cdn2配置存在但未盲目全量探测。原首包GUID名和带abHash名在根/ABAsset均404，Version.txt20s超时。当前不能把404直接定性为“原资源缺”；实际完整请求路径或版本存续尚未闭合。

worker日志明确卸载本次原先不存在的com.global.ztmslg，本地登记已released、owner=null。真机_卸包还机回执.json存实际worker日志SHA。首排队job125928-f2815f未启动已取消；本人无运行手机job、无遗留镜像/录制。

## 接着怎么做

取得实际完整动态资源URL或原atlas包后，先以Version.md5核一包，再批量，不重复准备原APK。包内6696动态包不随APK；当前7168导出图片未含非默认army集合。80图集无依赖的不强加依赖，有则按闭包取全。原run并非3D：ModelLineItem→worldformation→armyXX_walk_dir_frame，原帧数/原0.1s（41/46/51为.08s），保留Sprite pivot/ppu/trim-offset和原shadow；原类型namespace march-3通过source_rows绑定CSV id3，不能把字符串march-3当原ID。

## 路径与边界

源缓存D:/gamelab_cache/pns_night_01a1f316_20261119；真机结果D:/gamelab_cache/_awm/20261119/pns_night_01a1f316_cdn_results；输入同父pns_night_01a1f316_cdn。工具KB/scripts/pns_night_*_01a1f316_20261119.py。AWM指定设备同时明确--worker mac13（必要时--move），避免工作区落无手机节点；--wait/queue-timeout用于--require环境等待，不是设备队列参数。没有账号输入/购买/改网络；网页只01a1ef08写，本窗口未动。
''',encoding='utf-8')
s=read(D/'夜班状态.json');s.update(checkpoint_at=now,owned_active_AWM_jobs=[],owned_active_blender=False,phase='阶段阻塞：DW四根11原网格r2候选交暂存、仍缺原PS，完整新增A/B/C=0/0/0。P&S65/80原图集定位及真实名完成；真机本包域名解析失败，已回收实际ztmslg-config/2022入口，正确发行CDN首包仍404/Version超时。已卸包还机，无运行job。等待可用原动态包或匹配PS宿主后续做。')
s['blockers']=['DW原2021.3.58f1资源与现2022播放器不兼容，剩余PS无匹配宿主；不重复已证loaded0/18路线','P&S本包真机Cannot resolve destination host；实际ztmslg CDN首包根/ABAsset均404，完整下载路径/版本可用性待补']
s['current_files']['PNS_current_block']=str(P/'当前阻塞与真机回执.json');s['next_steps']=['leader审DW补网格_r2_清单；仍按效果待补标记，不计完整B','得到P&S实际完整资源URL/原包后MD5核首包再批量；得到匹配DW宿主后补原PS','整点脚本继续如实回报台账；它不自动研究，不声称等待期间在持续渲染']
write(D/'夜班状态.json',s)
p=D/'夜班接管.md';old=p.read_text(encoding='utf-8');p.write_text('> 最新'+now+'：本轮原包探针已结束并卸包还机，当前无AWM/Blender运行。P&S实际配置入口已纠正，原动态包仍未得；详见P&S目录README与当前阻塞与真机回执.json，以下任务运行记录为历史。\n\n'+old,encoding='utf-8')
print(json.dumps({'at':now,'DW_partial_roots':4,'PNS_nondefault':65,'PNS_atlases':80,'Version_semantically_same':version_same,'qualified_A_B_C':[0,0,0],'phone_released':True,'current_block_receipt':str(P/'当前阻塞与真机回执.json')},ensure_ascii=False))
