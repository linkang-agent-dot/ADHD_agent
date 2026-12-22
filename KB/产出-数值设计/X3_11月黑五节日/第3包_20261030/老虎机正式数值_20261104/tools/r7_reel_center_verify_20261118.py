# -*- coding: utf-8 -*-
"""转轴停位居中验证（run7 叠加后）：开 103791 → 连锁领免费/买一档备币 → 转 4 次，每次停稳后原尺寸截图 + 读 Reel/箭头世界坐标。"""
import json, re, sys, time
from pathlib import Path
sys.path.insert(0, r'D:\x3slot_overlay\run6\rec')
import run6_drive as d  # noqa: E402

OUT = Path(r'D:\x3slot_overlay\run7\verify'); (OUT / 'shots').mkdir(parents=True, exist_ok=True)
d.SH = OUT / 'shots'
S, rf, count, texts = d.S, d.rf, d.count, d.texts
GEO = r'''
var s="";
foreach(var t in UnityEngine.Object.FindObjectsOfType<UnityEngine.RectTransform>()){
  var p=PathOf(t); if(!p.Contains("UISlotMachine [")) continue;
  if(!(p.EndsWith("SlotPanel/Reel1")||p.EndsWith("SlotPanel/MachineShell"))) continue;
  var c=new UnityEngine.Vector3[4]; t.GetWorldCorners(c);
  var cam=t.GetComponentInParent<UnityEngine.Canvas>().worldCamera;
  var a=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,c[0]); var b=UnityEngine.RectTransformUtility.WorldToScreenPoint(cam,c[2]);
  s+=t.name+" y0="+a.y.ToString("F1")+" y1="+b.y.ToString("F1")+" anch="+t.anchoredPosition.y;
  var m=t.GetComponent<UnityEngine.UI.RectMask2D>(); if(m!=null) s+=" pad="+m.padding;
  s+="\n";
}
return s;
'''


def main():
    S('GM("GMAddServerActivityByCfgId 103791 1440"); return "ok";'); time.sleep(5)
    d.slot_page()
    S('return Click("Top/UIBtnGift");'); time.sleep(3)
    S(rf('free.cs.txt')); time.sleep(3); S(rf('closerecv.cs.txt')); time.sleep(2)
    pr = (re.findall(r'\$\d+\.\d\d', texts('UIChainPack', 80) or '') or ['$4.99'])[0]
    S(rf('buy_price.cs.txt', W='UIChainPack', P=pr)); time.sleep(4); S(rf('closerecv.cs.txt')); time.sleep(2)
    print('coins', count())
    d.slot_page()
    res = {'geo': S(GEO), 'spins': []}
    print(res['geo'])
    for i in range(1, 5):
        S(rf('spin.cs.txt')); time.sleep(8)
        S(rf('closerecv.cs.txt')); time.sleep(2)
        p = d.shot('stop_%d' % i)
        res['spins'].append({'i': i, 'shot': p, 'coins': count()})
        print(i, p)
    json.dump(res, open(OUT / 'verify.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
