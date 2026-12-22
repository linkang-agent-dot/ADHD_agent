import subprocess, json, sys, os

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

GWS_CMD = r'C:\Users\linkang\AppData\Roaming\npm\gws.cmd'
SPREADSHEET_ID = '19cGUaviqgBBY5GgYG8OREAMpVrkEe6F5tP9T1vLHHBA'

LOG = open(r'C:\ADHD_agent\_tmp_gantt_write_log.txt', 'w', encoding='utf-8')

def log(msg):
    print(msg)
    LOG.write(msg + '\n')
    LOG.flush()

def gws_call(subcommand, params=None, body=None):
    cmd = [GWS_CMD] + subcommand.split()
    if params:
        cmd += ['--params', json.dumps(params, ensure_ascii=False)]
    if body:
        cmd += ['--json', json.dumps(body, ensure_ascii=False)]
    result = subprocess.run(cmd, capture_output=True)
    stdout = result.stdout.decode('utf-8', errors='replace')
    if not stdout.strip():
        stderr = result.stdout.decode('utf-8', errors='replace')
        log(f"  WARN empty stdout for {subcommand}")
        return {}
    try:
        return json.loads(stdout)
    except Exception as e:
        log(f"  JSON parse error: {e} | stdout={stdout[:100]}")
        return {}

def write_values(sheet_name, values):
    """Write values using the +append helper approach: use values.update via path params"""
    params = {
        'spreadsheetId': SPREADSHEET_ID,
        'range': f"'{sheet_name}'!A1",
        'valueInputOption': 'USER_ENTERED'
    }
    body = {'values': values, 'range': f"'{sheet_name}'!A1", 'majorDimension': 'ROWS'}
    result = gws_call('sheets spreadsheets values update', params=params, body=body)
    updated = result.get('updatedRows', result.get('updatedCells', '?'))
    log(f"  write '{sheet_name}': updatedRows={updated}")
    return result

# ====================== DATA =======================

gantt_sheets = {
    '前期循环-甘特': {
        'rows': [
            ['X2节日-第一期循环（前35天）甘特图'],
            ['策略：不改变X2基本节日循环，新增已验证P2形式，预期新增ARPC +7.8'],
            [],
            ['分类', '付费模块', '开发类型', '负责人', '活动ID', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', '备注'],
            ['累充', '累充', '复用', 'liusiyi', '211201012', 'Y','Y','Y','Y','Y','Y','Y', '全程7周'],
            ['主城GACHA', 'GACHA+累计活动', '复用', 'gongliang->linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程7周'],
            ['', '每日GACHA礼包', '新增★', 'gongliang->linkang', '', '','','Y','Y','Y','Y','Y', '第3周起 | P2-ARPC:0.6'],
            ['行军皮肤', '节日BP', '复用', 'minghao', '', 'Y','Y','Y','Y','Y','Y','Y', '全程7周'],
            ['强消耗活动', '强消耗扭蛋', '复用', 'minghao', '', '','','Y','Y','Y','Y','Y', '第3周起'],
            ['装饰', '大富翁-节日装饰', '新增★', 'gongliang->minghao', '', 'Y','Y','Y','Y','Y','Y','Y', '全程7周 | P2-ARPC:3.2'],
            ['活跃类', '掉落转付费', '新增★', 'linkang', '', 'Y','Y','Y','?','?','?','?', '前3周待确认 | P2-ARPC:0.5'],
            ['', '7日', '复用', 'liusiyi', '211201011', 'Y','Y','Y','Y','Y','Y','Y', '全程7周'],
            ['中小R付费', '周卡', '搬运', 'minghao', '211201010', 'Y','Y','Y','Y','Y','Y','Y', '全程7周'],
            ['礼包付费', '抢购礼包-养成投放', '新增★', 'gongliang->liusiyi', '21127223', '','','▲','','','▲','?', '隔周(W3/W6) | P2-ARPC:3.5'],
            ['节日卡包', '节日卡包', '借用圣诞', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程7周'],
            [],
            ['Y=活跃  空白=未启动  ▲=交替投放  ?=待确认'],
        ]
    },
    '5月占星节-甘特': {
        'rows': [
            ['X2-5月占星节 甘特图'],
            ['策略：在前期循环基础上新增大地图玩法(巨猿)、节日连锁、行军表情、shop等级投放坑'],
            [],
            ['分类', '付费模块', '开发类型', '负责人', 'T级', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', '备注'],
            ['节日付费', '英雄累充', '复用', 'liusiyi', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['抽奖类', 'GACHA复用', '复用', 'gongliang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['', 'GACHA每日礼包', '换皮', 'gongliang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['节日BP', '长BP+集结礼包', '搬运', 'sunminghao', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['强消耗', '强消耗扭蛋机', '复用', 'sunminghao', '', '','','Y','Y','Y','Y','Y', '第3周起'],
            ['进度小游戏', '大富翁-节日装饰', '换皮', 'gongliang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['活跃类', '掉落转付费', '复用', 'linkang', '', 'Y','Y','Y','?','?','?','?', '前3周'],
            ['', '7日', '复用', 'liusiyi', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['大地图玩法', '巨猿 [5月新增]', '搬运', 'liusiyi', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['礼包类', '周卡', '复用', 'minghao', 'D', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['', '抢购礼包', '复用', 'gongliang', 'B', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['', '节日连锁 [5月新增]', '复用', 'gongliang', '', '','','Y','Y','Y','Y','Y', '第3周起'],
            ['行军表情', '行军表情 [5月新增]', '复用', 'liusiyi', 'D', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['节日卡包', '节日卡包系统', '换皮', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['新增投放坑', 'shop类内容等级 [新开发]', '新开发', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '唯一新开发 - 注意工期!'],
            [],
            ['Y=活跃  空白=未启动  ?=待确认'],
        ]
    },
    '6月拓荒节-甘特': {
        'rows': [
            ['X2-6月拓荒节 甘特图'],
            ['策略：①联动礼包强化shop外显 ②付费率宝箱提付费率 ③多条件连锁深化中R | 警告:linkang独揽全部19模块'],
            [],
            ['分类', '付费模块', '开发类型', '负责人', 'T级', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', '备注'],
            ['节日付费', '累充+排行榜+乐透', '新开发', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['抽奖类', '外圈内圈抽奖(周年换皮)', '换皮', 'linkang', 'A', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['', 'GACHA每日礼包', '换皮', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['节日BP', '长BP+集结礼包', '换皮', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['强消耗', '强消耗扭蛋机', '复用', 'linkang', '', '','','Y','Y','Y','Y','Y', '第3周起'],
            ['进度小游戏', '普通大富翁', '换皮', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['活跃类', '掉落转付费', '复用', 'linkang', '', 'Y','Y','Y','?','?','?','?', '前3周'],
            ['', '7日', '复用', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['大地图', '巨猿', '复用', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['礼包类', '周卡', '复用', 'linkang', 'D', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['', '抢购礼包', '复用', 'linkang', 'B', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['', '多条件连锁 [6月新增]', '搬运', 'linkang', 'C', '','','Y','Y','Y','Y','Y', '第3周起'],
            ['行军表情', '行军表情', '复用', 'linkang', 'D', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['联动礼包', '联动礼包-墙纸 [6月新增]', '搬运+开发', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程-shop外显'],
            ['', '联动礼包-墙壁 [6月新增]', '搬运', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程-shop外显'],
            ['', '联动礼包-柜台 [6月新增]', '搬运', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程-shop外显'],
            ['节日卡包', '节日卡包系统', '换皮', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['随机玩法', '付费率宝箱 [6月新增]', '搬运', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['节日挖矿', '节日挖矿 [6月新增]', '搬运', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y', '全程'],
            ['[风险警告]', 'linkang 独揽以上全部19模块，建议至少分出3-4个', '', '', '', '', '', '', '', '', '', '', '高优先级风险'],
            [],
            ['Y=活跃  空白=未启动  ?=待确认'],
        ]
    },
    '7月烟火庆典-甘特': {
        'rows': [
            ['X2-7月烟火庆典 甘特图（10周，上下半分割）'],
            ['策略：①节日拉长至10周 ②上半[主城皮肤W1-5]+下半[行军特效W6-10] ③团购/转盘补小中R ④挖孔小游戏(S)攻大超R'],
            [],
            ['分类', '付费模块', '开发类型', '负责人', 'T级', 'W1', 'W2', 'W3', 'W4', 'W5', 'W6', 'W7', 'W8', 'W9', 'W10', '备注'],
            ['', '←上半[主城皮肤]→', '', '', '', 'Y','Y','Y','Y','Y','', '', '', '', '', ''],
            ['', '←下半[行军特效]→', '', '', '', '', '', '', '', '','Y','Y','Y','Y','Y', ''],
            ['节日付费', '累充+排行榜+乐透', '复用', 'liusiyi', '', 'Y','Y','Y','Y','Y','Y','Y','Y','Y','Y', '全程10周'],
            ['节日BP', '长BP+集结礼包', '换皮', 'sunminghao', '', 'Y','Y','Y','Y','Y','Y','Y','Y','Y','Y', '全程10周'],
            ['强消耗', '强消耗扭蛋机', '复用', 'sunminghao', '', '','','','','','Y','Y','Y','Y','Y', '仅下半[W6-10]'],
            ['进度小游戏', '普通大富翁', '换皮', 'gongliang', '', 'Y','Y','Y','Y','Y','Y','Y','Y','Y','Y', '全程10周'],
            ['活跃类', '掉落转付费', '复用', 'linkang', '', 'Y','Y','Y','Y','Y','?','?','?','?','?', '上半段确认'],
            ['', '7日', '复用', 'liusiyi', '', 'Y','Y','Y','Y','Y','Y','Y','?','?','?', '前7周待补'],
            ['大地图', '巨猿', '复用', 'liusiyi', '', 'Y','Y','Y','Y','Y','Y','Y','Y','Y','Y', '全程10周'],
            ['礼包类', '周卡', '复用', 'sunminghao', 'D', '','','','Y','Y','Y','Y','Y','Y','Y', 'W4起'],
            ['', '抢购礼包', '复用', 'gongliang', 'B', '','','','','Y','','','','','Y', 'W5/W10 隔5周'],
            ['', '团购礼包 [7月新增]', '搬运', 'sunminghao', 'D', 'Y','Y','Y','Y','Y','?','?','?','?','?', '上半段(小中R)'],
            ['', '小额转盘 [7月新增]', '搬运', 'linkang', 'C', '','','','','','Y','Y','Y','Y','Y', '下半段(小中R)'],
            ['行军表情', '行军表情', '复用', 'liusiyi', 'D', 'Y','Y','Y','Y','Y','Y','Y','Y','Y','Y', '全程10周'],
            ['联动礼包', '联动礼包-柜台', '换皮', 'liusiyi', '', 'Y','Y','Y','Y','Y','Y','Y','Y','Y','Y', '全程10周'],
            ['节日卡包', '节日卡包系统', '换皮', 'linkang', '', 'Y','Y','Y','Y','Y','Y','Y','Y','Y','Y', '全程10周'],
            ['随机玩法', '付费率宝箱', '复用', 'linkang', '', 'Y','Y','Y','Y','Y','?','?','?','?','?', '上半段'],
            ['行军特效投放', '挖孔小游戏 [7月新增]', '搬运', 'liusiyi', 'S', '','','','','','Y','Y','Y','Y','Y', '仅下半 | S级! 重点资源保障'],
            ['[亮点]', '挖孔小游戏是全部模块中唯一S级，专攻大R/超R', '', 'S', '', '', '', '', '', '', '', '', '', '', '', ''],
            [],
            ['Y=活跃  空白=未启动  ?=待确认'],
        ]
    }
}

for sheet_name, data in gantt_sheets.items():
    log(f"\nWriting: {sheet_name}")
    result = write_values(sheet_name, data['rows'])

log("\nAll done!")
log(f"URL: https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit")
LOG.close()
