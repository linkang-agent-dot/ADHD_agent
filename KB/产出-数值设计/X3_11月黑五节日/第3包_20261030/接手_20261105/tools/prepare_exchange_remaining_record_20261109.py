from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'tools/record_slot_exchange_20261109.py';s=p.read_text(encoding='utf-8')
s=s.replace('slot_exchange_retry3','slot_exchange_remaining')
start=s.index(" m.mark('五张返场纪念卡'");end=s.index(" m.mark('构造满级测试前置'",start)
s=s[:start]+" m.mark('满级拦截与普通商品回归','未满级真实兑换已单独录制，本段继续验证服务端拦截');time.sleep(3)\n"+s[end:]
s=s.replace("['!gm @32584 GMAddItem 180079 100']","['!gm @32584 GMResetMemorialCardUpgradeTest 79']")
s=s.replace("act('return Logic.G.Player.GetMeta<Logic.MemorialCardMeta>().UpgradeAllMemorialCardLevel().ToString();');time.sleep(3)","time.sleep(3);act('var req=new cspb.UpgradeAllMemorialCardReq();req.memorialCardIds.Add(79);Logic.G.Player.SendGameMsg(req);return \\\"REAL_SINGLE_CARD_UPGRADE_REQUEST\\\";');time.sleep(3)")
# The raw request is the production one-key-upgrade protocol, scoped to this QA card.
s=s.replace('return \\\"REAL_SINGLE_CARD_UPGRADE_REQUEST\\\";', 'return "REAL_SINGLE_CARD_UPGRADE_REQUEST";')
s=s.replace('inner is cspb.ActivityExchangeAck)', '(inner is cspb.ActivityExchangeAck||inner is cspb.UpgradeAllMemorialCardAck))')
s=s.replace("02_兑换与满级拦截_raw.mp4","02b_满级拦截与商品回归_raw.mp4").replace("02_兑换与满级拦截_验收.mp4","02b_满级拦截与商品回归_验收.mp4")
out=R/'tools/record_slot_exchange_remaining_20261109.py';compile(s,str(out),'exec');out.write_text(s,encoding='utf-8');print(out)
