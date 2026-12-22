import sys, json
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
import x3_review_rec as rr
D = r'D:\X3SirenStageV2_20261104\final_155101'
OUT = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖皮肤\提亚马特_二期_20261016\普通紫色_高级橙色_20261030\阶段奖改版_20261104\海妖阶段奖改版_真领2400档_挖格跨档_final_155101.mp4'
# raw_claim.mp4 = final_155101/raw.mp4 的 58~104 秒连续片段（同一次连续采集，未拼接）
steps = [
    {'t': 0.0, 'state': '深渊探宝主界面（2399分）', 'note': '30978/本地3080；GM 仅把106031积分造到2399（录前）。', 'verdict': 'ok', 'issue': '', 'shot': 'blank.png'},
    {'t': 2.2, 'state': '真实挖一格', 'note': '挖当前关空格(1铲)：DoDigKeysDigReq → 积分2399→2400，铲3370→3369。', 'verdict': 'warn', 'issue': '', 'shot': 'blank.png'},
    {'t': 15.4, 'state': '2400档可领取', 'note': '回到深渊加冕：2400档按钮由前往变领取，我的排名变为1（已达上榜线）。', 'verdict': 'ok', 'issue': '', 'shot': 'blank.png'},
    {'t': 22.0, 'state': '原生按钮领取', 'note': '点2400档「领取」（本活动一键领取 ReceiveAllBattlePassActivityRewardReq）。', 'verdict': 'warn', 'issue': '', 'shot': 'blank.png'},
    {'t': 26.0, 'state': '收到物品：纪念卡x4', 'note': '服务端Ack errCode=0 subIds=[603107]；纪念卡92由19→23（自动进纪念卡系统，背包不留）。', 'verdict': 'ok', 'issue': '', 'shot': 'blank.png'},
]
print(rr.compose(D + r'\raw_claim.mp4', steps, OUT, title='海妖阶段奖改版｜真实挖格跨过2400＋原生领取',
                 rules=['!5024 b384c1f5 临时叠加；30978/本地3080', 'GM仅造2399；挖格/领取走真实业务', '重登持久化与服务端拒绝重放见另一片']))
json.dump(steps, open(D + r'\claim_steps.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
