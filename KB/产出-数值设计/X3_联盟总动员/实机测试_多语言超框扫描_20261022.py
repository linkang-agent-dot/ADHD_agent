# -*- coding: utf-8 -*-
"""公会远航赛 多语言超框扫描（10-22 用户：德语一堆超框「根本看不了」⇒ 别等用户一处处报，自己全扫）
每种语言 × 每个远航赛页签：遍历界面上所有激活的 TFWText，判 ①横向超框（单行 preferredWidth > 框宽）②纵向超框（折行后 preferredHeight > 框高）
③被 BestFit / 缩字压到 < 15 号（看不清）；每屏截图到 D 盘供人工复看。
前置：Unity Play 已登录、109401 当期 Racing。用法：python 实机测试_多语言超框扫描_20261022.py <activityId> [de,ru,fr,pl]
产物：D:\\KB_录屏过程稿\\产出-数值设计\\X3_联盟总动员\\多语言超框扫描_20261022\\<lang>_<page>.png + report.tsv
"""
import os
import sys
import time

T = r'C:\ADHD_agent\KB\方法论\tools'
sys.path.insert(0, T)
import x3_actv_shot as s  # noqa: E402

OUT = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\多语言超框扫描_20261022'
BF = 'var bf=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance;'
PAGES = [('Race', 'OnTabRaceTrigger'), ('Task', 'OnTabTaskTrigger'), ('Reward', 'OnTabRewardTrigger'), ('Rank', 'OnTabRankTrigger'),
         ('Fleet', 'OnTabFleetTrigger'), ('Merit', 'OnTabMeritTrigger')]
MIN_FONT = 15

SCAN = ('var sb=new System.Text.StringBuilder();'
        'foreach(var t in UnityEngine.Object.FindObjectsOfType<TFW.UI.TFWText>()){'
        ' if(!t.isActiveAndEnabled||string.IsNullOrEmpty(t.text))continue;'
        ' var p=t.transform;var path=t.name;var hit=false;'
        ' while(p.parent!=null){p=p.parent;path=p.name+"/"+path;if(p.name.StartsWith("UIActvGuildRegatta"))hit=true;}'
        ' if(!hit||path.Contains("Lib/")||path.Contains("Template"))continue;'
        ' var r=t.rectTransform.rect;if(r.width<4)continue;'
        ' var used=t.resizeTextForBestFit&&t.cachedTextGenerator!=null&&t.cachedTextGenerator.fontSizeUsedForBestFit>0?t.cachedTextGenerator.fontSizeUsedForBestFit:t.fontSize;'
        ' var why="";'
        ' if(t.horizontalOverflow==UnityEngine.HorizontalWrapMode.Overflow&&t.preferredWidth>r.width+3)why+="横向超框 ";'
        ' if(t.horizontalOverflow==UnityEngine.HorizontalWrapMode.Wrap&&!t.resizeTextForBestFit&&t.preferredHeight>r.height+3)why+="纵向超框 ";'
        ' if(used<%d)why+="字太小"+used+" ";'
        ' if(why.Length>0)sb.Append(why.Trim()+"\\t"+path.Replace("\\t"," ")+"\\t"+t.text.Replace("\\n"," ").Replace("\\t"," ")+"\\t"+used+"/"+r.width.ToString("0")+"x"+r.height.ToString("0")+"\\n");'
        '}return sb.ToString();' % MIN_FONT)


def cs(code):
    return s.call(code)[0]


def main_tab(method):
    return cs('var w=UI.WndMgr.Get<UI.UIActvGuildRegatta>();if(w==null)return "no main";' + BF +
              'w.GetType().GetMethod("%s",bf).Invoke(w,new object[]{null,null});return "ok";' % method)


def main():
    aid = int(sys.argv[1])
    langs = (sys.argv[2] if len(sys.argv) > 2 else 'de,ru,fr,pl').split(',')
    os.makedirs(OUT, exist_ok=True)
    rows = []
    orig = cs('return TFW.Localization.LocalizationMgr.CurrentLanguage;')
    for lang in langs:
        cs('UI.UIHelper.ChangeLanguageAsync("%s");return "";' % lang)
        time.sleep(3)
        s.close_all()
        time.sleep(1)
        s.open_actv(aid)
        time.sleep(4)
        for page, method in PAGES:
            main_tab(method)
            time.sleep(3)
            s.shot(os.path.join(OUT, '%s_%s.png' % (lang, page)))
            res = cs(SCAN) or ''
            for line in res.strip().split('\n'):
                if line:
                    rows.append('%s\t%s\t%s' % (lang, page, line))
            print(lang, page, len([l for l in res.split('\n') if l]))
        main_tab('OnTabRaceTrigger')
    cs('UI.UIHelper.ChangeLanguageAsync("%s");return "";' % (orig or 'de'))
    with open(os.path.join(OUT, 'report.tsv'), 'w', encoding='utf-8') as f:
        f.write('语言\t页签\t问题\t节点\t文字\t字号/框宽x高\n' + '\n'.join(rows) + '\n')
    print('TOTAL', len(rows), '->', os.path.join(OUT, 'report.tsv'))


if __name__ == '__main__':
    main()
