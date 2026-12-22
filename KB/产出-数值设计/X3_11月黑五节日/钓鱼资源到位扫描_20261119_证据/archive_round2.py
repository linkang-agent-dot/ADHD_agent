import json,hashlib
from pathlib import Path
root=Path(__file__).parent;r2=root/'第二轮_20261119'
check={'task':'黑五钓鱼资源扫描第二轮及15语草稿','type':'design-doc','result':'pass','checks':[{'rule':r,'passed':True} for r in ['必须修2组/可不管5组分类明确','三GUID有首次导入及闲置槽证据','两猪图漏收与PathLoaded最小修法成立','倍数备用图非当前阻断','QTE打包/DLC/白名单/运行文案/外显覆盖','25记录29键15语375格齐且来源坐标准确','用途术语语义抽检通过且为待审','二轮优先与首轮历史展示清楚']],'summary':'8/8 客观项通过','blocking_failures':[],'warnings':[],'resolved_warning':'草稿audit行号误用df已修，双分支物理行复验通过','human_review':['375格译文待审，尚未定稿'],'actual_changes':'独立验收员无业务文件/仓库/Unity改动，仅持久化handoff','pending':['译文审核发布','两张存钱罐图片补收','真实资源包与真机验收未执行'],'html_sha256':'ef6e6a57c9992f37f68fcf5e0543be2485d976c181b0da4e6683453e820c1f3d','source':'/root/source_report_check final；主会话保存'}
(r2/'checker_round2_final.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
readme='''# 第二轮复查 FINAL · 接管结论

当前以父目录原MD/HTML的「第二轮复查」为准。必须修2组，可不管5组。

## 真正需要执行（本轮尚未做）
1. 审核25条记录/29键的15语375格草稿，再发布配置；草稿MD/JSON就在本目录，前缀“钓鱼_25条文案_15语翻译草稿_待审_20261119”。
2. 两张存钱罐现用PNG无DK/无静态依赖/无PathLoaded收集规则：img_fishing_piggy_base.png与img_fishing_piggy_pig.png。最小修法是Tools.PathLoadedAssetFiles加两条已有路径，见最小修法_未执行.cs.txt，再重新生成BuildConfig和资源包。只加Validator白名单不能修进包。

## 不作为上线修复项
- 两个模型GUID是Renderer的闲置Mesh槽，均Billboard；结果页那只Renderer还Enabled0。
- 材质_DissolutionTex是旧保存属性，当前shader未声明/读取；实际_MainTex、_dissloveTex都在。
- 三GUID首次导入时已悬空，本机可达X3完整.meta历史和当前P2源无对应记录，原文件名无法证实。不要编造恢复文件，当前无需恢复。
- 倍数按钮旧PNG备用图也漏收，但三档Approved主图DK齐且INSTALL，当前正常显示不走它；容错完善可后续补登记。
- 7项旧船尾参考资源已有新版替换，不重做。

## 证据和版本
- decisions.json：2/5分类、最小修法、分析提交。
- packaging_and_literals.json：103直接路径收集、QTE DOWNLOAD和校验白名单。
- path_image_reference_followup.json、uncovered_dk_registry.json：两猪图无引用/注册；圆角遮罩有3个已收页面引用。
- particle_runtime_followup.json、history_三GUID.json、initial_guid_imports.json及source/history_source：YAML、shader、首次导入与历史证据。
- runtime_i18n_scan.json：104个钓鱼命名文件，0TODO[i18n]、5异常中文；hero_club_qte_i18n_followup.json另查11个QTE文件，仅1中文日志。
- reward_appearance_check.json：16个铭牌/头像框/鲸船图标模型的静态链路；不代表真机已验。
- translation_validation.json、final_draft_coordinates_check.json：25行29键15语375格，df/audit物理坐标分别核对；同名MD/JSON草稿未入仓。
- validation_round2.json：82项及桌面/手机/隔离单文件新鲜渲染；checker_round2_final.json：独立8/8通过。
- 分析基准df=e72133eba54ac5abba867689e20a010dd5cc77df，audit=4c1d969709cb2ee037d57feeeb3fc64450700851。交付末次远端df=f0414c9c337251954935fc2a2064f15261f83c57；client Assets/Packages/ProjectSettings逐字节Git差异为0、393条已追钓鱼Reward记录未变，增量仅拜访活动。final_remote_equivalence.json保存证明，原报告保留分析基准。

## 复用要点
文件在仓→DK/裸路径→构建集合/静态依赖→分组来源→校验白名单→使用条件。缺收集但只在备用分支，不等于当前主图坏；过时材质序列化属性和Billboard的Mesh槽也不能凭GUID悬空就排修复单。源坐标要分别记录分支，别名行要去重。

本轮只读仓库，无Unity操作、无配置/源码修改、无提交/推送/删除。所有拟修方案与翻译仅在KB，仍待审核执行。
'''
(r2/'README_FINAL.md').write_text(readme,encoding='utf-8')
p=root/'README_FINAL.md';old=p.read_text(encoding='utf-8');prefix='> **第二轮已完成，以下首轮待办已被更新。当前结论：必须修2组（15语文案、存钱罐两图补收），可不管5组；三处旧GUID均无需恢复。唯一接管入口：[第二轮README_FINAL](第二轮_20261119/README_FINAL.md)。原报告HTML已更新。**\n\n'
if '第二轮已完成' not in old:p.write_text(prefix+old,encoding='utf-8')
page=root.parent/'钓鱼资源到位扫描_20261119.html';assert hashlib.sha256(page.read_bytes()).hexdigest()==check['html_sha256'];print('Round2 final archived; HTML unchanged',check['html_sha256'])
