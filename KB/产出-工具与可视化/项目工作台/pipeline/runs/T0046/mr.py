from helper import *
sys.path.insert(0,str(p.parents[1]/'方法论/tools'))
import gitlab_mr as gl,datetime as dt,concurrent.futures as cf
base=gl.API+'/projects/2859/merge_requests'
get=lambda s:gl._req('GET',base+s)
mr=get('/7930')
print(mr['state'],mr['sha'],mr['source_branch'],mr['web_url'],(mr.get('head_pipeline') or {}).get('web_url'),flush=True)

assert mr['sha']==g('rev-parse','HEAD') and mr['target_branch']=='master' and mr['draft'] and g('rev-parse','HEAD~2').startswith('3a84b8cf907')
note="""### C040 T0046 追加返工（仅客户端 DLC）
- I8 动态 PageBack 使用普通 Button，系统返回只扫描 ButtonScale。纪念册沉浸页优先走自身返回栈，覆盖未拥有预览、详情、开盒结果、分享。请求尚未完成时不跳走。
- I5 血条按剩余血量标注 25% / 50% / 75%，不改锚点、奖励顺序或伤害阈值。demo 用剩余血量填充，无数字刻度。
- 页签未改。10072427 由 112530 嵌入 10072425，独立入口隐藏。A11 已露出 10072426。
- 本地 GameMainLogic.csproj 编译退出 0，1016 警告 0 错误。抽取返回与标签源码做离线测试，Unity 对象用替身，失败数 6 → 0。共享 Unity 被占用，未取得改后截图。需 16:9、20:9 复核系统返回后页签可点、血条、横滑进集市及累充首行每日豪礼。未回归不销项。
"""
if not any('C040 T0046 追加返工' in i['body'] for i in get('/7930/notes?per_page=30')):
 print(gl._req('POST',base+'/7930/notes',{'body':note})['id'])
