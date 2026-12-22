import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const root = path.dirname(fileURLToPath(import.meta.url));
const d = JSON.parse(await fs.readFile(path.join(root, 'player_analysis.json'), 'utf8'));
const out = path.join(root, 'outputs', 'anniversary_marble_20261030');
await fs.mkdir(out, { recursive: true });
const wb = Workbook.create();
const summary = wb.worksheets.add('汇总');
const detail = wb.worksheets.add('玩家明细');
const sources = wb.worksheets.add('口径与来源');
const headers = ['期次','服号','玩家ID','期内总付费\nUSD','弹珠直购付费\nUSD','星光BP付费\nUSD','普通弹珠\n消耗','超级弹珠\n消耗','普通兑换币\n获取','高级兑换券\n获取','实际BI\n榜分','按消耗\n重算榜分','当前门槛\n达标','普通币\n落槽产出','普通币\n幸运环产出','普通币\n其他获取','高级券\n福利关产出','高级券\n其他获取','每普通珠\n机台产币','普通弹珠\n获取','榜分差额\nBI减重算','含弹珠皮肤包\n付费USD','已结算\n普通弹珠','已结算\n超级弹珠','观察到的\n服号'];
const matrix = d.players.map(r => [r.period,r.server_id,r.user_id,r.total_usd,r.direct_usd,r.bp_usd,r.normal_used,r.super_used,r.coin_received,r.advanced_received,r.rank_score,null,null,r.coin_slot,r.coin_ring,r.coin_other,r.advanced_machine,r.advanced_other,null,r.normal_received,null,r.skin_with_marble_usd,r.settled_normal_marble,r.settled_super_marble,r.observed_servers.join('/')]);
const n = matrix.length, last = n + 1;
detail.getRange('A1:Y1').values = [headers];
detail.getRange(`A2:Y${last}`).values = matrix;
for (const [col, formula] of [
  ['L', "=(G2+H2)*'汇总'!$B$5"],
  ['M', "=IF(K2>='汇总'!$B$4,\"达标\",\"未达标\")"],
  ['S', '=IF(G2=0,"n.a.",(N2+O2)/G2)'],
  ['U', '=K2-L2'],
]) {
  detail.getRange(`${col}2`).formulas = [[formula]];
  detail.getRange(`${col}2:${col}${last}`).fillDown();
}
detail.tables.add(`A1:Y${last}`, true, 'PlayerMarbleData');
detail.freezePanes.freezeRows(1);
detail.freezePanes.freezeColumns(3);
detail.getRange(`A1:Y${last}`).format.font = { name: 'Arial', size: 10 };
detail.getRange(`A1:Y${last}`).format.rowHeight = 20;
detail.getRange(`A1:Y${last}`).format.verticalAlignment = 'center';
detail.getRange(`A1:Y${last}`).format.columnWidth = 16;
detail.getRange(`A1:C${last}`).setNumberFormat('@');
detail.getRange(`D2:F${last}`).setNumberFormat('"$"#,##0.00');
detail.getRange(`G2:L${last}`).setNumberFormat('#,##0');
detail.getRange(`N2:R${last}`).setNumberFormat('#,##0');
detail.getRange(`S2:S${last}`).setNumberFormat('0.0');
detail.getRange(`T2:U${last}`).setNumberFormat('#,##0');
detail.getRange(`V2:V${last}`).setNumberFormat('"$"#,##0.00');
detail.getRange(`W2:X${last}`).setNumberFormat('#,##0');
detail.getRange(`C1:C${last}`).format.columnWidth = 18;
detail.getRange(`Y1:Y${last}`).format.columnWidth = 20;
detail.getRange('A1:Y1').format = { fill: '#253B53', font: { name: 'Arial', size: 10, bold: true, color: '#FFFFFF' }, wrapText: true, rowHeight: 42, horizontalAlignment: 'center', verticalAlignment: 'center' };
detail.getRange(`U2:U${last}`).conditionalFormats.add('cellIs', { operator:'notEqual', formula:0, format:{ fill:'#FCE8E6',font:{color:'#A32626',bold:true} } });
detail.showGridLines = false;

summary.showGridLines = false;
summary.tabColor = '#253B53';
summary.getRange('A1:L24').format.font = { name:'Arial', size:10 };
summary.getRange('A1:L24').format.rowHeight = 23;
summary.getRange('A1:L24').format.columnWidth = 16;
summary.getRange('A2').values = [['周年弹珠付费、消耗与兑换币']];
summary.getRange('A2').format.font = { name:'Arial', size:16, bold:true, color:'#253B53' };
summary.getRange('A4:B6').values = [['当前上榜门槛（分）',250000],['每颗弹珠分值',200],['对应计分弹珠数',null]];
summary.getRange('A4:A6').format.columnWidth = 23;
summary.getRange('B4').format.fill = '#FFF2CC';
summary.getRange('B4').dataValidation = { rule:{type:'whole',operator:'greaterThanOrEqual',formula1:0} };
summary.getRange('B4:B6').setNumberFormat('#,##0');
summary.getRange('B6').formulas = [['=ROUNDUP(B4/B5,0)']];
summary.getRange('D4').values = [['B4可改门槛；普通弹珠和超级弹珠都计分。']];
summary.getRange('D5').values = [['当前万圣榜2032；资格门槛与前100名竞争是两件事。']];
summary.getRange('A9:L9').values = [['期次','参与人数','普通弹珠消耗','超级弹珠消耗','普通币获取','高级券获取','期内总付费USD','弹珠直购USD','星光BP付费USD','当前门槛达标人','达标零付费人','第100高BI分']];
summary.getRange('A9:L9').format = { fill:'#253B53',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:39,horizontalAlignment:'center' };
const periods = Object.values(d.summary);
periods.forEach((p,i)=> {
  const row = i+10;
  summary.getRange(`A${row}`).values = [[p.label]];
  const f = col => `'玩家明细'!$${col}$2:$${col}$${last}`;
  summary.getRange(`B${row}`).formulas = [[`=COUNTIFS(${f('A')},A${row})`]];
  [['C','G'],['D','H'],['E','I'],['F','J'],['G','D'],['H','E'],['I','F']].forEach(([target,source])=> {
    summary.getRange(`${target}${row}`).formulas = [[`=SUMIFS(${f(source)},${f('A')},A${row})`]];
  });
  summary.getRange(`J${row}`).formulas = [[`=COUNTIFS(${f('A')},A${row},${f('K')},">="&$B$4)`]];
  summary.getRange(`K${row}`).formulas = [[`=COUNTIFS(${f('A')},A${row},${f('K')},">="&$B$4,${f('D')},0)`]];
  summary.getRange(`L${row}`).values = [[p.rank_100_score_estimate]];
});
summary.getRange('B10:F11').setNumberFormat('#,##0');
summary.getRange('G10:I11').setNumberFormat('"$"#,##0.00');
summary.getRange('J10:L11').setNumberFormat('#,##0');
summary.getRange('A14').values = [['9月主批：09-14 08:00至09-21 08:00；10月补开：10-02 08:00至10-09 08:00，均为北京时间。']];
summary.getRange('A15').values = [['玩家明细可筛选“当前门槛达标”。实际BI榜分与资产扣费重算值独立保留。']];
summary.getRange('A16').values = [['9月主批有2名低分玩家存在榜分差额，已用红色标记；不影响25万分达标人数。']];
summary.getRange('A17').values = [['第100高BI分只作历史分布参考，不代表已核实的结算名次。']];

sources.showGridLines = false;
sources.getRange('A1:E28').format.font = {name:'Arial',size:10};
sources.getRange('A1:E28').format.rowHeight = 24;
sources.getRange('A1:A28').format.columnWidth = 24;
sources.getRange('B1:B28').format.columnWidth = 30;
sources.getRange('C1:C28').format.columnWidth = 24;
sources.getRange('D1:E28').format.columnWidth = 26;
sources.getRange('A2').values = [['口径与来源']];
sources.getRange('A2').format.font = {name:'Arial',size:16,bold:true,color:'#253B53'};
const meta = Object.entries(d.periods).map(([id,p])=>[p.label,id,p.start,p.end_exclusive,p.servers]);
sources.getRange('A4:E6').values = [['期次','活动实例ID','开始（北京）','结束上界（不含）','服数'],...meta];
sources.getRange('B5:B6').setNumberFormat('@');
sources.getRange('A4:E4').format={fill:'#253B53',font:{name:'Arial',size:10,color:'#FFFFFF',bold:true},rowHeight:32};
const notes = [
 ['实际参与口径','活动实例内有计分或结算BI；按活动实例+玩家ID归一，合服不重复计算。'],
 ['付费口径','活动窗口内pay_status=1且actual_charge>0的订单，金额取pay_price（美元标价）。'],
 ['排除项','沿用周年复盘已识别测试账号2105947；零实收订单不计付费。'],
 ['弹珠直购','弹珠链式礼包、弹珠锚点、周年W2弹珠每日礼包；不把星光BP计入直购。'],
 ['弹珠直购SKU',d.direct_packs.join(', ')],
 ['星光BP SKU',d.bp_packs.join(', ')],
 ['附带弹珠皮肤礼包','19242海盗船长赛米拉。单独列出付费，不混入弹珠直购。'],
 ['消耗口径','资产Item_1214/1217，change_type=2且reason_id=actv_marble，排除活动结束回收。'],
 ['兑换币获取','普通币1215与高级券1218分别累计增加量；保留落槽、幸运环和其他来源。不是余额。'],
 ['已结算弹珠','BI activity_type=17，普通关与福利关分别求consumeNum；不替代开局实际扣费。'],
 ['计分口径','普通弹珠与超级弹珠合计消耗×200；以activity_type=3的最大activity_score交叉核对。'],
 ['当前万圣规则','101042→ActvMarble8511→Rank2032，RankCondition=250000，MaxRankSize=100。'],
 ['历史周年规则','101030→ActvMarble8501→Rank2008，RankCondition=1800。当前门槛是回算情景。'],
 ['数据来源','Datain TRINO_HF：v1090.ods_user_order / ods_user_asset / ods_user_activity。'],
 ['最新master代码','https://git.tap4fun.com/x3/x3-project/-/blob/40d887b38803cfdd94d2f68ce80680fa17f8ed80/server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Marble.cs'],
 ['核对日期','2026-10-30；历史原始SQL和结果已随分析归档。'],
];
notes.forEach(([a,b],i)=> {sources.getRange(`A${i+9}:B${i+9}`).values=[[a,b]];});
sources.getRange('B9:B24').format.columnWidth=110;
sources.getRange('B9:B24').format.wrapText=true;
sources.getRange('A13:B14').format.rowHeight=48;
sources.getRange('A23:B23').format.rowHeight=60;

// Prove the editable gate changes calculations, then restore the delivered value.
const expected100 = periods.map(p=>d.players.filter(r=>r.period===p.label && r.rank_score>=100000).length);
summary.getRange('B4').values=[[100000]];
wb.recalculate();
const actual100=summary.getRange('J10:J11').values.map(r=>r[0]);
if(JSON.stringify(expected100)!==JSON.stringify(actual100))throw new Error('Threshold recalculation mismatch: '+JSON.stringify(actual100));
summary.getRange('B4').values=[[250000]];
wb.recalculate();
const actual250=summary.getRange('J10:J11').values.map(r=>r[0]);
if(JSON.stringify(actual250)!==JSON.stringify(periods.map(p=>p.qualified_at_250000)))throw new Error('Final count mismatch');
console.log((await wb.inspect({kind:'table',range:'汇总!A9:L11',include:'values,formulas',tableMaxRows:3,tableMaxCols:12})).ndjson);
const errors = await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},summary:'Final formula error scan'});
console.log(errors.ndjson);
for (const [sheetName,range,file] of [['汇总','A1:L17','summary.png'],['玩家明细','A1:M9','players_primary.png'],['玩家明细','N1:Y9','players_sources.png'],['口径与来源','A1:E24','sources.png']]) {
  const preview=await wb.render({sheetName,range,scale:1,format:'png'});
  await fs.writeFile(path.join(out,file),new Uint8Array(await preview.arrayBuffer()));
}
const file=await SpreadsheetFile.exportXlsx(wb);
await file.save(path.join(out,'周年弹珠_玩家付费消耗与兑换币.xlsx'));
await fs.writeFile(path.join(out,'verification.json'),JSON.stringify({rows:n,threshold250000:actual250,threshold100000:actual100,verified_dynamic_threshold:true},null,2));
console.log('EXPORTED '+path.join(out,'周年弹珠_玩家付费消耗与兑换币.xlsx'));
