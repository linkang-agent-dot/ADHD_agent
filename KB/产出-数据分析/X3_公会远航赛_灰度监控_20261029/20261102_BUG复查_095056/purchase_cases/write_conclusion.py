import sys
sys.dont_write_bytecode = True
import pathlib, json, datetime as dt
ROOT = pathlib.Path(__file__).resolve().parent
def read(name): return json.loads((ROOT/name).read_text(encoding='utf8'))
def paths(*names): return [str(ROOT/name) for name in names]
master=read('master.json')
cases=[
 {
  'key':'AICS-6ae748e8f46a0266109d208e','jira':'AI-43992','user_id':'2086290','server_id':'2280',
  'phase':'needs_runtime_state','verdict':'UNCONFIRMED',
  'diagnosis':'已证实支付100/200/300钻购买接取次数，未见成功任务领奖；买次数不自动完成任务。实际无法接取/完成的拒绝原因仍未核，不能认定扣费未到账或直接清任务。',
  'confirmed':[
   '玩家原话没有给出任务配置、进度、错误码或截图；日期11/1 18:00–18:29未说明时区。',
   '资产reason=guild_regatta、Item_1002、change_type=2：北京时间11/1 22:09:39.944扣100，22:09:54.335扣200，22:10:01.732扣300。',
   '三笔BuyChanceReq与扣费时刻完全对应，每次购买后又对公会任务type2 slot10 quest13发送接取op0；11/1、11/2查询内未见TaskRewardReq。请求不等于成功。',
   '10/30–11/2数仓cfg109401/activity_type20共0条；该玩家activity水位已到11/2 08:55:06、asset至08:57:08。',
   '购买方法扣钻后仅buyTimes++、更新客户端，不修改curTask/任务进度/completed/积分；当前任务非空仍会拒绝接新任务。'
  ],
  'plan':'先只读获取curTask、个人/公会对应槽位、buyTimes/usedTimes和实际TaskOpAck错误码；有效待领奖任务保留并定位领取入口，孤儿槽位才做可复现的源头修复。可另评估购买确认文案明确“增加接取次数，不会直接完成任务”。',
  'next_step':'研发核玩家当前任务状态与接取返回码；若要客服回复，可先说明本次购买用途，并索取任务卡/错误提示，避免承诺已确认BUG、补偿或清槽。',
  'unverified':['实际buyTimes存档/当前curTask/任务进度/服务端拒绝错误码','是否已完成待领取、是否孤儿占位或任务条件未达成','生产部署commit SHA'],
  'evidence':paths('player_quotes.json','assets_2086290.json','tasks_2086290.json','watermark_2086290.json','app_2086290_2026-11-01.json','app_2086290_2026-11-02.json','source_digests.json')
 },
 {
  'key':'AICS-6ae77bd5f46a0266109d55c5','jira':'AI-44016','user_id':'2531305','server_id':'2580',
  'phase':'diagnosed_read_only','verdict':'WAD_PURCHASE_LIMIT',
  'diagnosis':'15次基础接取额度+本期最多6次购买=21；第6次1200钻后已达当前配置上限，客户端主动隐藏＋，与玩家描述及六笔真实扣费一致，不属于购买按钮故障。',
  'confirmed':[
   '9301 BuyChancePrices=100|200|300|500|800|1200；表头明确长度=本期上限，青铜/白银UseTimes=15，黄金16、史诗17、传说18；本玩家领奖BI均为league=1，适用15。非每日购买上限，计数不每日归零。',
   '六笔真实扣费跨10/31–11/2，依次100/200/300/500/800/1200，总3100钻；最后一笔为北京时间11/2 00:55:04.559。',
   'NextBuyPrice在buyTimes>=6返回-1；任务板mBtnBuy.SetActive(price>=0)，所以购买六次后＋隐藏。',
   '10/30–11/2有19条成功任务领奖BI，个人3、公会16；北京时间11/2 01:38:44.109仍领奖成功，晚于玩家称UTC11/1 17:30发现＋消失的时间。',
   '本期接取上限不是已完成任务数量：接受任务会usedTimes++，放弃不退次数；通行证额外+3与六次购买上限分别计算，不能把所有玩家上限都写成21。',
   '跑马灯遮挡和价格/免费次数公平性均确为玩家原话；无截图，遮挡布局及具体资源/层级原因尚未核。'
  ],
  'plan':'购买上限无需按BUG修复；客服说明本期15次基础额度、6次购买价格阶梯及买满后＋消失。免费次数、价格公平性归策划体验评估；跑马灯单列UI反馈，先取得可核实画面再决定修复。',
  'next_step':'面板标记“购买上限符合设计”；跑马灯保持待取证，不承诺21后无限购买或每日重置。若改上限/价格必须作为策划需求另定。',
  'unverified':['跑马灯遮挡截图及UI层级/持续时长/触摸影响','生产部署commit SHA；最新master不等于已上线'],
  'evidence':paths('player_quotes.json','assets_2531305.json','tasks_2531305.json','watermark_2531305.json','source_digests.json','purchase_method_comparison.json')
 }
]
result={'generated_at':dt.datetime.now().astimezone().isoformat(),'mode':'read_only','code_config_production_jira_changes':False,'master':master,'production_ref':'未核；不把master当上线版本。购买方法与10/30基座相同，运行资产/按钮反馈单独交叉验证。','cases':cases}
(ROOT/'conclusion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('conclusion.json',len(cases),'cases')
