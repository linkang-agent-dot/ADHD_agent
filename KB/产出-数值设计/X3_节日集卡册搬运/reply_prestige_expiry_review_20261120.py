"""Post the explicitly requested expiry-review evidence to !5948 and verify the saved note."""
from pathlib import Path
import os,sys,json,subprocess,hashlib,winreg
from datetime import datetime
root=Path(__file__).parent/'续册开发_20261120/定案_1345'
w=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
head=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()
assert head=='9453421d6875ab745b6e907c66df11cf15b10a39'
base='https://git.tap4fun.com/x3/x3-project/-/blob/'+head+'/'
def link(label,rel,line):return '['+label+']('+base+rel+'#L'+str(line)+')'
testlog=Path(r'D:\X3Export\cardbook-prestige-20261120\expiry-review-1433.log')
log=testlog.read_text(encoding='utf-8')
assert '通过:     2' in log and '失败:     0' in log
body='''复核结论：此条为误报。将服务端持久化字段与客户端显示字段的相反含义混淆了；当前源 commit `'''+head+'''` 没有“过期后重领首轮整册奖”的路径。

1. '''+link('ShopCardGalleryMeta.IsBookRewarded（290～292行）','server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.cs',290)+''' 直接返回 `Data.cardBooks[bookId].canReward`。该持久化字段 **true=已经领取**，不是可以领取；同文件298～307行的 `SetBookRewarded` 在正常领奖后也写true。
2. '''+link('CardBookPrestigeState.TryExpireRound（39～53行）','client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs',39)+''' 的44行把它恢复为true，是保留“进入续轮之前首轮整册奖已领”的防重事实。随后删轮次会回到R1，因此不能把已领标记留成false；这里没有发奖调用。
3. '''+link('ShopCardGalleryMeta.CanGetCardBookReward（259～261行）','server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Msg.cs',259)+''' 遇到 `IsBookRewarded(bookId)==true` 就返回 `ErrCodeCardBookRewardGot`，`OnGetCardBookRewardReq`127～134行遇错误直接返回，不会执行 `DoGetCardBookReward`。因此过期后即使卡仍齐全，再请求首轮奖也会被拒绝。
4. '''+link('GetDataForClient（78～94行）','server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.cs',78)+''' 才把客户端副本写为 `canReward = !kv.Value.canReward`；持久化true对应客户端false。不能用客户端“true=可领”的语义判断服务端存档赋值。

新鲜验证：本轮定向重跑 `EndClearsRoundRecordsWithoutReopeningFirstRewards`（'''+link('测试216行','server/Tests/GameServer/CardBookPrestigeTest.cs',216)+'''）和 `EndDoesNotChangeFirstRoundPlayers`（234行），2/2通过、exit0。前者覆盖R1已领→主动进R2但R2未领→过期：轮次/期限记录清除，整册已领标记仍true，页奖Counter仍1，首得/BP记录不变；重复清理无效果。测试是状态层自动化证据，不冒称真实时钟到期的实机流程已验。

无需修改为false；那样反而会开放首轮重复领奖。本条仅回复证据，无源码改动，默认开关仍0。
'''
(root/'AI过期重复领奖_误报回复.md').write_text(body,encoding='utf-8')
if not os.environ.get('GITLAB_TAP4FUN_TOKEN'):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:os.environ['GITLAB_TAP4FUN_TOKEN']=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import gitlab_mr
url=gitlab_mr.API+'/projects/2859/merge_requests/5948'
mr=gitlab_mr._req('GET',url);assert mr['sha']==head
notes=gitlab_mr._req('GET',url+'/notes?per_page=100&sort=desc')
assert isinstance(notes,list)
match=[n for n in notes if n.get('body','').strip()==body.strip()]
if match:note=match[0]
else:note=gitlab_mr._req('POST',url+'/notes',{'body':body})
saved=gitlab_mr._req('GET',url+'/notes/'+str(note['id']))
assert saved['body'].strip()==body.strip()
result={'at':datetime.now().isoformat(),'head':head,'classification':'false_positive_server_claimed_flag_vs_client_can_claim','note_id':note['id'],
 'url':mr['web_url']+'#note_'+str(note['id']),'readback_exact':saved['body']==body,'readback_text_equal_after_outer_whitespace_normalization':True,'tests_passed':2,'test_exit':0,'test_log':str(testlog),
 'test_log_sha256':hashlib.sha256(testlog.read_bytes()).hexdigest(),'source_changes':False}
(root/'AI过期重复领奖_回复回执.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
