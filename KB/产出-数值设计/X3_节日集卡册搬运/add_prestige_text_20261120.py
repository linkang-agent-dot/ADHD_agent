"""Append local Prestige UI translations without rewriting existing Text TSV rows."""
from pathlib import Path

work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
target = work / 'gdconfig/tsv/i18n/Text__Text.tsv'
langs = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']
texts = {
'Round': ['第{0}轮', 'Round {0}', 'Ronda {0}', 'Manche {0}', 'Putaran {0}', 'Runde {0}', '{0}회차', '第{0}輪', 'Раунд {0}', 'Раунд {0}', '第{0}周', 'Round {0}', 'Runda {0}', 'Rodada {0}', '{0}. tur', 'รอบที่ {0}'],
'Start': ['开启续册', 'Next album', 'Siguiente álbum', 'Album suivant', 'Album berikutnya', 'Nächstes Album', '다음 앨범', '開啟續冊', 'Следующий альбом', 'Наступний альбом', '次のアルバム', 'Album successivo', 'Następny album', 'Próximo álbum', 'Sonraki albüm', 'อัลบั้มถัดไป'],
'Claim': ['领取奖励', 'Claim', 'Recoger', 'Récupérer', 'Klaim', 'Abholen', '보상 받기', '領取獎勵', 'Получить', 'Отримати', '受け取る', 'Riscatta', 'Odbierz', 'Resgatar', 'Al', 'รับรางวัล'],
'Confirm': [
'确认开启下一轮？本册全部卡片（含重复卡）将被消耗，收集进度归零。已领荣誉、奖励、现有回收币及未开卡包保留。建议先回收多余卡。',
'Start the next round? All cards in this album, including duplicates, will be consumed and collection progress will reset. Claimed honors and rewards, existing recycling coins and unopened packs are kept. Recycle spare cards first.',
'¿Iniciar la siguiente ronda? Se consumirán todas las cartas de este álbum, incluidos los duplicados, y se reiniciará el progreso. Se conservan los honores y premios obtenidos, las monedas de reciclaje y los sobres sin abrir. Recicla primero las cartas sobrantes.',
'Commencer la manche suivante ? Toutes les cartes de cet album, doublons compris, seront consommées et la progression sera réinitialisée. Les honneurs et récompenses obtenus, les pièces de recyclage et les paquets non ouverts seront conservés. Recyclez d’abord vos cartes en trop.',
'Mulai putaran berikutnya? Semua kartu dalam album ini, termasuk duplikat, akan digunakan dan progres koleksi direset. Kehormatan dan hadiah yang sudah diklaim, koin daur ulang, serta paket yang belum dibuka tetap disimpan. Daur ulang kartu berlebih terlebih dahulu.',
'Nächste Runde starten? Alle Karten dieses Albums, auch Duplikate, werden verbraucht und der Sammelfortschritt wird zurückgesetzt. Erhaltene Ehren und Belohnungen, Recyclingmünzen und ungeöffnete Pakete bleiben erhalten. Recycle zuerst überzählige Karten.',
'다음 회차를 시작할까요? 중복을 포함한 이 앨범의 모든 카드가 소모되고 수집 진행도가 초기화됩니다. 획득한 명예와 보상, 보유 재활용 코인 및 미개봉 팩은 유지됩니다. 먼저 여분의 카드를 재활용하세요.',
'確認開啟下一輪？本冊全部卡片（含重複卡）將被消耗，收集進度歸零。已領榮譽、獎勵、現有回收幣及未開卡包保留。建議先回收多餘卡。',
'Начать следующий раунд? Все карты этого альбома, включая дубликаты, будут израсходованы, а прогресс сброшен. Полученные почести и награды, монеты переработки и неоткрытые наборы сохранятся. Сначала переработайте лишние карты.',
'Почати наступний раунд? Усі картки цього альбому, включно з дублікатами, буде витрачено, а прогрес скинуто. Отримані відзнаки й нагороди, монети переробки та невідкриті набори збережуться. Спершу переробіть зайві картки.',
'次の周を開始しますか？重複を含むこのアルバムの全カードを消費し、収集進捗がリセットされます。獲得済みの栄誉と報酬、所持しているリサイクルコイン、未開封パックは保持されます。先に余分なカードをリサイクルしてください。',
'Iniziare il round successivo? Tutte le carte di questo album, inclusi i doppioni, verranno consumate e i progressi azzerati. Onori e ricompense ottenuti, monete di riciclo e pacchetti non aperti verranno conservati. Ricicla prima le carte in eccesso.',
'Rozpocząć następną rundę? Wszystkie karty tego albumu, także duplikaty, zostaną zużyte, a postęp wyzerowany. Zdobyte wyróżnienia i nagrody, monety recyklingu oraz nieotwarte pakiety zostaną zachowane. Najpierw przetwórz zbędne karty.',
'Iniciar a próxima rodada? Todas as cartas deste álbum, incluindo duplicatas, serão consumidas e o progresso será reiniciado. Honrarias e recompensas obtidas, moedas de reciclagem e pacotes fechados serão mantidos. Recicle primeiro as cartas extras.',
'Sonraki tur başlatılsın mı? Kopyalar dâhil bu albümdeki tüm kartlar tüketilecek ve koleksiyon ilerlemesi sıfırlanacak. Kazanılan onurlar ve ödüller, mevcut geri dönüşüm paraları ve açılmamış paketler korunur. Önce fazla kartları geri dönüştür.',
'เริ่มรอบถัดไปหรือไม่? การ์ดทั้งหมดในอัลบั้มนี้ รวมถึงการ์ดซ้ำ จะถูกใช้และรีเซ็ตความคืบหน้าการสะสม เกียรติยศและรางวัลที่ได้รับ เหรียญรีไซเคิลที่มี และแพ็กที่ยังไม่เปิดจะคงอยู่ ควรรีไซเคิลการ์ดส่วนเกินก่อน'
]}
content = target.read_bytes()
assert content.splitlines()[0].decode('utf-8').split('\t')[3:] == langs
for suffix, values in texts.items():
    assert len(values) == len(langs)
    key = 'TXT_CardBook_Prestige_' + suffix
    assert not any(line.split(b'\t')[0] == key.encode() for line in content.splitlines()), key
    row = '\t'.join([key, '', ''] + values + [''] * 8) + '\n'
    content = content.rstrip(b'\r\n') + b'\n' + row.encode('utf-8')
target.write_bytes(content)
print('Appended 4 keys × 16 languages; existing rows preserved.')

# Use the repository's own line-ending normalizer after official C# generation.
import sys
sys.path.insert(0, str(work / 'gdconfig/Tools/table_exporter'))
from GenCSharp import normalize_line_endings
normalize_line_endings(str(work / 'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos'))
