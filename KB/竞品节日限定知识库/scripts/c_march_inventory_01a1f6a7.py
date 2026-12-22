"""Read-only C appearance inventory. Does not change shared gallery data."""
import json, hashlib
import csv
from datetime import datetime
from pathlib import Path
from collections import Counter

ROOT = Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
OUT = ROOT / '美术资产/交付暂存/C行军特效_20261120/01a1f6a7'

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    source = ROOT / '美术资产/八款游戏皮肤索引.json'
    data = json.loads(source.read_text(encoding='utf-8-sig'))
    print('TOP', list(data))
    records = data['records']
    for game in sorted({r['game'] for r in records}):
        rows = [r for r in records if r['game'] == game]
        print(game, dict(Counter(r.get('kind') for r in rows)))
    c = [r for r in records if r.get('kind') in ('行军特效', '行军拖尾')]
    (OUT / '既有C配置.json').write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding='utf-8')
    notes={
      'WOS':'skin_type枚举与skin_config：1城/2行军/6迁城；type5三条仍未定类，另集结2条不擅归C。独立C尚未证实。',
      'Last War':'decoration.type4是基地特效13款，type6无人机8款/type9表情6款，均不计C；无独立C正证据。',
      'Last Z':'decoration.type4为行军皮肤18配置；随附拖尾属B详情，不拆成独立C；无独立C正证据。',
      'Dark War':'decoration.type4为行军皮肤35配置；随附粒子不拆为独立C；无独立C正证据。',
      'Last Asylum':'mapskininfo.type3为主城氛围7款，type6无人机；marchskin导出0行，无独立C正证据。',
      'P&S':'itemType133/itemChildType133001~133017共17款；本轮GET原MarchTail.id2~18→tuowei1~17，默认id1为空尾。',
      'Top Force':'SkinConf4000段主城特效4款、5000段迁城2款，不计C；无独立C正证据。',
      'State of Survival':'itemlist.Type区分march_outlook与teleport_outlook；237行军、59迁城，无独立行军尾效正证据。'}
    matrix=[]
    for game in notes:
        rows=[r for r in records if r['game']==game]
        cr=[r for r in c if r['game']==game]
        matrix.append({'game':game,'confirmed_c_count':len(cr),'existence':'配置证实' if cr else '未证实，不能判没有','config_basis':notes[game],
                       'source_local':'默认步兵原帧已在；17拖尾原图集未取到' if cr else '无已绑定独立C原根',
                       'dlc':'17款全部见原Version，正绑定与取源核验中' if cr else '需先证实独立C类型再取源',
                       'kind_counts':dict(Counter(r['kind'] for r in rows)),
                       'source_tables':sorted({r.get('source','') for r in rows if r.get('source')})})
    payload={'at':datetime.now().astimezone().isoformat(),'scope':'八款既有全表及本轮P&S原表核查；0表示未取得正证据，不表示游戏无C类',
             'source_index':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'matrix':matrix,'qualified_c':0}
    (OUT/'八家C类盘点.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# 八家C类行军特效盘点','','目标：找到默认单位移动中可展示的原特效；先交盘点，再做10款。','',
           '| 游戏 | 已证独立C款数 | 配置依据 | 本地原源 / DLC |','|---|---:|---|---|']
    for m in matrix:lines.append(f"| {m['game']} | {m['confirmed_c_count'] if m['confirmed_c_count'] else '未证实'} | {m['config_basis']} | {m['source_local']}；{m['dlc']} |")
    lines+=['','首选P&S：默认双步兵原走路8帧已有，拖尾12帧、0.1秒/帧及默认挂载偏移已由原Lua核实。',
            '样本目标为item31106001～31106010（对应MarchTail2～11；其中id8资源tuowei9、id9资源tuowei7、id10资源tuowei8，不按数字顺序猜绑定）。',
            '当前合格C=0，尚未生成/报批GIF。网页未动，未租机，无APK下载/安装。',
            '证据：本目录既有C配置.json与八家C类盘点.json；本轮原表与DLC证据位于E:/CompetitorRender/C_01a1f6a7_20261120/sources。']
    (OUT/'八家C类盘点.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    source_root=Path(r'E:\CompetitorRender\C_01a1f6a7_20261120\sources')
    plan_file=source_root/'pns_tail_dlc_plan.json'
    if plan_file.is_file():
        plans=json.loads(plan_file.read_text(encoding='utf-8'))['plans']
        tails=list(csv.DictReader((source_root/'marchtail.csv').open(encoding='utf-8-sig',newline='')))
        bindings=[]
        for r in c:
            child=r['skin_id'].rsplit('-',1)[-1]
            tail=next(t for t in tails if t['itemChildType']==child)
            plan=next(p for p in plans if p['march_tail_id']==tail['id'])
            item_ids=r['item_ids']
            assert len(item_ids)==1
            bindings.append({'key':r['key'],'name':r['name'],'item_id':item_ids[0],
                'item_child_type':child,'march_tail_id':tail['id'],'worldformation':plan['worldformation'],
                'manifest_filename':plan['manifest_filename'],'source_version_entry':plan['matches'][0],
                'dependencies':plan['dependencies'],'qualified':False,'ready_for_gallery':False,'gif':None,'status':'缺原动态图集字节'})
        assert len(bindings)==17 and len({r['worldformation'] for r in bindings})==17
        first10=sorted(bindings,key=lambda r:int(r['item_id']))[:10]
        assert [r['item_id'] for r in first10]==[str(i) for i in range(31106001,31106011)]
        (OUT/'PNS_17款精确绑定与缺源.json').write_text(json.dumps(bindings,ensure_ascii=False,indent=2),encoding='utf-8')
        pending={'at':datetime.now().astimezone().isoformat(),'game':'P&S','status':'blocked_missing_original_atlas',
            'ready_for_gallery':False,'qualified_count':0,'records':first10,'source_manifest':str(plan_file),
            'default_unit':'原MarchModel.id1，原双步兵默认编队，原8帧walk_2',
            'render_contract':{'tail_frames':12,'frame_time_seconds':0.1,'unit_frames':8,'combined_cycle_seconds':2.4,
                'default_tail_position_dir2':[-0.66,0,0],'source':'WorldMapLineItem原CreateMarchTail/SetDefaultMarchTailPosByModelType，ArmySprite原frameTime'},
            'note':'待源清单，不是报审媒体；原Lua语义/图集pivot及序列完整性须取到原bundle后复核，完整主体移动中展示才合格。'}
        (OUT/'首批10_待源_manifest.json').write_text(json.dumps(pending,ensure_ascii=False,indent=2),encoding='utf-8')
        md=['# P&S首批10：待原图集','','当前合格0，以下不是报审成品。','',
            '| 道具ID | 名称 | MarchTail ID | 原worldformation |','|---|---|---|---|']
        md += [f"| {r['item_id']} | {r['name']} | {r['march_tail_id']} | {r['worldformation']} |" for r in first10]
        md += ['','完整GUID_abHash文件名、MD5、Version条目见首批10_待源_manifest.json。原图集补齐并MD5匹配后，才开始渲染与接触表。']
        (OUT/'首批10_待源清单.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
        print('BINDINGS_VERIFIED',len(bindings),'FIRST10',','.join(r['item_id'] for r in first10),'QUALIFIED',0)
    print('OUT', OUT)

if __name__ == '__main__':
    main()
