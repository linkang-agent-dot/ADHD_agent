# -*- coding: utf-8 -*-
"""万圣节日总累充 / 大富翁通行证 / 签到 / 4 枚表情 的 i18n（2026-10-10）。
直写 gdconfig/tsv/i18n/Text__Text.tsv（16 语：cn en sp fr id de kr zh ru ua jp it pl po tr th）。
- 同文的并进现成行：通行证 AO 名 = 102261「巡航通行证」；高级/至尊包名 = 130076/130077。
- 其余新建行，术语对齐：周年巡航描述 102261、周年签到 101409、表情 15481、私密品质 TXT_HeroSkin_CollectTxt_102205。
用法：python 本脚本 <worktree根>
"""
import io, re, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = sys.argv[1] + "/gdconfig/tsv/i18n/Text__Text.tsv"

raw = io.open(P, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in raw else "\n"
tr = raw.endswith(nl)
phys = raw.split(nl)
if tr:
    phys = phys[:-1]
header, body = phys[:4], phys[4:]
rows = []
for l in body:  # 逻辑行重组（裸换行多行 cell）
    if re.match(r"^(TXT_|Text_|LC_|lc_)", l) or not rows:
        rows.append(l)
    else:
        rows[-1] += nl + l


def find(k):
    return [i for i, r in enumerate(rows) if k in r.split("\t", 1)[0].split("|")]


LG = ["cn", "en", "sp", "fr", "id", "de", "kr", "zh", "ru", "ua", "jp", "it", "pl", "po", "tr", "th"]
intim = dict(zip(LG, rows[find("TXT_HeroSkin_CollectTxt_102205")[0]].split("\t")[3:19]))


def cell(s):
    return '"' + s.replace('"', '""') + '"' if '"' in s else s


def mk(keys, vals):
    assert len(vals) == 16, keys
    for k in keys:
        assert not find(k), "exists " + k
    return "|".join(keys) + "\tAI\t\t" + "\t".join(cell(v) for v in vals)


def append_keys(src, keys):
    i = find(src)
    assert len(i) == 1, src
    head, rest = rows[i[0]].split("\t", 1)
    for k in keys:
        assert not find(k), "exists " + k
    rows[i[0]] = head + "|" + "|".join(keys) + "\t" + rest


append_keys("TXT_ActvOnline_ActvName_102261", ["TXT_ActvOnline_ActvName_%d" % x for x in range(102263, 102267)])
append_keys("TXT_Pack_Name_130076", ["TXT_Pack_Name_%d" % x for x in (130101, 130103, 130105, 130107)])
append_keys("TXT_Pack_Name_130077", ["TXT_Pack_Name_%d" % x for x in (130102, 130104, 130106, 130108)])

new = []
new.append(mk(["TXT_ActvOnline_ActvDesc_%d" % x for x in range(102263, 102267)], [
    "参与万圣巡航，解锁通行证豪华奖励！",
    "Join the Halloween Voyage to unlock lavish Pass rewards!",
    "¡Únete a la Travesía de Halloween para desbloquear recompensas fabulosas del Pase!",
    "Participez à la Traversée d'Halloween pour débloquer de somptueuses récompenses du Passe !",
    "Ikuti Pelayaran Halloween untuk membuka hadiah Pass yang mewah!",
    "Nimm an der Halloween-Reise teil und schalte prächtige Pass-Belohnungen frei!",
    "할로윈 항해에 참여해 패스의 호화 보상을 해금하세요!",
    "參與萬聖巡航，解鎖通行證豪華獎勵！",
    "Участвуйте в хэллоуинском плавании и открывайте роскошные награды пропуска!",
    "Беріть участь у гелловінському плаванні та відкривайте розкішні нагороди пропуску!",
    "ハロウィン航海に参加して、パスの豪華報酬を解放しよう！",
    "Partecipa alla Traversata di Halloween per sbloccare ricompense lussuose del Pass!",
    "Weź udział w Halloweenowym Rejsie, aby odblokować wystawne nagrody Przepustki!",
    "Participe da Travessia do Dia das Bruxas para desbloquear recompensas luxuosas do Passe!",
    "Cadılar Bayramı Seferine katıl ve Biletin görkemli ödüllerini aç!",
    "ร่วมการเดินเรือฮาโลวีนเพื่อปลดล็อกรางวัลสุดหรูของบัตรผ่าน!"]))
new.append(mk(["TXT_ActvOnline_ActvName_101410"], [
    "万圣签到", "Halloween Check-In", "Registro de Halloween", "Connexion d'Halloween", "Absen Halloween",
    "Halloween-Anmeldung", "할로윈 출석 체크", "萬聖簽到", "Хэллоуинская отметка", "Гелловінська відмітка",
    "ハロウィンログインボーナス", "Accesso di Halloween", "Halloweenowe Logowanie", "Registro do Dia das Bruxas",
    "Cadılar Bayramı Girişi", "เช็คอินฮาโลวีน"]))
new.append(mk(["TXT_ActvOnline_ActvDesc_101410"], [
    "活动期间每日登录，连续签到 7 天赢取万圣专属表情！",
    "Log in daily during the event and check in 7 days in a row to win an exclusive Halloween emote!",
    "¡Inicia sesión a diario durante el evento y regístrate 7 días seguidos para ganar un emoticono exclusivo de Halloween!",
    "Connectez-vous chaque jour pendant l'événement et validez 7 jours d'affilée pour gagner une émoticône exclusive d'Halloween !",
    "Masuk setiap hari selama event dan absen 7 hari berturut-turut untuk mendapatkan emote eksklusif Halloween!",
    "Melde dich während des Events täglich an und logge dich 7 Tage in Folge ein, um ein exklusives Halloween-Emote zu erhalten!",
    "이벤트 기간 매일 접속하고 7일 연속 출석하여 할로윈 전용 이모티콘을 획득하세요!",
    "活動期間每日登入，連續簽到 7 天贏取萬聖專屬表情！",
    "Заходите в игру каждый день во время события и отмечайтесь 7 дней подряд, чтобы получить эксклюзивный хэллоуинский эмодзи!",
    "Заходьте у гру щодня під час події та відмічайтеся 7 днів підряд, щоб отримати ексклюзивний гелловінський емодзі!",
    "イベント期間中は毎日ログインし、7日連続でログインボーナスを受け取るとハロウィン限定スタンプが手に入る！",
    "Accedi ogni giorno durante l'evento e registrati per 7 giorni consecutivi per ottenere un'emote esclusiva di Halloween!",
    "Loguj się codziennie w trakcie wydarzenia i odbierz nagrody 7 dni z rzędu, aby zdobyć ekskluzywną halloweenową emotkę!",
    "Entre diariamente durante o evento e registre-se por 7 dias seguidos para ganhar um emote exclusivo do Dia das Bruxas!",
    "Etkinlik boyunca her gün giriş yap ve 7 gün üst üste giriş yaparak özel bir Cadılar Bayramı ifadesi kazan!",
    "เข้าเกมทุกวันในช่วงกิจกรรมและเช็คอินต่อเนื่อง 7 วันเพื่อรับอิโมตพิเศษฮาโลวีน!"]))
new.append(mk(["TXT_ActvOnline_ActvName_100660"], [
    "万圣挚礼", "Halloween Treasured Gifts", "Regalos Preciados de Halloween", "Présents Précieux d'Halloween",
    "Hadiah Berharga Halloween", "Halloween-Kostbarkeiten", "할로윈 특별 선물", "萬聖摯禮", "Хэллоуинские дары",
    "Гелловінські дари", "ハロウィン特別ギフト", "Doni Preziosi di Halloween", "Halloweenowe Skarby",
    "Presentes Preciosos do Dia das Bruxas", "Cadılar Bayramı Özel Hediyeleri", "ของขวัญล้ำค่าฮาโลวีน"]))
i = intim
new.append(mk(["TXT_ActvOnline_ActvDesc_100660"], [
    "累计充值，赢取阿迪娜私密皮肤！",
    "Accumulate top-ups to win Adina's %s skin!" % i["en"],
    "¡Acumula recargas para ganar el aspecto %s de Adina!" % i["sp"],
    "Cumulez les recharges pour gagner l'apparence %s d'Adina !" % i["fr"],
    "Kumpulkan isi ulang untuk memenangkan skin %s Adina!" % i["id"],
    "Sammle Aufladungen, um Adinas %s-Skin zu gewinnen!" % i["de"],
    "누적 충전하고 아디나의 %s 스킨을 획득하세요!" % i["kr"],
    "累計儲值，贏取阿迪娜私密皮膚！",
    "Накапливайте пополнения и получите облик Адины «%s»!" % i["ru"],
    "Накопичуйте поповнення та отримайте образ Адіни «%s»!" % i["ua"],
    "累計チャージでアディナの%sスキンを手に入れよう！" % i["jp"],
    "Accumula ricariche per vincere la skin %s di Adina!" % i["it"],
    "Zbieraj doładowania, aby zdobyć skórkę Adiny: %s!" % i["pl"],
    "Acumule recargas para ganhar a skin %s da Adina!" % i["po"],
    "Yüklemeleri biriktir ve Adina'nın %s kostümünü kazan!" % i["tr"],
    "สะสมยอดเติมเงินเพื่อรับสกิน%sของอาดินา!" % i["th"]]))

EM = {
    270: ("不给糖就捣蛋", ["Trick or Treat", "¡Truco o Trato!", "Un Bonbon ou un Sort", "Trick or Treat", "Süßes oder Saures",
                       "트릭 오어 트릿", "不給糖就搗蛋", "Сладость или гадость", "Цукерки або капость", "トリック・オア・トリート",
                       "Dolcetto o Scherzetto", "Cukierek albo Psikus", "Gostosuras ou Travessuras", "Şeker mi Şaka mı", "ทริกออร์ทรีต"]),
    271: ("嘘~", ["Shh~", "¡Shh~!", "Chut~", "Ssst~", "Psst~", "쉿~", "噓~", "Тсс~", "Цсс~", "シーッ", "Shh~", "Ciii~", "Shh~", "Şşş~", "ชู่ว~"]),
    272: ("偷笑", ["Giggle", "Risita", "Petit Rire", "Cekikikan", "Kichern", "킥킥", "偷笑", "Хихиканье", "Хихикання", "くすくす",
               "Risatina", "Chichot", "Risadinha", "Kıkırdama", "หัวเราะคิกคัก"]),
    273: ("来呀", ["Come Here", "Ven Aquí", "Viens Là", "Sini", "Komm Her", "이리 와", "來呀", "Иди сюда", "Іди сюди", "おいで",
               "Vieni Qui", "Chodź Tu", "Vem Cá", "Gel Buraya", "มานี่สิ"]),
}
for eid, (cn, t15) in EM.items():
    item = 15485 + (eid - 270)
    d = dict(zip(LG[1:], t15))
    new.append(mk(["TXT_Emoticons_Name_%d" % eid], ["[%s]" % cn] + ["[%s]" % x for x in t15]))
    new.append(mk(["TXT_Item_Name_%d" % item], [
        "%s（表情）" % cn, "%s (Emote)" % d["en"], "%s (Emoticono)" % d["sp"], "%s (Émoticône)" % d["fr"],
        "%s (Emote)" % d["id"], "%s (Emote)" % d["de"], "%s(이모티콘)" % d["kr"], "%s（表情）" % d["zh"],
        "%s (эмодзи)" % d["ru"], "%s (емодзі)" % d["ua"], "%s（スタンプ）" % d["jp"], "%s (Emote)" % d["it"],
        "%s (emotka)" % d["pl"], "%s (Emote)" % d["po"], "%s (İfade)" % d["tr"], "%s (อิโมต)" % d["th"]]))
    new.append(mk(["TXT_Item_Desc_%d" % item], [
        "使用后可获得聊天表情-%s。" % cn,
        'Use to unlock the chat emote "%s".' % d["en"],
        'Úsalo para desbloquear el emoticono de chat "%s".' % d["sp"],
        "Utilisez pour débloquer l'émoticône de discussion « %s »." % d["fr"],
        'Gunakan untuk membuka emote obrolan "%s".' % d["id"],
        'Benutze es, um das Chat-Emote "%s" freizuschalten.' % d["de"],
        '사용 시 채팅 이모티콘 "%s"를 획득합니다.' % d["kr"],
        "使用後可獲得聊天表情-%s。" % d["zh"],
        "Используйте, чтобы открыть эмодзи чата «%s»." % d["ru"],
        "Використайте, щоб відкрити емодзі чату «%s»." % d["ua"],
        "使用するとチャットスタンプ「%s」を獲得。" % d["jp"],
        "Usalo per sbloccare l'emote di chat \"%s\"." % d["it"],
        'Użyj, aby odblokować emotkę czatu "%s".' % d["pl"],
        'Use para desbloquear o emote de chat "%s".' % d["po"],
        'Sohbet ifadesi "%s" açmak için kullan.' % d["tr"],
        'ใช้เพื่อปลดล็อกอิโมตแชท "%s"' % d["th"]]))

rows.extend(new)
io.open(P, "w", encoding="utf-8", newline="").write(nl.join(header + rows) + (nl if tr else ""))
print("appended keys to 3 rows; new rows:", len(new))
