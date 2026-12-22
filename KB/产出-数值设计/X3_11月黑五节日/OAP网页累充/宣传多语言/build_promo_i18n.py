"""黑五 OAP 网页累充宣传多语言生成（游戏内超链接邮件 + 社区帖）。2026-11-23
python build_promo_i18n.py  → 同目录输出:
  mail_content.json        igame_mail_send.py --content 用 {lang:{title,body}}
  多语言邮件_黑五OAP.csv    iGame 多语言导入模板(转置,无尾换行)
  社区帖_多语言.md          各语种社区帖
语种=游戏 Text 表 16 语 ∩ iGame 邮件 20 语 = 15 语（ua 游戏有但 iGame 无列）。
金砖名取自 Text 表 TXT_Item_Name_1700；链接文字取自 Text_Gold_Brick_Notice2 同款口吻。
"""
import json, os, sys
sys.path.insert(0, os.path.expanduser(r"~\.claude\skills\bulk-mail-reissue"))
from multilang_mail import write_multilang_mail

HERE = os.path.dirname(os.path.abspath(__file__))
LINK = "<a href=BuyToken><color=#2050FF>{}</color></a>"
WEB_URL = "https://pay2.happyfactory.com/tl"
TIERS = [(100, 5), (500, 20), (1000, 25), (3000, 100), (5000, 200), (10000, 500), (15000, 750),
         (20000, 750), (40000, 3000), (60000, 4000), (80000, 4000), (100000, 4000)]
TOTAL = sum(r for _, r in TIERS)  # 17350

# 每语种: t=标题 g=称呼 i=开场(含截止+最高20%详见网页) l=链接字 h=参与方式 s=三步 n=注
#        pt=帖标题 pi=帖开场 m=里程碑标题(基础金砖→返利) tot=满档合计 j=参与标题 js=4步 nh=注意标题 ns=3条
L = {
"en": dict(
 t="Black Friday Web Store Rebate – Up to 20% Back!",
 g="Commander,",
 i="The Black Friday Web Store Rebate is live! From now until Dec 7, 00:00 (UTC), every Gold Bar you buy at the Web Store counts toward your rebate progress. Reach milestones to claim bonus Gold Bars – up to 20% back (see the Web Store page for details)!",
 l=">> Open the Web Store",
 h="How to join:",
 s=["Buy Gold Bars at the Web Store.", "Claim your milestone rewards on the Web Store page.", "Rewards are delivered to your in-game mail."],
 n="Note: Only the base Gold Bars of each purchase count toward progress (bonus Gold Bars don't count). Remember to claim your rewards before the event ends.",
 pt="BLACK FRIDAY WEB STORE REBATE – UP TO 20% BACK",
 pi="Commanders, from now until Dec 7, 00:00 UTC, every Gold Bar you buy at the official Web Store counts toward the Black Friday Rebate – the more you top up, the more bonus Gold Bars you get back, up to 20% (see the Web Store page for details)!",
 m="Rebate milestones (base Gold Bars purchased → bonus Gold Bars)",
 tot="Reach every milestone for {} bonus Gold Bars in total!",
 j="How to join",
 js=["Open the Web Store: {url} (or tap \"Get Now\" next to Gold Bars in game to jump straight in, already logged in)", "Log in with your Character ID and in-game name.", "Buy Gold Bars and claim each milestone on the rebate panel.", "Rewards arrive in your in-game mail."],
 nh="Notes",
 ns=["Only base Gold Bars count toward progress; bonus Gold Bars from the purchase itself don't count.", "Event period: Nov 23, 00:00 UTC – Dec 7, 00:00 UTC. Claim your milestones before it ends!", "Refunded purchases will have their rebate reclaimed."]),
"cn": dict(
 t="黑五网页充值返利 · 最高返20%",
 g="指挥官：",
 i="黑五网页充值返利火热开启！即日起至12月7日08:00（北京时间），在网页商城购买的金砖都会累计返利进度，达到里程碑即可领取额外金砖，最高返利20%（详情见网页）！",
 l=">> 立即前往网页商城",
 h="参与方式：",
 s=["在网页商城购买金砖；", "在网页商城页面领取里程碑奖励；", "奖励将通过游戏内邮件发放。"],
 n="注：进度只计算购买的基础金砖数（赠送部分不计）；活动结束前请记得领取已达成的奖励。",
 pt="黑五网页充值返利 · 最高返20%",
 pi="指挥官们，即日起至12月7日08:00（北京时间），在官方网页商城购买的金砖都会计入黑五返利——充得越多，返的金砖越多，最高返利20%（详情见网页）！",
 m="返利里程碑（累计购买基础金砖 → 返利金砖）",
 tot="全部达成共可获得 {} 返利金砖！",
 j="参与方式",
 js=["打开网页商城：{url}（或在游戏内点击金砖旁的「前往获取」直接进入，自动登录）", "使用角色ID和游戏昵称登录；", "购买金砖，并在返利面板领取各档奖励；", "奖励将发送到游戏内邮件。"],
 nh="注意事项",
 ns=["只计算购买的基础金砖，购买时赠送的金砖不计入进度；", "活动时间：11月23日08:00 – 12月7日08:00（北京时间），请在结束前领取奖励；", "已退款的订单，对应返利将被回收。"]),
"zh": dict(
 t="黑五網頁儲值回饋 · 最高回饋20%",
 g="指揮官：",
 i="黑五網頁儲值回饋火熱開啟！即日起至12月7日08:00（UTC+8），在網頁商城購買的金磚都會累計回饋進度，達成里程碑即可領取額外金磚，最高回饋20%（詳情見網頁）！",
 l=">> 立即前往網頁商城",
 h="參與方式：",
 s=["在網頁商城購買金磚；", "在網頁商城頁面領取里程碑獎勵；", "獎勵將透過遊戲內郵件發放。"],
 n="註：進度僅計算購買的基礎金磚數（贈送部分不計）；活動結束前請記得領取已達成的獎勵。",
 pt="黑五網頁儲值回饋 · 最高回饋20%",
 pi="指揮官們，即日起至12月7日08:00（UTC+8），在官方網頁商城購買的金磚都會計入黑五回饋——儲得越多，回饋的金磚越多，最高回饋20%（詳情見網頁）！",
 m="回饋里程碑（累計購買基礎金磚 → 回饋金磚）",
 tot="全部達成共可獲得 {} 回饋金磚！",
 j="參與方式",
 js=["開啟網頁商城：{url}（或在遊戲內點擊金磚旁的「前往獲取」直接進入，自動登入）", "使用角色ID和遊戲暱稱登入；", "購買金磚，並在回饋面板領取各檔獎勵；", "獎勵將發送到遊戲內郵件。"],
 nh="注意事項",
 ns=["僅計算購買的基礎金磚，購買時贈送的金磚不計入進度；", "活動時間：11月23日08:00 – 12月7日08:00（UTC+8），請在結束前領取獎勵；", "已退款的訂單，對應回饋將被回收。"]),
"fr": dict(
 t="Remboursement Black Friday de la Boutique Web – Jusqu'à 20 % !",
 g="Commandant,",
 i="Le Remboursement Black Friday de la Boutique Web est lancé ! Jusqu'au 7 décembre, 00h00 (UTC), chaque Lingot d'or acheté sur la Boutique Web fait progresser votre remboursement. Atteignez des paliers pour obtenir des Lingots d'or bonus – jusqu'à 20 % remboursés (voir la page de la Boutique Web pour plus de détails) !",
 l=">> Ouvrir la Boutique Web",
 h="Comment participer :",
 s=["Achetez des Lingots d'or sur la Boutique Web.", "Récupérez vos récompenses de palier sur la page de la Boutique Web.", "Les récompenses sont envoyées dans votre messagerie en jeu."],
 n="Remarque : seuls les Lingots d'or de base de chaque achat comptent (les Lingots d'or offerts ne comptent pas). Pensez à récupérer vos récompenses avant la fin de l'événement.",
 pt="REMBOURSEMENT BLACK FRIDAY DE LA BOUTIQUE WEB – JUSQU'À 20 %",
 pi="Commandants, jusqu'au 7 décembre, 00h00 UTC, chaque Lingot d'or acheté sur la Boutique Web officielle compte pour le Remboursement Black Friday – plus vous rechargez, plus vous récupérez de Lingots d'or bonus, jusqu'à 20 % (voir la page de la Boutique Web pour plus de détails) !",
 m="Paliers de remboursement (Lingots d'or de base achetés → Lingots d'or bonus)",
 tot="Atteignez tous les paliers pour un total de {} Lingots d'or bonus !",
 j="Comment participer",
 js=["Ouvrez la Boutique Web : {url} (ou touchez « Obtenir » à côté des Lingots d'or en jeu pour y accéder directement, déjà connecté)", "Connectez-vous avec votre ID de personnage et votre nom en jeu.", "Achetez des Lingots d'or et récupérez chaque palier dans le panneau de remboursement.", "Les récompenses arrivent dans votre messagerie en jeu."],
 nh="À noter",
 ns=["Seuls les Lingots d'or de base comptent ; les Lingots d'or offerts avec l'achat ne comptent pas.", "Période : du 23 nov., 00h00 UTC au 7 déc., 00h00 UTC. Récupérez vos paliers avant la fin !", "Les achats remboursés verront leur remboursement bonus repris."]),
"de": dict(
 t="Black-Friday-Rabatt im Webshop – bis zu 20 % zurück!",
 g="Kommandant,",
 i="Der Black-Friday-Rabatt im Webshop ist gestartet! Bis zum 7. Dezember, 00:00 Uhr (UTC), zählt jeder im Webshop gekaufte Goldbarren zu deinem Rabattfortschritt. Erreiche Meilensteine und erhalte Bonus-Goldbarren – bis zu 20 % zurück (Details auf der Webshop-Seite)!",
 l=">> Zum Webshop",
 h="So nimmst du teil:",
 s=["Kaufe Goldbarren im Webshop.", "Hole deine Meilenstein-Belohnungen auf der Webshop-Seite ab.", "Die Belohnungen werden an deine Spielpost gesendet."],
 n="Hinweis: Nur die Basis-Goldbarren jedes Kaufs zählen zum Fortschritt (Bonus-Goldbarren zählen nicht). Hole deine Belohnungen vor Ende des Events ab.",
 pt="BLACK-FRIDAY-RABATT IM WEBSHOP – BIS ZU 20 % ZURÜCK",
 pi="Kommandanten, bis zum 7. Dezember, 00:00 Uhr UTC, zählt jeder im offiziellen Webshop gekaufte Goldbarren zum Black-Friday-Rabatt – je mehr du auflädst, desto mehr Bonus-Goldbarren bekommst du zurück, bis zu 20 % (Details auf der Webshop-Seite)!",
 m="Rabatt-Meilensteine (gekaufte Basis-Goldbarren → Bonus-Goldbarren)",
 tot="Erreiche alle Meilensteine für insgesamt {} Bonus-Goldbarren!",
 j="So nimmst du teil",
 js=["Öffne den Webshop: {url} (oder tippe im Spiel neben den Goldbarren auf „Holen“, um direkt und bereits eingeloggt hinzugelangen)", "Melde dich mit deiner Charakter-ID und deinem Spielnamen an.", "Kaufe Goldbarren und hole jeden Meilenstein im Rabatt-Bereich ab.", "Die Belohnungen kommen in deiner Spielpost an."],
 nh="Hinweise",
 ns=["Nur Basis-Goldbarren zählen; beim Kauf enthaltene Bonus-Goldbarren zählen nicht.", "Zeitraum: 23. Nov., 00:00 UTC – 7. Dez., 00:00 UTC. Hole deine Meilensteine vor Ende ab!", "Bei erstatteten Käufen wird der zugehörige Rabatt zurückgefordert."]),
"ru": dict(
 t="Кешбэк Чёрной пятницы в веб-магазине – до 20%!",
 g="Командир!",
 i="Кешбэк Чёрной пятницы в веб-магазине уже начался! До 7 декабря, 00:00 (UTC), каждый Золотой слиток, купленный в веб-магазине, засчитывается в прогресс кешбэка. Достигайте этапов и получайте бонусные Золотые слитки – до 20% назад (подробности на странице веб-магазина)!",
 l=">> Открыть веб-магазин",
 h="Как участвовать:",
 s=["Покупайте Золотые слитки в веб-магазине.", "Забирайте награды за этапы на странице веб-магазина.", "Награды приходят во внутриигровую почту."],
 n="Примечание: в прогресс засчитываются только базовые Золотые слитки покупки (бонусные не учитываются). Не забудьте забрать награды до конца события.",
 pt="КЕШБЭК ЧЁРНОЙ ПЯТНИЦЫ В ВЕБ-МАГАЗИНЕ – ДО 20%",
 pi="Командиры, до 7 декабря, 00:00 UTC, каждый Золотой слиток, купленный в официальном веб-магазине, засчитывается в кешбэк Чёрной пятницы – чем больше пополняете, тем больше бонусных Золотых слитков получаете, до 20% (подробности на странице веб-магазина)!",
 m="Этапы кешбэка (куплено базовых Золотых слитков → бонусные Золотые слитки)",
 tot="Пройдите все этапы и получите в сумме {} бонусных Золотых слитков!",
 j="Как участвовать",
 js=["Откройте веб-магазин: {url} (или нажмите «Получить» рядом с Золотыми слитками в игре – вход выполнится автоматически)", "Войдите по ID персонажа и игровому имени.", "Покупайте Золотые слитки и забирайте награды за этапы на панели кешбэка.", "Награды приходят во внутриигровую почту."],
 nh="Важно",
 ns=["Засчитываются только базовые Золотые слитки; бонусные слитки из самой покупки не учитываются.", "Период: 23 нояб., 00:00 UTC – 7 дек., 00:00 UTC. Заберите награды до окончания!", "При возврате платежа соответствующий кешбэк будет списан."]),
"jp": dict(
 t="ブラックフライデー Webストア還元 – 最大20%還元！",
 g="司令官へ",
 i="ブラックフライデー Webストア還元を開催中！12月7日 0:00（UTC）まで、Webストアで購入したゴールドバーが還元の進捗に加算されます。目標を達成するとボーナスのゴールドバーを獲得でき、還元率は最大20%（詳細はWebストアのページをご確認ください）！",
 l=">> Webストアを開く",
 h="参加方法：",
 s=["Webストアでゴールドバーを購入する。", "Webストアのページで達成報酬を受け取る。", "報酬はゲーム内メールに届きます。"],
 n="※進捗には購入した基本のゴールドバーのみが加算されます（おまけ分は対象外）。イベント終了前に報酬を受け取ってください。",
 pt="ブラックフライデー Webストア還元 – 最大20%還元",
 pi="司令官の皆さん、12月7日 0:00 UTCまで、公式Webストアで購入したゴールドバーがブラックフライデー還元の対象になります。チャージするほどボーナスのゴールドバーが増え、最大20%還元（詳細はWebストアのページをご確認ください）！",
 m="還元目標（購入した基本ゴールドバー → ボーナスゴールドバー）",
 tot="すべて達成で合計 {} ゴールドバーのボーナス！",
 j="参加方法",
 js=["Webストアを開く：{url}（ゲーム内のゴールドバー横「獲得へ」をタップすると、ログイン済みで直接移動できます）", "キャラクターIDとゲーム内の名前でログイン。", "ゴールドバーを購入し、還元パネルで各目標の報酬を受け取る。", "報酬はゲーム内メールに届きます。"],
 nh="注意事項",
 ns=["進捗の対象は基本のゴールドバーのみで、購入時のおまけ分は対象外です。", "期間：11月23日 0:00 UTC～12月7日 0:00 UTC。終了前に報酬を受け取ってください！", "返金された購入分の還元は回収されます。"]),
"kr": dict(
 t="블랙 프라이데이 웹 상점 환급 – 최대 20% 환급!",
 g="지휘관님,",
 i="블랙 프라이데이 웹 상점 환급 이벤트가 시작되었습니다! 12월 7일 00:00(UTC)까지 웹 상점에서 구매한 금괴가 환급 진행도에 누적됩니다. 목표를 달성하면 보너스 금괴를 받을 수 있으며, 최대 20%까지 환급됩니다(자세한 내용은 웹 상점 페이지 참고)!",
 l=">> 웹 상점 바로가기",
 h="참여 방법:",
 s=["웹 상점에서 금괴를 구매하세요.", "웹 상점 페이지에서 달성 보상을 수령하세요.", "보상은 게임 내 우편으로 발송됩니다."],
 n="참고: 진행도에는 구매한 기본 금괴만 포함됩니다(보너스 금괴 제외). 이벤트 종료 전에 보상을 꼭 수령하세요.",
 pt="블랙 프라이데이 웹 상점 환급 – 최대 20% 환급",
 pi="지휘관 여러분, 12월 7일 00:00 UTC까지 공식 웹 상점에서 구매한 금괴가 블랙 프라이데이 환급에 포함됩니다. 많이 충전할수록 더 많은 보너스 금괴를 돌려받으며, 최대 20%까지 환급됩니다(자세한 내용은 웹 상점 페이지 참고)!",
 m="환급 목표 (구매한 기본 금괴 → 보너스 금괴)",
 tot="모든 목표 달성 시 총 {} 보너스 금괴!",
 j="참여 방법",
 js=["웹 상점 열기: {url} (또는 게임 내 금괴 옆 '획득하러 가기'를 누르면 로그인된 상태로 바로 이동)", "캐릭터 ID와 게임 닉네임으로 로그인하세요.", "금괴를 구매하고 환급 패널에서 각 목표 보상을 수령하세요.", "보상은 게임 내 우편으로 도착합니다."],
 nh="유의 사항",
 ns=["기본 금괴만 진행도에 포함되며, 구매 시 함께 지급되는 보너스 금괴는 제외됩니다.", "기간: 11월 23일 00:00 UTC ~ 12월 7일 00:00 UTC. 종료 전에 보상을 수령하세요!", "환불된 구매에 대한 환급은 회수됩니다."]),
"sp": dict(
 t="Reembolso de Black Friday en la Tienda Web – ¡Hasta un 20 %!",
 g="Comandante:",
 i="¡El Reembolso de Black Friday en la Tienda Web ya está activo! Hasta el 7 de diciembre, 00:00 (UTC), cada Lingote de oro que compres en la Tienda Web suma a tu progreso de reembolso. Alcanza hitos para reclamar Lingotes de oro extra: ¡hasta un 20 % de vuelta (consulta los detalles en la página de la Tienda Web)!",
 l=">> Abrir la Tienda Web",
 h="Cómo participar:",
 s=["Compra Lingotes de oro en la Tienda Web.", "Reclama las recompensas de cada hito en la página de la Tienda Web.", "Las recompensas llegan a tu correo del juego."],
 n="Nota: Solo cuentan los Lingotes de oro base de cada compra (los Lingotes de oro de regalo no cuentan). Recuerda reclamar tus recompensas antes de que termine el evento.",
 pt="REEMBOLSO DE BLACK FRIDAY EN LA TIENDA WEB – HASTA UN 20 %",
 pi="Comandantes, hasta el 7 de diciembre, 00:00 UTC, cada Lingote de oro que compréis en la Tienda Web oficial cuenta para el Reembolso de Black Friday: cuanto más recarguéis, más Lingotes de oro extra recibiréis, ¡hasta un 20 % (consultad los detalles en la página de la Tienda Web)!",
 m="Hitos de reembolso (Lingotes de oro base comprados → Lingotes de oro extra)",
 tot="¡Completa todos los hitos y consigue {} Lingotes de oro extra en total!",
 j="Cómo participar",
 js=["Abre la Tienda Web: {url} (o toca «Conseguir» junto a los Lingotes de oro en el juego para entrar directamente, ya con sesión iniciada)", "Inicia sesión con tu ID de personaje y tu nombre en el juego.", "Compra Lingotes de oro y reclama cada hito en el panel de reembolso.", "Las recompensas llegan a tu correo del juego."],
 nh="Notas",
 ns=["Solo cuentan los Lingotes de oro base; los de regalo incluidos en la compra no cuentan.", "Periodo: del 23 de nov., 00:00 UTC al 7 de dic., 00:00 UTC. ¡Reclama tus hitos antes de que termine!", "En las compras reembolsadas se retirará el reembolso correspondiente."]),
"id": dict(
 t="Rabat Black Friday Toko Web – Hingga 20%!",
 g="Komandan,",
 i="Rabat Black Friday Toko Web telah dimulai! Hingga 7 Desember, 00:00 (UTC), setiap Batang Emas yang kamu beli di Toko Web akan menambah progres rabatmu. Capai target untuk klaim Batang Emas bonus – rabat hingga 20% (lihat detail di halaman Toko Web)!",
 l=">> Buka Toko Web",
 h="Cara ikut serta:",
 s=["Beli Batang Emas di Toko Web.", "Klaim hadiah target di halaman Toko Web.", "Hadiah dikirim ke surat dalam game."],
 n="Catatan: Hanya Batang Emas dasar dari setiap pembelian yang dihitung (Batang Emas bonus tidak dihitung). Jangan lupa klaim hadiahmu sebelum event berakhir.",
 pt="RABAT BLACK FRIDAY TOKO WEB – HINGGA 20%",
 pi="Komandan, hingga 7 Desember, 00:00 UTC, setiap Batang Emas yang dibeli di Toko Web resmi dihitung untuk Rabat Black Friday – makin banyak top up, makin banyak Batang Emas bonus yang kembali, hingga 20% (lihat detail di halaman Toko Web)!",
 m="Target rabat (Batang Emas dasar dibeli → Batang Emas bonus)",
 tot="Capai semua target untuk total {} Batang Emas bonus!",
 j="Cara ikut serta",
 js=["Buka Toko Web: {url} (atau ketuk \"Dapatkan\" di samping Batang Emas dalam game untuk langsung masuk, sudah login)", "Login dengan ID Karakter dan nama dalam game.", "Beli Batang Emas dan klaim setiap target di panel rabat.", "Hadiah masuk ke surat dalam game."],
 nh="Catatan",
 ns=["Hanya Batang Emas dasar yang dihitung; Batang Emas bonus dari pembelian tidak dihitung.", "Periode: 23 Nov, 00:00 UTC – 7 Des, 00:00 UTC. Klaim target sebelum berakhir!", "Rabat dari pembelian yang di-refund akan ditarik kembali."]),
"th": dict(
 t="คืนเงิน Black Friday ร้านค้าเว็บ – สูงสุด 20%!",
 g="ถึงผู้บัญชาการ",
 i="กิจกรรมคืนเงิน Black Friday ร้านค้าเว็บเริ่มแล้ว! ตั้งแต่วันนี้ถึง 7 ธ.ค. เวลา 00:00 (UTC) แท่งทองทุกแท่งที่ซื้อจากร้านค้าเว็บจะนับเป็นความคืบหน้าการคืนเงิน ทำครบเป้าหมายเพื่อรับแท่งทองโบนัส คืนสูงสุด 20% (ดูรายละเอียดในหน้าร้านค้าเว็บ)!",
 l=">> ไปที่ร้านค้าเว็บ",
 h="วิธีเข้าร่วม:",
 s=["ซื้อแท่งทองที่ร้านค้าเว็บ", "รับรางวัลเป้าหมายในหน้าร้านค้าเว็บ", "รางวัลจะถูกส่งไปยังจดหมายในเกม"],
 n="หมายเหตุ: นับเฉพาะแท่งทองพื้นฐานของการซื้อแต่ละครั้ง (ไม่นับแท่งทองโบนัส) อย่าลืมรับรางวัลก่อนกิจกรรมสิ้นสุด",
 pt="คืนเงิน BLACK FRIDAY ร้านค้าเว็บ – สูงสุด 20%",
 pi="ผู้บัญชาการทุกท่าน ตั้งแต่วันนี้ถึง 7 ธ.ค. เวลา 00:00 UTC แท่งทองที่ซื้อจากร้านค้าเว็บทางการจะนับรวมในกิจกรรมคืนเงิน Black Friday ยิ่งเติมมากยิ่งได้แท่งทองโบนัสคืนมาก สูงสุด 20% (ดูรายละเอียดในหน้าร้านค้าเว็บ)!",
 m="เป้าหมายการคืนเงิน (แท่งทองพื้นฐานที่ซื้อ → แท่งทองโบนัส)",
 tot="ทำครบทุกเป้าหมายรับแท่งทองโบนัสรวม {} แท่ง!",
 j="วิธีเข้าร่วม",
 js=["เปิดร้านค้าเว็บ: {url} (หรือแตะ \"รับเดี๋ยวนี้\" ข้างแท่งทองในเกมเพื่อเข้าโดยตรง ล็อกอินให้อัตโนมัติ)", "ล็อกอินด้วย ID ตัวละครและชื่อในเกม", "ซื้อแท่งทองและรับรางวัลแต่ละเป้าหมายในแผงคืนเงิน", "รางวัลจะส่งไปยังจดหมายในเกม"],
 nh="หมายเหตุ",
 ns=["นับเฉพาะแท่งทองพื้นฐาน ไม่นับแท่งทองโบนัสที่ได้จากการซื้อ", "ระยะเวลา: 23 พ.ย. 00:00 UTC – 7 ธ.ค. 00:00 UTC รับรางวัลก่อนสิ้นสุดกิจกรรม!", "การซื้อที่ได้รับเงินคืนจะถูกเรียกคืนรางวัลคืนเงินที่เกี่ยวข้อง"]),
"tr": dict(
 t="Black Friday Web Mağazası İadesi – %20'ye Varan!",
 g="Komutan,",
 i="Black Friday Web Mağazası İadesi başladı! 7 Aralık 00:00'a (UTC) kadar Web Mağazası'ndan aldığın her Altın Çubuk iade ilerlemene eklenir. Hedeflere ulaşarak bonus Altın Çubuk kazan – %20'ye varan iade (ayrıntılar Web Mağazası sayfasında)!",
 l=">> Web Mağazası'nı Aç",
 h="Nasıl katılırsın:",
 s=["Web Mağazası'ndan Altın Çubuk satın al.", "Hedef ödüllerini Web Mağazası sayfasından al.", "Ödüller oyun içi postana gönderilir."],
 n="Not: İlerlemeye yalnızca her satın alımdaki temel Altın Çubuklar sayılır (bonus Altın Çubuklar sayılmaz). Ödüllerini etkinlik bitmeden almayı unutma.",
 pt="BLACK FRIDAY WEB MAĞAZASI İADESİ – %20'YE VARAN",
 pi="Komutanlar, 7 Aralık 00:00 UTC'ye kadar resmi Web Mağazası'ndan alınan her Altın Çubuk Black Friday İadesi'ne sayılır – ne kadar çok yüklersen o kadar çok bonus Altın Çubuk geri alırsın, %20'ye kadar (ayrıntılar Web Mağazası sayfasında)!",
 m="İade hedefleri (alınan temel Altın Çubuk → bonus Altın Çubuk)",
 tot="Tüm hedefleri tamamla, toplam {} bonus Altın Çubuk kazan!",
 j="Nasıl katılırsın",
 js=["Web Mağazası'nı aç: {url} (veya oyunda Altın Çubuk yanındaki \"Hemen Al\"a dokunarak doğrudan, giriş yapılmış şekilde geç)", "Karakter ID'n ve oyun içi adınla giriş yap.", "Altın Çubuk satın al ve iade panelinden her hedefi al.", "Ödüller oyun içi postana gelir."],
 nh="Notlar",
 ns=["Yalnızca temel Altın Çubuklar sayılır; satın alımla gelen bonus Altın Çubuklar sayılmaz.", "Süre: 23 Kas 00:00 UTC – 7 Ara 00:00 UTC. Hedeflerini bitmeden al!", "İade edilen satın alımların bonusu geri alınır."]),
"po": dict(
 t="Reembolso de Black Friday na Loja Web – Até 20%!",
 g="Comandante,",
 i="O Reembolso de Black Friday na Loja Web começou! Até 7 de dezembro, 00:00 (UTC), cada Barra de Ouro comprada na Loja Web conta para o seu progresso de reembolso. Alcance marcos para resgatar Barras de Ouro bônus – até 20% de volta (veja os detalhes na página da Loja Web)!",
 l=">> Abrir a Loja Web",
 h="Como participar:",
 s=["Compre Barras de Ouro na Loja Web.", "Resgate as recompensas de cada marco na página da Loja Web.", "As recompensas são enviadas para o seu correio no jogo."],
 n="Observação: só contam as Barras de Ouro base de cada compra (Barras de Ouro bônus não contam). Lembre-se de resgatar suas recompensas antes do fim do evento.",
 pt="REEMBOLSO DE BLACK FRIDAY NA LOJA WEB – ATÉ 20%",
 pi="Comandantes, até 7 de dezembro, 00:00 UTC, cada Barra de Ouro comprada na Loja Web oficial conta para o Reembolso de Black Friday – quanto mais recarregar, mais Barras de Ouro bônus receberá de volta, até 20% (veja os detalhes na página da Loja Web)!",
 m="Marcos de reembolso (Barras de Ouro base compradas → Barras de Ouro bônus)",
 tot="Complete todos os marcos e ganhe {} Barras de Ouro bônus no total!",
 j="Como participar",
 js=["Abra a Loja Web: {url} (ou toque em \"Obter Agora\" ao lado das Barras de Ouro no jogo para entrar direto, já conectado)", "Entre com seu ID de Personagem e nome no jogo.", "Compre Barras de Ouro e resgate cada marco no painel de reembolso.", "As recompensas chegam ao seu correio no jogo."],
 nh="Observações",
 ns=["Só contam as Barras de Ouro base; as bônus incluídas na compra não contam.", "Período: 23 de nov., 00:00 UTC – 7 de dez., 00:00 UTC. Resgate seus marcos antes do fim!", "Compras reembolsadas terão o reembolso bônus recuperado."]),
"it": dict(
 t="Rimborso Black Friday del Negozio Web – Fino al 20%!",
 g="Comandante,",
 i="Il Rimborso Black Friday del Negozio Web è attivo! Fino al 7 dicembre, ore 00:00 (UTC), ogni Barra d'Oro acquistata nel Negozio Web conta per i tuoi progressi di rimborso. Raggiungi i traguardi per riscattare Barre d'Oro bonus – fino al 20% indietro (dettagli nella pagina del Negozio Web)!",
 l=">> Apri il Negozio Web",
 h="Come partecipare:",
 s=["Acquista Barre d'Oro nel Negozio Web.", "Riscatta le ricompense dei traguardi nella pagina del Negozio Web.", "Le ricompense arrivano nella posta di gioco."],
 n="Nota: contano solo le Barre d'Oro base di ogni acquisto (le Barre d'Oro bonus non contano). Ricorda di riscattare le ricompense prima della fine dell'evento.",
 pt="RIMBORSO BLACK FRIDAY DEL NEGOZIO WEB – FINO AL 20%",
 pi="Comandanti, fino al 7 dicembre, ore 00:00 UTC, ogni Barra d'Oro acquistata nel Negozio Web ufficiale conta per il Rimborso Black Friday – più ricaricate, più Barre d'Oro bonus ricevete, fino al 20% (dettagli nella pagina del Negozio Web)!",
 m="Traguardi di rimborso (Barre d'Oro base acquistate → Barre d'Oro bonus)",
 tot="Completa tutti i traguardi per un totale di {} Barre d'Oro bonus!",
 j="Come partecipare",
 js=["Apri il Negozio Web: {url} (oppure tocca \"Ottieni Ora\" accanto alle Barre d'Oro nel gioco per entrare direttamente, già connesso)", "Accedi con l'ID personaggio e il nome di gioco.", "Acquista Barre d'Oro e riscatta ogni traguardo nel pannello rimborso.", "Le ricompense arrivano nella posta di gioco."],
 nh="Note",
 ns=["Contano solo le Barre d'Oro base; quelle bonus incluse nell'acquisto non contano.", "Periodo: 23 nov, 00:00 UTC – 7 dic, 00:00 UTC. Riscatta i traguardi prima della fine!", "Per gli acquisti rimborsati, il rimborso bonus verrà recuperato."]),
"pls": dict(
 t="Black Friday: zwrot w Sklepie Web – do 20%!",
 g="Dowódco,",
 i="Black Friday: zwrot w Sklepie Web już trwa! Do 7 grudnia, 00:00 (UTC), każda Złota Sztabka kupiona w Sklepie Web zwiększa Twój postęp zwrotu. Osiągaj progi i odbieraj dodatkowe Złote Sztabki – do 20% zwrotu (szczegóły na stronie Sklepu Web)!",
 l=">> Otwórz Sklep Web",
 h="Jak wziąć udział:",
 s=["Kupuj Złote Sztabki w Sklepie Web.", "Odbieraj nagrody za progi na stronie Sklepu Web.", "Nagrody trafiają do poczty w grze."],
 n="Uwaga: do postępu liczą się tylko podstawowe Złote Sztabki z zakupu (bonusowe się nie liczą). Pamiętaj, by odebrać nagrody przed końcem wydarzenia.",
 pt="BLACK FRIDAY: ZWROT W SKLEPIE WEB – DO 20%",
 pi="Dowódcy, do 7 grudnia, 00:00 UTC, każda Złota Sztabka kupiona w oficjalnym Sklepie Web liczy się do zwrotu Black Friday – im więcej doładujesz, tym więcej dodatkowych Złotych Sztabek odzyskasz, do 20% (szczegóły na stronie Sklepu Web)!",
 m="Progi zwrotu (kupione podstawowe Złote Sztabki → dodatkowe Złote Sztabki)",
 tot="Osiągnij wszystkie progi i zdobądź łącznie {} dodatkowych Złotych Sztabek!",
 j="Jak wziąć udział",
 js=["Otwórz Sklep Web: {url} (lub stuknij „Zdobądź Teraz” obok Złotych Sztabek w grze, by wejść bezpośrednio, już zalogowanym)", "Zaloguj się ID postaci i nazwą z gry.", "Kupuj Złote Sztabki i odbieraj każdy próg w panelu zwrotu.", "Nagrody trafiają do poczty w grze."],
 nh="Uwagi",
 ns=["Liczą się tylko podstawowe Złote Sztabki; bonusowe sztabki z zakupu się nie liczą.", "Okres: 23 lis, 00:00 UTC – 7 gru, 00:00 UTC. Odbierz progi przed końcem!", "W przypadku zwrotu płatności przyznany zwrot zostanie odebrany."]),
}

def mail_body(d):
    steps = "\n".join(f"{k}. {s}" for k, s in enumerate(d["s"], 1))
    return f"{d['g']}\n\n{d['i']}\n\n{LINK.format(d['l'])}\n\n{d['h']}\n{steps}\n\n{d['n']}"

def post(d):
    ms = "\n".join(f"• {t:,} → +{r:,}" for t, r in TIERS)
    js = "\n".join(f"{k}. {s.format(url=WEB_URL)}" for k, s in enumerate(d["js"], 1))
    ns = "\n".join(f"• {s}" for s in d["ns"])
    return (f"🖤 {d['pt']} 🖤\n\n{d['pi']}\n\n💰 {d['m']}\n{ms}\n{d['tot'].format(f'{TOTAL:,}')}\n\n"
            f"🛒 {d['j']}\n{js}\n\n📌 {d['nh']}\n{ns}")

if __name__ == "__main__":
    for c, d in L.items():
        assert "20" in d["t"] and "20" in d["i"] and "20" in d["pi"], c
    content = {c: {"title": d["t"], "body": mail_body(d)} for c, d in L.items()}
    json.dump(content, open(os.path.join(HERE, "mail_content.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_multilang_mail(os.path.join(HERE, "多语言邮件_黑五OAP.csv"), {c: (v["title"], v["body"]) for c, v in content.items()})
    with open(os.path.join(HERE, "社区帖_多语言.md"), "w", encoding="utf-8") as f:
        f.write("# 黑五 OAP 网页累充 社区帖（15 语，build_promo_i18n.py 生成，勿手改）\n\n")
        for c, d in L.items():
            f.write(f"## {c}\n\n```\n{post(d)}\n```\n\n")
    print("langs:", len(L), list(L))

# ---- 社区帖 HTML（带配图，图片 base64 内嵌，单文件可转发）----
IMG_DIR = os.path.join(HERE, "..", "头图")
IMG = {"en": "B_黑五返金砖头图_20%_EN_1212.png", "cn": "B_黑五返金砖头图_20%_CN_1212.png"}
IMG_DEFAULT = "B_黑五返金砖头图_1212.png"   # 其余语种用无字版，避免外语字样
NAMES = {"en":"English","cn":"简体中文","zh":"繁體中文","fr":"Français","de":"Deutsch","ru":"Русский","jp":"日本語","kr":"한국어","sp":"Español","id":"Bahasa Indonesia","th":"ไทย","tr":"Türkçe","po":"Português","it":"Italiano","pls":"Polski"}

def build_html():
    import base64, html, io as _io
    from PIL import Image
    outdir = os.path.join(HERE, "社区帖配图"); os.makedirs(outdir, exist_ok=True)
    cache = {}
    def img_uri(c):
        fn = IMG.get(c, IMG_DEFAULT)
        if fn not in cache:
            im = Image.open(os.path.join(IMG_DIR, fn)).convert("RGB")
            buf = _io.BytesIO(); im.save(buf, "JPEG", quality=85, optimize=True)
            cache[fn] = buf.getvalue()
        open(os.path.join(outdir, f"黑五网页返利_{c}.jpg"), "wb").write(cache[fn])
        return "data:image/jpeg;base64," + base64.b64encode(cache[fn]).decode()
    nav = "".join(f'<a href="#{c}">{NAMES[c]}</a>' for c in L)
    cards = "".join(
        f'<section id="{c}"><h2>{NAMES[c]} <small>{c}</small><button onclick="cp(this)">复制文字</button></h2>'
        f'<img src="{img_uri(c)}" alt="Black Friday Web Store Rebate"><pre>{html.escape(post(d))}</pre></section>' for c, d in L.items())
    page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>黑五网页返利社区帖</title>
<style>:root{{--bg:#f6f6f4;--card:#fff;--fg:#1d1d1f;--mut:#777;--acc:#2050ff}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151517;--card:#1f1f22;--fg:#eee;--mut:#999;--acc:#7c9bff}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 system-ui,sans-serif}}
header{{position:sticky;top:0;z-index:1;background:var(--bg);padding:12px 16px;border-bottom:1px solid #8883}}
h1{{font-size:18px;margin:0 0 4px}} .tip{{color:var(--mut);font-size:12px;margin:0 0 6px}}
nav a{{color:var(--acc);margin-right:12px;text-decoration:none;font-size:13px;white-space:nowrap;display:inline-block}}
main{{max-width:820px;margin:0 auto;padding:16px}} section{{background:var(--card);border-radius:10px;padding:12px 16px;margin:14px 0;scroll-margin-top:120px}}
h2{{font-size:16px;margin:4px 0 8px;display:flex;gap:8px;align-items:center}} small{{color:var(--mut);font-weight:400}}
button{{margin-left:auto;border:1px solid var(--acc);color:var(--acc);background:none;border-radius:6px;padding:2px 10px;cursor:pointer}}
img{{width:100%;height:auto;border-radius:8px;display:block;margin:0 0 10px}}
pre{{white-space:pre-wrap;word-break:break-word;font:14px/1.65 system-ui,sans-serif;margin:0}}</style></head>
<body><header><h1>黑五网页充值返利 · 社区帖（{len(L)} 语）</h1><p class="tip">配图：右键另存，或直接用同目录「社区帖配图」文件夹里对应语言的 jpg。</p><nav>{nav}</nav></header><main>{cards}</main>
<script>function cp(b){{navigator.clipboard.writeText(b.closest('section').querySelector('pre').innerText);b.textContent='已复制';setTimeout(()=>b.textContent='复制文字',1200)}}</script></body></html>"""
    open(os.path.join(HERE, "社区帖_多语言.html"), "w", encoding="utf-8").write(page)

if __name__ == "__main__":
    build_html()
    print("html ok")
