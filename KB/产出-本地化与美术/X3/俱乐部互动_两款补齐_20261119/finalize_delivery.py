"""Refresh human delivery index from verified payload; never edits the repository."""
from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent
video=json.loads((R/'production_manifest.json').read_text('utf-8'))
feet=json.loads((R/'registered_foot_audit.json').read_text('utf-8'))
font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',16)
actions=['greet','idle','reject','touch_head_low','touch_head_high','touch_hand_low','touch_hand_high','touch_body_low','touch_body_high']
rows=[]
for sid,hero,name in [('103603','1036','拉拉队长·哈妮黑金'),('101705','1017','窖藏侍酒师·赛米拉')]:
    selected={x['action']:x for x in video if x['skin']==sid}
    gallery=Image.new('RGB',(990,486*9),'#e9e3d6')
    for i,act in enumerate(actions):
        x=selected[act];q=R/'batch_qa'/sid/act
        card=Image.new('RGB',(990,486),'#e9e3d6');d=ImageDraw.Draw(card)
        d.text((5,4),f'{sid} {act} / first-middle-last',font=font,fill='#222')
        for n,k in enumerate([0,x['frames']//2,x['frames']-1]):
            card.paste(Image.open(q/f'frame_{k:03d}.png').resize((330,440),Image.Resampling.LANCZOS),(n*330,46))
            d.text((n*330+5,25),f'{k/30:.2f}s',font=font,fill='#222')
        card.save(q/'first_middle_last.jpg',quality=94)
        gallery.paste(card,(0,486*i))
        f=next(f for f in feet if f['skin']==sid and f['action']==act)
        assert f['video_sha256']==x['sha256'] and f['max_abs_shift']<1.0
        rows.append(f"| {sid} | {act} | {x['first_frame']['height']} / {x['first_frame']['foot_y']} | {f['max_abs_shift']:.4f} | {x['seam']['foreground_roi_ssim']:.4f} | [三帧](batch_qa/{sid}/{act}/first_middle_last.jpg) · [预览](batch_qa/{sid}/{act}/preview.mp4) |")
    gallery.save(R/f'{sid}_9支首中尾总览.jpg',quality=94)
status_path=R/'repository_delivery.json'
repo=json.loads(status_path.read_text('utf-8')) if status_path.exists() else {}
state=f"已提交并推至 dev_festival：`{repo['commit']}`。" if repo.get('push_verified') else '资源与离线检查完成；尚未提交。'
body='''# 两款俱乐部基础动作 · 批量交付

负责人关心：两款是否已补齐自己的基础动作，是否可交资源包接入，以及还有什么没验。

**两款各 9 支专用动作 + 各 1 张点击遮罩已齐，合计 18 支 SBS、2 张遮罩及 20 个 .meta。** STATE

- [103603 哈妮黑金 · 9 支首中尾](103603_9支首中尾总览.jpg)；[同英雄取景并排](batch_qa/103603/idle/compared_to_current.png)。沿用 leader 16:39 通过的形象与 idle。
- [101705 赛米拉 · 9 支首中尾](101705_9支首中尾总览.jpg)；[同英雄取景并排](batch_qa/101705/idle/compared_to_current.png)。idle 已重做为 v3，leader 17:38 验收通过：2fps 全片 0~5s 睁眼、身形稳定；源片 121 帧眼部复核通过，v1/v2 拒用。
- 每款完整文件在 `payload/client/Assets/Res/Video/HeroClubVideo/RoleF{英雄}_{皮肤}_{动作}_sbs.mp4`。动作是 greet、idle、reject、touch_head_low/high、touch_hand_low/high、touch_body_low/high。遮罩在 `payload/client/Assets/Res/UI/Spirits/Club/images/mask/RoleF{英雄}_{皮肤}_mask.png`。

## 验收结果

视频统一 1620×1080、H.264、30fps、无音轨，按仓库现行移动端视频规则输出，18 支全片解码通过。现役同英雄首帧人物高 951–952 像素、脚底 Y=1004；新片首帧按同一标尺对齐。动作中高度随躯干和手臂姿势变化，未把动作轮廓变化当成人物缩放。

循环仅 idle；其余动作播放一次后返回 idle，依据冻结的客户端播放逻辑。哈妮 idle 首尾 SSIM=0.967610、前景颜色平均差 6.196/255；赛米拉 idle SSIM=0.951598、颜色平均差 3.872/255。数值表示接缝接近，未宣称像素完全相同。全片鞋底图案相对首帧的最大配准位移为 0.9751 像素；Alpha 最底像素另存，因为脚趾形变和压缩会影响边缘，不能直接当作刚性漂移。

两张遮罩均按各自立绘和最终 idle 重新对齐，轮廓外非零热区=0；与其他皮肤遮罩差异分别 11.40%、13.97%。模拟现役 R8 导入后，头/身体/手三个点击值为 64/128/255，均可命中。SBS 的真实 Alpha 已与去背 WebM 做差分，保留直通色，未重复反预乘。

| 皮肤 | 动作 | 首帧高度 / 脚底Y | 全片鞋底最大位移px | 首尾SSIM（只有idle用于循环） | 证据 |
|---|---|---|---|---|---|
TABLE

## 接入与剩余边界

`ResolveClubVideoPath` 和 `BuildMaskPath` 按皮肤自己的命名加载；已有收集器直接收取 HeroClubVideo 和 Club/images 目录，无需新增 DK、HeroSkin 或 HeroClubInteract 行。本次没有修改配置、代码、共饮/耳语/QTE。

[离线路径记录](offline_loading_paths.log)逐项记录真实文件及对应专用路径，[183项文件检查](payload_validation.json)、[全片脚底配准](registered_foot_audit.json)、[Alpha差分](native_alpha_audit.json)、[点击遮罩](mask_final_validation.json)可复核。离线记录是源代码规则与实际文件核对，不是 Unity 运行日志。没有使用共享 Unity，没有构建或发布 AB/DLC；资源入包并更新实际 ResourceMgr 索引后，才会在游戏中命中新增文件。需要运行时验收时向 leader 排共享窗口。

动作幅度推荐沿用本版；low 反应中的惊讶张口幅度可调。master 接入见 [master合入方案](master合入方案.md)，本单仅提交 df，未改 dev/master。
'''.replace('STATE',state).replace('TABLE','\n'.join(rows))
(R/'批量完成_交付说明.md').write_text(body,encoding='utf-8')
readme='''# 两款俱乐部基础动作 · 唯一入口

负责人关心：当前可用的是哪一版、怎么接入、还有什么没验。

当前 FINAL 为 [批量完成_交付说明](批量完成_交付说明.md)及 `payload/` 中 18 支专用 SBS、2 张点击遮罩、20 个 .meta；共 40 文件。STATE

## 决策与复用

- 骨：现役俱乐部九动作命名、专用皮肤优先/原皮回退、R8 头手身体热区、按目录收集；不改代码、配置或 DK。
- 皮：103603 只用 Role_F_36_Skin03 造型，参考同英雄 103602 取景；101705 只用 Role_F_17_Skin05 造型，参考同英雄 101704。103405 是霍普金斯，不能当作哈妮真源。
- leader 16:39 通过哈妮 idle 与两款形象；17:38 通过赛米拉 idle v3（leader_approval_1738.json）。赛米拉 v1/v2 拒用，FINAL 为眼嘴固定、发梢衣料微动的 v3。其余八动作各用本皮肤真源生成，已全部交付。
- 流程：已确认自己的立绘锚点→公司 GRFal 生成→真实 Alpha 去背→原生 SBS→同英雄整体取景校准→按现行 video_policy 输出 30fps→专用热区遮罩→离线命名/目录收集/解码与差分验收。细节和任务映射见 batch_plan.json、source_review_map.json、production_manifest.json。
- 循环检查只用于 idle。脚底刚性漂移用 RGB 鞋底图案配准；透明边缘的最底像素不是刚性脚底位置，不用它驱动补偿。修正对 RGB 与 Alpha 同步平移，首末不改位置。

## 当前证据与历史

- FINAL：payload/、batch_qa/、两款9支首中尾总览、批量完成_交付说明.md、payload_validation.json、offline_loading_paths.log、registered_foot_audit.json、mask_final_validation.json、native_alpha_audit.json。
- 实际提交/远端核验：repository_delivery.json（提交后生成）；master合入方案.md 只提供接入方案。
- 历史审样：samples/、review/、样片交审.md、sample_phase_status.json；旧片和旧状态仅作审样记录，不能替代 FINAL。Honey 样片 24fps 获批，入仓依现行策略为 30fps。
- 历史未采用处理：history_24fps_payload/、history_before_foot_stabilization/、history_alpha_endpoint_stabilization/；所有源片和过程文件保留，不删除。

离线检查不代表 Unity、AB/DLC 或真机验收；本轮未占共享 Unity。正式包需完成资源分支接入及资源包发布。
'''.replace('STATE',state)
(R/'README.md').write_text(readme,encoding='utf-8')
print('delivery index and 18 legible contacts refreshed; shoe registration <1px verified')
