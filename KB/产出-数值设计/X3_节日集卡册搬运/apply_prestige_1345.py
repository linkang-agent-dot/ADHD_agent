"""Apply only approved cells/rows in both isolated worktrees, retaining every unrelated raw TSV line."""
from pathlib import Path
import csv,io,json,subprocess,hashlib
root=Path(__file__).parent
out=root/'续册开发_20261120/定案_1345'
works=[Path(r'D:\X3Worktrees\cardbook-prestige-20261120'),Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')]
def table(p):
    raw=p.read_bytes();txt=raw.decode('utf-8');lines=txt.splitlines(keepends=True)
    parsed=list(csv.reader(io.StringIO(txt),delimiter='\t'))
    return raw,lines,parsed[5],[dict(zip(parsed[5],r)) for r in parsed[6:] if r and r[0]]
def row_write(lines,index,cols):
    end='\r\n' if lines[index].endswith('\r\n') else '\n'
    assert all('\t' not in s and '\n' not in s for s in cols)
    lines[index]='\t'.join(cols)+end
def patch_cells(p,keycol,key,changes):
    raw,lines,h,rows=table(p)
    indexes=[i for i in range(6,len(lines)) if lines[i].split('\t')[h.index(keycol)]==str(key)]
    assert len(indexes)==1,(p,key,indexes)
    i=indexes[0];cols=lines[i].rstrip('\r\n').split('\t')
    for col,value in changes.items():cols[h.index(col)]=str(value)
    row_write(lines,i,cols);p.write_bytes(''.join(lines).encode('utf-8'))
    return hashlib.sha256(raw).hexdigest()

# Allocate a fresh consecutive range, checked against BOTH branches' complete Reward tables.
all_rewards=[table(w/'gdconfig/tsv/Reward__Reward.tsv')[3] for w in works]
used_gids={int(r['RewardID']) for rows in all_rewards for r in rows}
used_ids={int(r['ID']) for rows in all_rewards for r in rows}
gid=826182
while any(i in used_gids for i in range(gid,gid+7)):gid+=7
rowid=98600100
while any(i in used_ids for i in range(rowid,rowid+11)):rowid+=20
groups=table(works[0]/'gdconfig/tsv/CardGallaryGroup__CardGallaryGroup.tsv')[3]
rewards=all_rewards[0]
items={r['ID']:r for r in table(works[0]/'gdconfig/tsv/Item__Item.tsv')[3]}
newrows=[];bindings=[];cursor=rowid
for offset,group_id in enumerate(range(11071017,11071023)):
    group=next(g for g in groups if g['Id']==str(group_id))
    original=[r for r in rewards if r['RewardID']==group['RewardsFirst']]
    assert original
    entries=[]
    for r in original:
        item=r['ItemID'];assert item in items and r['ItemType']=='1'
        count=int(r['MinNum'])*(1 if item=='230014' else 2)
        assert item in ['230014','7001','52003']
        nr=dict(r,ID=str(cursor),RewardID=str(gid+offset),MinNum=str(count),MaxNum='',DisplayOrder=str(len(entries)+1))
        nr['列2']='黑五续册R2/R3同2R-页奖-11-20用户定'
        newrows.append(nr);entries.append({'item':int(item),'count':count});cursor+=1
    bindings.append({'group':group_id,'reward':gid+offset,'entries':entries})
book_gid=gid+6
for order,(item,count) in enumerate([(230018,64),(230019,26),(230020,18),(11004,4)],1):
    assert str(item) in items
    nr={k:'' for k in table(works[0]/'gdconfig/tsv/Reward__Reward.tsv')[2]}
    nr.update(ID=str(cursor),RewardID=str(book_gid),ItemType='1',ItemID=str(item),MinNum=str(count),DropType='1',DropPara='10000',DisplayOrder=str(order))
    nr['列1']=items[str(item)]['Name'];nr['列2']='黑五续册R2/R3同2R-整本资源-新家具待用户定-未绑定'
    newrows.append(nr);cursor+=1
assert len(newrows)==11

translations=[
'确认开启下一轮？每种藏品消耗1张，剩余重复卡计入下一轮。自选券、回收币和未开卡包保留，已领荣誉、首次及鉴赏证奖励不重置。',
'Start the next round? One of each card is consumed; spare copies count toward the next round. Choice vouchers, recycling coins and unopened packs are kept. Earned honors, first-copy rewards and Handbook Pass claims are not reset.',
'¿Iniciar la siguiente ronda? Se consume una carta de cada tipo; las copias sobrantes cuentan para la siguiente ronda. Se conservan los vales de selección, las monedas de reciclaje y los sobres sin abrir. Los honores y las recompensas de primera copia y del pase del manual no se reinician.',
'Commencer la manche suivante ? Une carte de chaque type est consommée ; les doubles restants comptent pour la manche suivante. Les bons au choix, pièces de recyclage et paquets non ouverts sont conservés. Les honneurs et récompenses de première carte et du pass du manuel ne sont pas réinitialisés.',
'Mulai putaran berikutnya? Satu kartu dari setiap jenis digunakan; duplikat yang tersisa dihitung pada putaran berikutnya. Voucher pilihan, koin daur ulang, dan paket yang belum dibuka tetap disimpan. Kehormatan serta klaim hadiah kartu pertama dan Pass Buku Panduan tidak direset.',
'Nächste Runde starten? Von jeder Karte wird ein Exemplar verbraucht; übrige Duplikate zählen für die nächste Runde. Auswahlgutscheine, Recyclingmünzen und ungeöffnete Pakete bleiben erhalten. Ehren sowie Erstkarten- und Handbuchpass-Belohnungen werden nicht zurückgesetzt.',
'다음 회차를 시작할까요? 종류별로 카드 1장이 소모되며 남은 중복 카드는 다음 회차에 반영됩니다. 선택권, 재활용 코인과 미개봉 팩은 유지됩니다. 획득한 명예, 최초 획득 및 도감 패스 보상 수령 기록은 초기화되지 않습니다.',
'確認開啟下一輪？每種藏品消耗1張，剩餘重複卡計入下一輪。自選券、回收幣和未開卡包保留，已領榮譽、首次及鑑賞證獎勵不重置。',
'Начать следующий раунд? Расходуется по одной карте каждого вида; оставшиеся копии учитываются в следующем раунде. Талоны выбора, монеты переработки и неоткрытые наборы сохраняются. Почести и получение наград за первую карту и пропуск справочника не сбрасываются.',
'Почати наступний раунд? Витрачається по одній картці кожного виду; зайві копії враховуються в наступному раунді. Талони вибору, монети переробки й невідкриті набори зберігаються. Відзнаки та отримання нагород за першу картку й перепустку довідника не скидаються.',
'次の周を開始しますか？各種類のカードを1枚ずつ消費し、残りの重複カードは次の周に引き継がれます。選択券、リサイクルコイン、未開封パックは保持されます。獲得済みの栄誉、初回獲得報酬、手帳パス報酬の受取状況はリセットされません。',
'Iniziare il round successivo? Si consuma una carta per tipo; i doppioni rimasti contano nel round successivo. Buoni a scelta, monete di riciclo e pacchetti non aperti vengono conservati. Onori e riscatti delle ricompense per la prima carta e del pass del manuale non si azzerano.',
'Rozpocząć następną rundę? Zużywana jest jedna karta każdego typu; pozostałe kopie liczą się w następnej rundzie. Kupony wyboru, monety recyklingu i nieotwarte pakiety pozostają. Wyróżnienia oraz odebrane nagrody za pierwszą kartę i z przepustki podręcznika nie są resetowane.',
'Iniciar a próxima rodada? Uma carta de cada tipo é consumida; as cópias restantes contam na próxima rodada. Vales de escolha, moedas de reciclagem e pacotes fechados são mantidos. Honrarias e resgates das recompensas da primeira carta e do passe do manual não são reiniciados.',
'Sonraki tur başlatılsın mı? Her kart türünden bir adet tüketilir; kalan kopyalar sonraki turda sayılır. Seçim kuponları, geri dönüşüm paraları ve açılmamış paketler korunur. Onurlar, ilk kart ve El Kitabı Bileti ödül alımları sıfırlanmaz.',
'เริ่มรอบถัดไปหรือไม่? ใช้การ์ดชนิดละ 1 ใบ และนับการ์ดซ้ำที่เหลือในรอบถัดไป คูปองเลือก เหรียญรีไซเคิล และแพ็กที่ยังไม่เปิดจะคงอยู่ เกียรติยศและประวัติรับรางวัลการ์ดครั้งแรกกับพาสคู่มือจะไม่ถูกรีเซ็ต'
]
for w in works:
    branch=subprocess.check_output(['git','-C',str(w),'branch','--show-current'],text=True).strip()
    assert branch.startswith('feature/cardbook-prestige-')
    rewardpath=w/'gdconfig/tsv/Reward__Reward.tsv'
    raw,lines,h,_=table(rewardpath)
    assert raw.endswith(b'\n')
    eol='\r\n' if b'\r\n' in raw else '\n'
    rewardpath.write_bytes(raw+(''.join('\t'.join(r.get(k,'') for k in h)+eol for r in newrows)).encode('utf-8'))
    for binding in bindings:
        patch_cells(w/'gdconfig/tsv/CardGallaryGroup__CardGallaryGroup.tsv','Id',binding['group'],{'RewardsFollow':binding['reward'],'RewardsFollowExtra':'['+str(binding['reward'])+']'})
    book=next(r for r in table(w/'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv')[3] if r['Id']=='1081002')
    assert book['PrestigeOpen']=='0' and book['PrestigeMaxRounds']=='3' and book['PrestigeBookRewards']=='[]'
    tp=w/'gdconfig/tsv/i18n/Text__Text.tsv';raw=tp.read_bytes();lines=raw.decode('utf-8').splitlines(keepends=True)
    match=[i for i,l in enumerate(lines) if l.startswith('TXT_CardBook_Prestige_Confirm\t')];assert len(match)==1
    i=match[0];cols=lines[i].rstrip('\r\n').split('\t');cols[3:19]=translations;row_write(lines,i,cols);tp.write_bytes(''.join(lines).encode('utf-8'))

# These files are owned entirely by this feature; preserve every other branch-specific file.
for rel in ['client/Assets/Scripts/CSShared/Game/CardBookPrestigeState.cs','server/Tests/GameServer/CardBookPrestigeTest.cs']:
    (works[1]/rel).write_bytes((works[0]/rel).read_bytes())
rel='server/GameServer.Hotfix/PlayerMeta/ShopCardGallery/ShopCardGalleryMeta.Prestige.cs'
p=works[1]/rel;s=p.read_text(encoding='utf-8');old='// Retain zero entries so the existing dirty-card pipeline transmits Num=0.'
assert old in s;p.write_bytes(s.replace(old,'// Transmit every new count, including zero and surplus carried into the next round.').encode('utf-8'))
receipt={'decision':'11-20 13:45 user','round2_equals_round3':True,'page_bindings':bindings,'book_resource_gid':book_gid,'book_binding':[],
 'pending':'New furniture ID and repeated-furniture treatment require user selection; keep book bindings empty and switch0',
 'per_round_total':{'7001':4,'52003':2,'230018':64,'230019':26,'230020':18,'11004':4,'230014':4},'new_reward_rows':newrows}
(out/'资源配置映射.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:receipt[k] for k in ['page_bindings','book_resource_gid','book_binding','per_round_total']},ensure_ascii=False))
