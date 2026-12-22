"""Update our receipt count segment without replacing another window's recipe additions."""
import json
from pathlib import Path
p=Path(r'C:\ADHD_agent\CodexMemory\RECIPES.md');raw=p.read_bytes();text=raw.decode('utf-8')
start=text.index('- **Last War原DLC原Shader/PS主城GIF**');end=text.index('\n',start);row=text[start:end]
stage=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119'
scope=json.loads((stage/'LW_前半_范围与进度.json').read_text(encoding='utf-8-sig'))
fifth=json.loads((stage/'LastWar_第五批10配置10外观/manifest.json').read_text(encoding='utf-8-sig'));assert fifth['ready_for_gallery']
own_start=row.index('leader21:56') if 'leader21:56' in row else row.index('前半累计')
own_end=row.index('；10008/16019',own_start)
new=f"前半累计{scope['done_configurations']}配置{scope['done_appearances']}外观获leader通过；第五批10款逐款高光封面leader02:42已通过，原PNG抽样/显式选窗/新GIF四时点解码是已验方法（后续数量以总账为准）"
crop=stage/'LastWar_16001_16007_退回重取景复审_0501/manifest.json'
if crop.exists() and json.loads(crop.read_text(encoding='utf-8-sig'))['ready_for_gallery']:
    new+='；6秒全部前景统一裁空白可救小主体：16001R3/16007R4获leader05:02通过，须扫描实际窗口并保72原帧所有前景，不能只按抽样帧裁；裁后239/154px仍标主体偏小·待重取景，不冒充高分辨率重录'
eleventh=stage/'LastWar_第十一批10配置10外观/manifest.json'
if eleventh.exists() and json.loads(eleventh.read_text(encoding='utf-8-sig'))['ready_for_gallery']:
    new+='；V23原Nova链16004/16008/16012/16014获leader06:44批准：原Counter匹配Nova程序集、原APK Apply Shader对象字节不变、原DLC type tree R2包装、原UV/standalone apply逐帧执行，原生无模型清屏64像素校准RGB不重染；10015原根机位种子救空像亦已批，仍跑完整区间像素取景。LZ复用须换本游戏DLL/Shader/类型信息，详见 A主城_20261119/Nova原链复用_LW已批_LZ接管_20261120.md'
twelfth=stage/'LastWar_第十二批8配置8外观_0745/manifest.json'
if twelfth.exists() and json.loads(twelfth.read_text(encoding='utf-8-sig'))['ready_for_gallery']:
    new+='；07:45精确8个已批：16011原尾段7帧稀疏过渡随完整14.433秒保留，不用每帧前景阈值删过渡；16015/16030原Default全部0且原主Timeline自动，保持空绑定及原禁用第二Director，不强播空Default；10019原手动idle10秒/根相对距离200救越边，保手动展示标签和小主体提示。其余准确ID取第十二批8配置8外观_0745/leader验收_0745.json'
null_dirs=[stage/'LastWar原空槽诊断_QQ2_0808/manifest.json',stage/'LastWar原空槽诊断_RR2_0808/manifest.json']
manager=stage/'LastWar_第十三批1配置1外观_0757/manifest.json'
if manager.exists() and json.loads(manager.read_text(encoding='utf-8-sig'))['ready_for_gallery'] and all(p.exists() and json.loads(p.read_text(encoding='utf-8-sig'))['ready_for_gallery'] for p in null_dirs):
    new+='；08:12精确批准10022/16023/16028：10022恢复原SimpleTimelinePlayer自动首条idle11.183秒与原裁切命名动画/原管理器时钟，原Director None不强改Loop；原CharactorV1受光需原URP LightData/OcclusionProbe旗标及真实中性方向光进native cull，V28恢复灰兔粉耳，旧偏黑版不合格。16023原1x1plane空槽、16028原Burst1空槽按源完整保留，原生诊断回执不改写，卡片/详情保「原资源存在空材质槽·按原样展示」；只按精确根/源SHA和0812回执放行，不泛化空槽。详见A主城_20261119/LW_当前剩余问题_模块说明.md'
last=stage/'LastWar_第十四批1配置1外观_0825/manifest.json'
if last.exists() and json.loads(last.read_text(encoding='utf-8-sig'))['ready_for_gallery']:
    new+='；08:24末款16027霓虹高光2点经原帧邻域/实际材质复核为原色而非报错粉，已批；颜色计数只是提示，原像素不涂改，原16秒192帧和原V18 APK/源码冻结绑定，不拿当前宿主补旧作业来源。至此自留122配置115外观全批，转交50不计本窗剩余'
updated=row[:own_start]+new+row[own_end:];result=text[:start]+updated+text[end:]
assert p.read_bytes()==raw,'Shared recipe changed again; reread before retry'
p.write_bytes(result.encode('utf-8'))
assert new in p.read_text(encoding='utf-8');print('Updated only our approval-count segment; other recipe additions retained.')
