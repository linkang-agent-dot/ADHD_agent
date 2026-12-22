from helper import *
sys.path.insert(0,str(p.parents[1]/'方法论/tools'))
import winreg
key='GITLAB_TAP4FUN_TOKEN'
if not os.getenv(key):os.environ[key]=winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment'),key)[0]
import gitlab_mr as gl,datetime as dt,concurrent.futures as cf
base=gl.API+'/projects/2859/merge_requests'
get=lambda s:gl._req('GET',base+s)
mr=get('/7930')
print(mr['state'],mr['sha'],mr['source_branch'],mr['web_url'],(mr.get('head_pipeline') or {}).get('web_url'),flush=True)


root=base.split('/merge_requests')[0]
now=dt.datetime.now(dt.timezone.utc)
assert mr['sha'].startswith('61378cf6c16') and mr['draft'] and mr['state']=='opened' and mr['target_branch']=='master'
cf='fix/C040-T0050-config'
parent=mr['source_branch']
desc="""C040 T0050，T0044 P2–P4。配套 !7930，先审本单 → 合到 !7930 分支 → 再审合 !7930 到 master。不要单独发包。
- 仅 ActvOnline:1069 补 101109 和合服屏蔽 1，去掉限定，Text:66743 同步 16 语。保持 10024/999 和 master 原奖池。
- 本地 TABLE_EXPORT_SERIAL=1 python ExportTable.py 退出 0，597 proto、16 语、MD5，ERROR 0。需配置导出、服务端同步、客户端 DLC。
- 回收价未改。30003→2026510 每枚 10 钻有方案，例外批准及实存待确认，合入前请核实。"""
matches=get('?state=opened&source_branch=fix%2FC040-T0050-config')
config=matches[0] if matches else gl._req('POST',base,{'source_branch':cf,'target_branch':parent,'title':'Draft: X3NEW-C040 典藏返场 106903 补邮件、合服屏蔽与16语文案（配套 !7930）','description':desc,'remove_source_branch':False})
iid=config['iid']
print(iid,config['web_url'],flush=True)
note=f"""### T0050 典藏返场扣发与重试（61378cf6c16）
- 自选转盘主奖和补发预检后整批入库，requireItemGrantSuccess=true，业务拒绝返还原币且不计消费，成功后才占格、计数、回显。参考 df 45070e5c200，未带 2705、扩池或 UI 修改。
- 自选转盘没有点门操作，DLC 在 selectedSlot 传池累计下一抽序号，重复或旧值拒绝并同步。旧 DLC 传 0 会被拒绝，先更新 beta DLC 并重登，再同步 GameServer.Hotfix，配套配置 !{iid} 先合入本分支。禁止只切服务端。普通点门模式不变。
- 双端 dotnet build 退出 0（客户端 1016、服务端 331 警告），抽取结算源码 + 仓库替身，主奖及两处补发拒绝、跨轮重放 4 组失败 → 0。实服邮件、掉线重试、到账及新旧客户端交接待验证。未覆盖进程异常或部分写入后抛异常。
- 单价例外与实存待核，未合入、未进包。"""
if not any('T0050 典藏返场扣发' in j['body'] for j in get('/7930/notes?per_page=30')):print('note',gl._req('POST',base+'/7930/notes',{'body':note})['id'])
for n in [7930,iid,7929]:
 j=get('/'+str(n));print(n,j['state'],j['draft'],j['target_branch'],j['sha'],(j.get('head_pipeline') or {}).get('web_url'),(j.get('head_pipeline') or {}).get('status'))
