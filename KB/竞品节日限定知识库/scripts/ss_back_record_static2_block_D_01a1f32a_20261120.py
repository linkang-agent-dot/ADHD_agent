"""Link unresolved SS832/690 primary evidence, keeping the original dynamic ledger and all media submissions immutable."""
from pathlib import Path
from datetime import datetime
import json,hashlib
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a');D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120/静态候选2原源')
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
src=D/'原动态未定补证.json';e=rd(src);assert len(e['records'])==2 and e['new_A_B_C']==[0,0,0]
out=B/'补证_动态未定2_2242';out.mkdir(exist_ok=True);index=dict(at=datetime.now().astimezone().isoformat(),source=str(src),source_sha256=sha(src),records=e['records'],reference_contact=e['reference_contact'],reference_contact_sha256=e['reference_contact_sha256'],reference_contact_visually_reviewed=True,new_A_B_C=[0,0,0],qualified_count=0,ready_for_gallery=False,scope='Original Sprite references only, not classified static skins or native runtime proof');p=out/'manifest.json';p.write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf-8')
(out/'README.md').write_text('# 两原Sprite参考，动态仍未确定\n\n29200832忍者神龟、29200690冰雪之城的完整原Sprite已提取并看过，主体完整、背景干净；文件像素与原Sprite解码一致。此目录是来源补证，不是合格静态皮肤交付，新增0、ready=false。\n\n原根各0 PS/Animator/Animation；日间主体原SpriteUber无时间采样。夜间节点原禁用且Sprite为空，CityBuildingLight虽按Time/Speed采Noise，当前原Noise解码alpha恒255；可见动态与世界夜间实际绑定未证。不能凭Shader出现Time就判动态，也不据此猜静态。追原SpriteName加载与世界材质绑定是下一步；不强开节点、不改材质。三份缺依赖按官方CRC核验，仅本机HTTP取291795字节，0 AWM、无APK。\n\n全部原文件/图/编译GLSL/回执在manifest的D盘路径，原后半动态审计与冻结媒体不改。\n',encoding='utf-8')
p=B/'范围与进度.json';s=rd(p)
for row in e['records']:
 r=next(r for r in s['records'] if r['id']==row['id']);assert r['has_dynamic'] is None and not r['qualified'];r.update(dynamic_unknown_reason=row['evidence'],latest_dynamic_evidence=str(src),latest_dynamic_evidence_sha256=sha(src),source_reference_manifest=str(out/'manifest.json'))
s['last_offline_source_followup']=str(out/'manifest.json');p.write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
p=B/'接管_续做.md';s=p.read_text(encoding='utf-8');anchor='## 精确待续20（全部未合格）';assert s.count(anchor)==1
note='''## 两款动态未定的最新原源补证

[29200832/29200690补证](补证_动态未定2_2242/manifest.json)：完整原Sprite已提取、肉眼可辨，像素一致，仅参考不计合格。三份缺DLC依赖200397/202190/207536按官方CRC补齐，本机HTTP291795字节、0 AWM/无APK，原E只读。日间原SpriteUber GLSL无时间采样；原夜间节点禁用且Sprite为空。原CityBuildingLight GLSL确有(_Time.y-_NightBeginTime)/_Speed采Noise alpha，但原Noise vfx_tex_noise_05解码alpha恒255；不能仅据Time断言可见动态，也不能排除原世界运行时替换绑定后判静态。两根仍未确定，下一步追原SpriteName加载与实际夜间材质绑定，不强开原节点、不改材质。原审计账不改，独立补证留原源/GLSL/Noise SHA。

已向LZ协调是否有≥5根同类原禁用U2D可安全合批（精确ID+原闭包/字段/激活证据，各自归属不变）；未收到精确清单前不提交，不重录完成款凑数。当前新warm构建受D<6GiB预算限制，任一盘跌破5GiB停大产物报leader，未获清理授权不删挪。

'''
assert '## 两款动态未定的最新原源补证' not in s;s=s.replace(anchor,note+anchor);p.write_text(s,encoding='utf-8')
print(json.dumps(dict(reference_manifest=str(out/'manifest.json'),sha256=sha(out/'manifest.json'),qualified_increment=0),ensure_ascii=False))
