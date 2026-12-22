import json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
now=datetime.now().astimezone().isoformat();rows=read(D/'补网格_r2_清单.json')
for row in rows:
 row.update(visual_review='PASS：20:59/21:00最终四款×四时点接触表目视，主体完整，潜艇白遮挡已消失；GIF解码时序/尺寸/体积校验PASS。原PS缺口保持。',ready_for_partial_review=True,ready_for_full_appearance=False)
 write(D/row['model']/'补网格_r2_交付.json',row)
write(D/'补网格_r2_清单.json',rows)
s=read(D/'夜班状态.json');s.update(checkpoint_at=now,owned_active_AWM_jobs=['20261119-130243-2144f1'],phase='DW四根11原独立FX网格r2自验通过，6秒/0.715~2.254MiB（实际见清单），仍各3/7/5/10PS，不计完整B。AWM恢复后首任务未启动已取消，明确mac13重投job20261119-130243-2144f1运行；真机出现Cannot resolve destination host，候探针结束取证还机。P&S65条/80原图集真实manifest文件名已匹配，原CDN仍404。')
s['phase']=s['phase'].replace('0.715~2.254','1.206~2.254')
s['blockers']=[b for b in s['blockers'] if not b.startswith('AWM')]
write(D/'夜班状态.json',s)
(D/'夜班接管.md').write_text('''# 01a1f316夜班接管

最新19:56授权DW余项+P&S65非默认；覆盖18:24撤回。网页只01a1ef08写，LastZ原PS/真机不恢复，共享Unity/AWM Editor不碰。

## 当前交付与边界

四款补件候选：荣耀蒸汽号4网格、汉堡餐车2灯效网格、探索者潜艇1气流网格、童话速递4网格，共11原独立MeshRenderer。r2最终接触表主体完整、GIF6秒/384²/20fps/≤3MiB，逐款缺口3/7/5/10原PS保持。当前合格新增A/B/C=0/0/0；候选不冒充完整原客户端表现。以`补网格_r2_清单.json`为唯一当前候选入口，旧火车2网格和r1留作历史，r1因颜色尺度错误自验退回，不接库。原33根冻结主体GIF的SHA未变。

## 原源恢复方法与坑

原APK→world root/Transform祖先TRS→实际MeshFilter/MeshRenderer，子MeshRenderer即使位于PS父节点下也不是PS mesh-mode。车灯Quad从同套base APK的unity default resources取真网格。原run骨架采样与原贴图UV、顶点色；原GLES ShaderProgram按keyword集合精确匹配，bounded m_ProgramCode取代码，不能用大blob的#version正则位置猜分支。Almighty_D运算移植覆盖Main/Mask/Dissolve/Turb/Remap，Blender光栅/透明混合不宣称原Unity等价。

UnityPy MeshHandler可能原样返回UNorm8字节颜色：检查原Mesh.m_VertexData.m_Channels[3].format=2后除255，不能直接写FLOAT_COLOR。潜艇r1过曝就是漏了此步；format0浮点保持，不能所有来源盲除255。修复r2主体及气流正常。

源缓存D:/gamelab_cache/dw_night_01a1f316_20261119/remaining_meshes_prepared.json、selected_material_programs.json；渲染源D:/gamelab_cache/skin_catalog_8games_20261117/dark_war_survival/march_motion/batch_20261119_single_rig/night_independent_meshes_r2_01a1f316。工具dw_night_fx_prepare、dw_night_shader_select、dw_night_add_mesh_fx、dw_night_render_meshes、dw_night_stage_meshes（默认--revision r2）。每批单Blender、RAM≥3GiB、D≥5GiB；旧冻结成品不覆盖。

原PS需要匹配宿主。旧2022.3.61f1c1播放器日志明确拒绝2021.3.58f1源资源，已证loaded0/18，不重复同一路。官方匹配版安装器当前中国镜像404，release API空；没有下载/安装新Editor。

## P&S接着做

65条非默认通过source_rows原CSV ID绑定80原walk图集清单，详见../../P&S_行军_20261119/01a1f316_夜班/README.md。index的march-3不是CSV id字面值。armyXX_walk_dir_frame、原0.1s（41/46/51为.08s）、原Sprite pivot/ppu/trimoffset是成片依据；图标不能代替世界walk。

原Version列8036包，其中6696动态包不随APK。公共server.json返回CDN根但Version/army GUID直取404，未得到实际包。真实manifest文件名是GUID_abHash.assetbundles，80/80已绑定，首包带hash在CDN根和ABAsset/仍404，依赖表见原walk图集真实文件名与依赖.json。20:58 AWM恢复；已借RFCW70RHYGA（登记owner：夜班Codex01a1f316/PNS原资源CDN探针），首job20261119-125928-f2815f未启动已取消，明确--move --worker mac13后job20261119-130243-2144f1运行，输入D:/gamelab_cache/_awm/20261119/pns_night_01a1f316_cdn。21:05本游戏安全截图显示Cannot resolve destination host；候定时探针结束。后续查status→只取自己job的out→核原资源URL/MD5→一包可读再批量；无账号输入、不购买、不触别人job/镜像。job结束检查仅自有新装包卸载并写还机receipt，再用la_device_original_lease.py同owner释放登记。当前不能当已归还。设备任务指定手机宿主；--wait/queue-timeout只服务--require环境等待，别给手机任务乱加。

## 调度

夜班状态.json为实时台账；CodexMarchNight-01a1f316-20261119每小时只读台账发dispatch，不自动研究。21:00已触发exit0。继续更新checkpoint，不重跑旧checkpoint生成器清空后续事件。收班active=false且停本人定时器；不碰其它窗口任务。
''',encoding='utf-8')
print(json.dumps({'at':now,'partial_roots':4,'meshes':11,'qualified_A_B_C':[0,0,0],'own_job':s['owned_active_AWM_jobs']},ensure_ascii=False))
