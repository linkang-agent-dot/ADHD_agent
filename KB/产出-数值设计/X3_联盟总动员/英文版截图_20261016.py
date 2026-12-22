# -*- coding: utf-8 -*-
"""公会远航赛 外语版全页面截图（10-16 本地化验收）：切语言 → 依次打开主界面/各子页/段位说明/活动说明/通行证购买并截图 → 切回中文。
用法：python 英文版截图_20261016.py [语言=en] [activityId(缺省=当前 109401 实例)]
截图落 D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\实机测试_20261015\\本地化_<语言>\\
前置：Unity Play 已登录 30978，本期 109401 已部署且已撕票。
"""
import importlib.util, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('shots', os.path.join(HERE, '升降段截图_20261016.py'))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
m = S.m
LANG = sys.argv[1] if len(sys.argv) > 1 else 'en'
S.OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\实机测试_20261015\本地化_' + LANG
os.makedirs(S.OUT, exist_ok=True)
aid = int(sys.argv[2]) if len(sys.argv) > 2 else int(re.search(r'id:(\d+)', m.gm(['!gm @%d GMPrintServerActivityByCfgId 109401' % m.OUR_UID])).group(1))
MAIN = 'var w=UI.WndMgr.Get<UI.UIActvGuildRegatta>();'
INV = MAIN + 'w.GetType().GetMethod("%s",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance).Invoke(w,new object[]{null,null});'
PAGES = [
    ('01_主界面', S.CLOSE + 'UI.UIHelper.OpenActivityPanel(%dL);' % aid),
    ('02_任务', INV % 'OnTabTaskTrigger'),
    ('03_奖励_公会', INV % 'OnTabRewardTrigger'),
    ('04_排名', INV % 'OnTabRankTrigger'),
    ('05_船队', INV % 'OnTabFleetTrigger'),
    ('06_功勋', INV % 'OnTabMeritTrigger'),
    ('07_段位说明', INV % 'OnBtnLeagueTrigger'),
    ('08_活动说明', S.CLOSE + 'UI.UIHelper.OpenActivityPanel(%dL);' % aid),
    ('09_通行证购买', 'UI.WndMgr.Show<UI.UIActvGuildRegattaPassShop>(new UI.UIActivityData{ActivityId=%dL,CfgId=109401});' % aid),
]
print('切语言:', S.cs('TFW.Localization.LocalizationMgr.Update("%s");return TFW.Localization.LocalizationMgr.CurrentLanguage;' % LANG))
try:
    for name, code in PAGES:
        if name == '08_活动说明':
            S.shot('_tmp', code, wait=4)      # 先回主界面再点「!」
            code = INV % 'OnBtnHelpTrigger'
        print(name, S.shot(name, code, wait=3.5), flush=True)
        if name == '07_段位说明':
            S.cs('UI.WndMgr.Hide("UIActvGuildRegattaLeague",true);return "x";')
finally:
    print('切回中文:', S.cs('TFW.Localization.LocalizationMgr.Update("cn");return TFW.Localization.LocalizationMgr.CurrentLanguage;'))
