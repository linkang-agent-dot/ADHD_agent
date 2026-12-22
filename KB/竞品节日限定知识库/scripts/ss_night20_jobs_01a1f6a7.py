"""Reuse the verified own submission/verification/cleanup protocol with isolated SS identity."""
from pathlib import Path
p=Path(__file__).with_name('lw_light_jobs_01a1f6a7.py');s=p.read_text(encoding='utf-8')
changes={
"E:/CompetitorRender/LWLight_01a1f6a7_20261120":"E:/CompetitorRender/SS_01a1f6a7_20261120",
"Codex01a1f6a7 / LW角色光照样本":"Codex01a1f6a7 / SS让渡Night20",
"仅原LW三款V28光照对照，私有工具包，不安装游戏、不登录、不抢job/镜像；用后卸工具归还":"SS让渡20原资源Visibility受限宿主原生验证；不装游戏、不登录、不抢job/镜像；未恢复分支失败即停，卸本窗工具归还",
"choices=['16166','16216','16054']":"choices=['probe','001','002']",
"source=E/'native_inputs'/sid":"source=E/'原生输入'/('ss_visibility_'+sid)",
"LwCityOriginal.apk":"SsOriginalCapture.apk",
"lw-light-01a1f6a7-":"ss-night20-01a1f6a7-",
"fetch=E/'native_results'/job":"fetch=E/'原生作业'/job",
"com.tap4fun.lwlight01a1f6a7":"com.tap4fun.ssvisibility01a1f6a7"
}
for old,new in changes.items():
    assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
