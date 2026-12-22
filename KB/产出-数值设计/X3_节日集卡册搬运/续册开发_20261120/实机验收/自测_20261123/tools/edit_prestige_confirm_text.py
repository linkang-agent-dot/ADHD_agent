import sys
p = r"D:\X3Worktrees\cardbook-prestige-master-20261120\gdconfig\tsv\i18n\Text__Text.tsv"
TAB = chr(9)
new = [
"确认开启下一轮？本册藏品将全部收回，其中重复卡按回收价自动返还回收币。自选券、已有回收币和未开卡包保留，已领荣誉、首次及鉴赏证奖励不重置。",
"Start the next round? All cards in this album will be collected; duplicates are automatically refunded as recycling coins at their recycle value. Choice vouchers, existing recycling coins and unopened packs are kept. Earned honors, first-copy rewards and Handbook Pass claims are not reset.",
"¿Iniciar la siguiente ronda? Se retirarán todas las cartas de este álbum; las copias duplicadas se reembolsan automáticamente en monedas de reciclaje según su valor de reciclaje. Se conservan los vales de selección, las monedas de reciclaje actuales y los sobres sin abrir. Los honores y las recompensas de primera copia y del pase del manual no se reinician.",
"Commencer la manche suivante ? Toutes les cartes de cet album seront retirées ; les doubles sont automatiquement remboursés en pièces de recyclage selon leur valeur de recyclage. Les bons au choix, les pièces de recyclage déjà obtenues et les paquets non ouverts sont conservés. Les honneurs et récompenses de première carte et du pass du manuel ne sont pas réinitialisés.",
"Mulai putaran berikutnya? Semua kartu di album ini akan ditarik; kartu duplikat otomatis dikembalikan sebagai koin daur ulang sesuai nilai daur ulangnya. Voucher pilihan, koin daur ulang yang sudah dimiliki, dan paket yang belum dibuka tetap disimpan. Kehormatan serta klaim hadiah kartu pertama dan Pass Buku Panduan tidak direset.",
"Nächste Runde starten? Alle Karten dieses Albums werden eingezogen; Duplikate werden automatisch zum Recyclingwert in Recyclingmünzen erstattet. Auswahlgutscheine, vorhandene Recyclingmünzen und ungeöffnete Pakete bleiben erhalten. Ehren sowie Erstkarten- und Handbuchpass-Belohnungen werden nicht zurückgesetzt.",
"다음 회차를 시작할까요? 이 앨범의 카드가 모두 회수되며, 중복 카드는 재활용 가치만큼 재활용 코인으로 자동 환급됩니다. 선택권, 보유 중인 재활용 코인과 미개봉 팩은 유지됩니다. 획득한 명예, 최초 획득 및 도감 패스 보상 수령 기록은 초기화되지 않습니다.",
"確認開啟下一輪？本冊藏品將全部收回，其中重複卡按回收價自動返還回收幣。自選券、已有回收幣和未開卡包保留，已領榮譽、首次及鑑賞證獎勵不重置。",
"Начать следующий раунд? Все карты этого альбома будут изъяты; дубликаты автоматически возвращаются монетами переработки по их стоимости переработки. Талоны выбора, имеющиеся монеты переработки и неоткрытые наборы сохраняются. Почести и получение наград за первую карту и пропуск справочника не сбрасываются.",
"Почати наступний раунд? Усі картки цього альбому буде вилучено; дублікати автоматично повертаються монетами переробки за їхньою вартістю переробки. Талони вибору, наявні монети переробки й невідкриті набори зберігаються. Відзнаки та отримання нагород за першу картку й перепустку довідника не скидаються.",
"次の周を開始しますか？このアルバムのカードはすべて回収され、重複カードはリサイクル価値に応じてリサイクルコインとして自動返還されます。選択券、所持中のリサイクルコイン、未開封パックは保持されます。獲得済みの栄誉、初回獲得報酬、手帳パス報酬の受取状況はリセットされません。",
"Iniziare il round successivo? Tutte le carte di questo album verranno ritirate; i doppioni vengono rimborsati automaticamente in monete di riciclo in base al loro valore di riciclo. Buoni a scelta, monete di riciclo già possedute e pacchetti non aperti vengono conservati. Onori e riscatti delle ricompense per la prima carta e del pass del manuale non si azzerano.",
"Rozpocząć następną rundę? Wszystkie karty z tego albumu zostaną zabrane; duplikaty są automatycznie zwracane w monetach recyklingu według ich wartości recyklingu. Kupony wyboru, posiadane monety recyklingu i nieotwarte pakiety pozostają. Wyróżnienia oraz odebrane nagrody za pierwszą kartę i z przepustki podręcznika nie są resetowane.",
"Iniciar a próxima rodada? Todas as cartas deste álbum serão recolhidas; as cópias duplicadas são reembolsadas automaticamente em moedas de reciclagem pelo valor de reciclagem. Vales de escolha, moedas de reciclagem já obtidas e pacotes fechados são mantidos. Honrarias e resgates das recompensas da primeira carta e do passe do manual não são reiniciados.",
"Sonraki tur başlatılsın mı? Bu albümdeki tüm kartlar geri alınır; kopya kartlar geri dönüşüm değerleri üzerinden otomatik olarak geri dönüşüm parası olarak iade edilir. Seçim kuponları, mevcut geri dönüşüm paraları ve açılmamış paketler korunur. Onurlar, ilk kart ve El Kitabı Bileti ödül alımları sıfırlanmaz.",
"เริ่มรอบถัดไปหรือไม่? การ์ดทั้งหมดในอัลบั้มนี้จะถูกเก็บคืน โดยการ์ดซ้ำจะคืนเป็นเหรียญรีไซเคิลอัตโนมัติตามมูลค่ารีไซเคิล คูปองเลือก เหรียญรีไซเคิลที่มีอยู่ และแพ็กที่ยังไม่เปิดจะคงอยู่ เกียรติยศและประวัติรับรางวัลการ์ดครั้งแรกกับพาสคู่มือจะไม่ถูกรีเซ็ต",
]
assert len(new) == 16
raw = open(p, 'rb').read()
lines = raw.split(b'\n')
hit = 0
for i, l in enumerate(lines):
    if l.startswith(b'TXT_CardBook_Prestige_Confirm' + TAB.encode()):
        cr = l.endswith(b'\r')
        s = l.rstrip(b'\r').decode('utf-8').split(TAB)
        assert s[3].startswith('确认开启下一轮'), s[3]
        assert s[4].startswith('Start the next round'), s[4]
        assert s[18].startswith('เริ่ม'), s[18]
        s[3:19] = new
        lines[i] = TAB.join(s).encode('utf-8') + (b'\r' if cr else b'')
        hit += 1
assert hit == 1
open(p, 'wb').write(b'\n'.join(lines))
print('ok cols', len(s))
