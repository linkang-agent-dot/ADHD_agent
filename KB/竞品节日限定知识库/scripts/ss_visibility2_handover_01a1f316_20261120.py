"""Expose prepared blocked V9 at the existing entry without rewriting frozen media evidence."""
import hashlib,json
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
text='''V9 Night两根29200668/29200712已准备（原10/30秒，原PPtr24整包101.59MiB）：只允许原type0 Visibility、保原prefab启用状态，原资源请求未恢复则失败，不冒充原世界昼夜。已编译Succeeded/0错/exit0、NDK还原，冻结输入及源码见[运行阻塞_VN2_1247](运行阻塞_VN2_1247/README.md)。mac13提交前空间不足3GiB（首次118MiB，最新复核1.72GiB），无job/无安装/未占手机。空间恢复后fresh设备/worker再用冻结输入，不降门禁不清别人文件。Night120中92仅字段匹配、28要原判型，均未新增合格。对方40归属不变，最新回到Night20私有宿主试录；本窗没有DayR5，日夜校准入口属于SS_后半_01a1f32a/接管_续做.md。'''
p=R/'scripts/ss_current_handover_01a1f316_20261120.py';s=p.read_text(encoding='utf-8-sig');needle='V8救回29201474/29201475：';assert s.count(needle)==1;s=s.replace(needle,text+'\n\n'+needle)
old='Night原链已交01a1f6a7，该窗40认领保留但后改做LW V28、SS挂起；';new='Night原链已交01a1f6a7，该窗40认领保留，按最新11:11先做Night20私有宿主；';assert old in s;s=s.replace(old,new);p.write_text(s,encoding='utf-8')
p=A/'方法与接管_当前.md';s=p.read_text(encoding='utf-8');old='40窗现转做LW V28，SS认领保留、挂起。';assert old in s;s=s.replace(old,'40窗归属保留，按最新11:11已回Night20私有宿主试录。');anchor='## 已证可复用的渲染骨架';assert s.count(anchor)==1;s=s.replace(anchor,'## V9两根准备与运行阻塞\n\n'+text+'\n\n'+anchor);p.write_text(s,encoding='utf-8')
p=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(p);events=state['qualified_events'];before=len(events);state.update(checkpoint_at=datetime.now().astimezone().isoformat(),phase='SS本窗173自验46待审/余127；Shader2各15秒180帧RGB相同未计合格。Night两根V9已编译/冻结，提交前mac13不足3GiB，当前无本窗job/无安装；准备与阻塞见SS运行阻塞_VN2_1247。网页未动。',SS_visibility2_block_manifest=str(A/'运行阻塞_VN2_1247/manifest.json'));assert len(state['qualified_events'])==before;p.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
exec(compile((R/'scripts/ss_current_handover_01a1f316_20261120.py').read_text(encoding='utf-8'),str(R/'scripts/ss_current_handover_01a1f316_20261120.py'),'exec'),{'__file__':str(R/'scripts/ss_current_handover_01a1f316_20261120.py'),'__name__':'__main__'})
print(json.dumps({'events_unchanged':before,'V9_block_entry':str(A/'运行阻塞_VN2_1247/manifest.json')},ensure_ascii=False))
