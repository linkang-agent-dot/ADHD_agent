# 报告截图：领券页 / 规则弹窗 / 专区三分类 / 原入口引导弹窗
import sys, time
from pathlib import Path
sys.path.insert(0, r'D:\X3Coupon3740_Claude_20261110')
import drv
OUT = Path(r'D:\X3Coupon3740_Claude_20261110\shots3')
def shot(name, wait=3):
    p = OUT / ('R_%s.png' % name)
    drv.ex('UnityEngine.ScreenCapture.CaptureScreenshot(@"%s");return "";' % str(p)); time.sleep(wait); print(p)
WINS = 'var s="";foreach(var w in UnityEngine.Object.FindObjectsOfType<UnityEngine.Canvas>()) if(!w.isRootCanvas && w.gameObject.activeInHierarchy && w.name.StartsWith("UI")) s+=w.name.Split(\' \')[0]+",";return s;'
drv.ex('foreach(var n in new[]{"UIItemObtain","UIRecharge","UIActvMainPanel","UIGiftCouponGuide"})CloseW(n);return "";'); time.sleep(1.5)
drv.ex('return Click("/content/Left_list/Entrance/GroupActivity_3740/Root");'); time.sleep(5)
drv.ex('return Click("/Panel/TitleList/View/Content/103740");'); time.sleep(4)
shot('tasks')
before = drv.ex(WINS)
drv.ex('UI.UIHelper.ShowActivityRuleInfo(103740);return "";'); time.sleep(6)
shot('rule')
after = drv.ex(WINS); print('wins', before, '->', after)
for n in set(after.split(',')) - set(before.split(',')):
    if n: drv.ex('CloseW("%s");return "";' % n)
time.sleep(2)
drv.ex('return Click("/Panel/TitleList/View/Content/103741");'); time.sleep(4)
shot('shop1')
for c in (2, 3):
    drv.ex('return Click("/Root/Animation/Categories/Tab%d");' % c); time.sleep(3)
    shot('shop%d' % c)
drv.ex('WndMgr.Show<UI.UIGiftCouponGuide>(new UI.UIGiftCouponGuideData{OriginalPackId=11600, BuyOriginal=()=>{}});return "";'); time.sleep(5)
shot('guide')
drv.ex('CloseW("UIGiftCouponGuide");return "";')
