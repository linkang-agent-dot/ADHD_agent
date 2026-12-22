from pathlib import Path
s=Path('server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.PayGachaTier.cs').read_text('utf8')
def part(a,b):return s[s.index(a):s.index(b,s.index(a))]
guard=part('payGachaData.poolProgress.TryGetValue','ack.errCode = CollectPayGachaTierChosenCandidates') if 'out var currentProgress' in s else ''
settle=part('internal static ErrorCode SettlePayGachaRerun','private static bool HasPayGachaTierUseTarget') if 'SettlePayGachaRerun' in s else ''
Path(__file__).with_name('Draw.cs').write_text("""using ErrorCode=int;
partial class Test{
void Draw(ActivityPayGachaData payGachaData,DoActivityPayGachaAck ack){
var cfg=new {Consume=30003,GrandGrantRest=true};var req=new {selectedSlot=1,activityId=1};var storageMeta=new StorageMeta();
int costNum=10,pick=0,totalSlotCount=3;bool selectMode=true;
var candidates=Enumerable.Range(1,3).Select(i=>new CActvPayGachaRewardCfg{ID=i,ItemID=i,IsGrand=i==1}).ToList();
int[] candidateSlots={1,2,3};
"""+guard+part('var picked = candidates[pick];','if (picked.IsGrand && cfg.MarqueeID')+'}'+settle+part('private int GrantPayGachaTierReward','private void SendPayGachaTierGrandMarquee')+'}',encoding='utf8')
