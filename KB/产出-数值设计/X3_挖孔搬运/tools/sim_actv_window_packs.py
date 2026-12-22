# -*- coding: utf-8 -*-
"""模拟「活动窗内礼包」(PackType=30) 的客户端收集结果——排查「礼包配了但看不到」。

复刻 client/Assets/Scripts/UI/Actv/UIHeroExchangePack.cs 的 IsSameActivityFamily +
CollectActvWindowPackIDs：给定 ActvOnline.ID，算出窗里实际会出现哪些档、以及哪些档被排除和为什么。

用法：
    先把 Pack__Pack.tsv / ActvOnline__ActvOnline.tsv 落到 dig/ 目录：
        git show origin/<分支>:tsv/Pack__Pack.tsv > dig/Pack.tsv
        git show origin/<分支>:tsv/ActvOnline__ActvOnline.tsv > dig/ActvOnline.tsv
    再跑：python sim_actv_window_packs.py 108501

☠ 头号坑：Pack.ContentID 对 PackType=30 存的是 **ActvOnline.ID（6位）**，不是 ActvOnline.ContentID（4位）。
   填成 4 位 → CActvOnline.I() 按主键查不到 → 该档永不显示，且道具「获取途径」(ObtainType=10) 连窗都弹不出。
   详见 memory reference_x3_pack_open_mechanisms.md。
"""
import csv, io, sys

D = 'dig/'
PACK_TYPE_ACTV_WINDOW = 30


def load(n):
    return list(csv.reader(io.open(D + n, encoding='utf-8'), delimiter='\t'))


def hdr(rows, key):
    for i, r in enumerate(rows[:12]):
        if key in r:
            return {n: j for j, n in enumerate(r) if n}, i + 1
    return None, None


def main(target):
    ao = load('ActvOnline.tsv')
    ha, sa = hdr(ao, 'ActvType')
    AO = {r[0].strip(): (r[ha['ActvType']].strip(), r[ha['ContentID']].strip())
          for r in ao[sa:] if r and r[0].strip()}
    if target not in AO:
        print('!! ActvOnline 里没有 ID=%s' % target)
        return
    print('目标活动 %s -> ActvType=%s ActvOnline.ContentID=%s' % ((target,) + AO[target]))

    def same_family(pack_content_id, activity_cfg_id):
        """复刻 UIHeroExchangePack.IsSameActivityFamily"""
        if pack_content_id == activity_cfg_id:
            return True, '直接相等'
        p = AO.get(pack_content_id)
        if not p:
            return False, 'ActvOnline 查无 ID=%s（多半把 ActvOnline.ContentID 当 ID 填了）' % pack_content_id
        c = AO[activity_cfg_id]
        if p == c:
            return True, '同族（同 ActvType + 同 ActvOnline.ContentID）'
        return False, '非同族'

    pk = load('Pack.tsv')
    h, s = hdr(pk, 'PackType')
    hit, miss = [], []
    for r in pk[s:]:
        if len(r) <= h['PackType'] or r[h['PackType']].strip() != str(PACK_TYPE_ACTV_WINDOW):
            continue
        pid, cid = r[0].strip(), r[h['ContentID']].strip()
        name = r[h['Name']] if 'Name' in h and len(r) > h['Name'] else ''
        note = r[1][:34] if len(r) > 1 else ''
        ok, why = same_family(cid, target)
        pr = int(r[h['Priority']] or 0) if len(r) > h['Priority'] else 0
        (hit if ok else miss).append((pr, pid, cid, name, note, why))

    hit.sort(key=lambda x: (-x[0], x[1]))   # Priority 降序，同 Priority 按 ID 升序
    print('\n=== 窗内会显示（%d 档）===' % len(hit))
    for pr, pid, cid, name, note, why in hit:
        print('  ✅ Pack %s | ContentID=%s | Priority=%s | %s %s (%s)' % (pid, cid, pr, name, note, why))

    print('\n=== ContentID 位数异常的 PackType=30 行（4 位 = 几乎必错）===')
    for pr, pid, cid, name, note, why in miss:
        if cid.isdigit() and len(cid) < 6:
            print('  ❌ Pack %s | ContentID=%s | %s %s → %s' % (pid, cid, name, note, why))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '108501')
