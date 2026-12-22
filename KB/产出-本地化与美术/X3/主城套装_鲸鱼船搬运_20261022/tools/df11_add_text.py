# -*- coding: utf-8 -*-
# 鲸鱼船套装 i18n：插在 TXT_ShipSkinSuit_Name_1001 之后。列序 cn en sp fr id de kr zh ru ua jp it pl po tr th
import io
P = r"D:\tmp_whale\stage\gdconfig\tsv\i18n\Text__Text.tsv"
R = [
 ("TXT_ShipSkin_Name_31|TXT_UnitConfigTroop_Name_401028",
  ["灰鲸潜航号", "Grey Whale Diver", "Buceador Ballena Gris", "Plongeur Baleine Grise", "Penyelam Paus Abu", "Grauwal-Taucher", "회색고래 잠항선", "灰鯨潛航號", "Серый кит-подлодка", "Сірий кит-підводник", "灰鯨潜航号", "Sommergibile Balena Grigia", "Szary Wieloryb Nurek", "Mergulhador Baleia-Cinzenta", "Gri Balina Dalgıcı", "เรือดำน้ำวาฬเทา"]),
 ("TXT_ShipSkin_Name_32|TXT_UnitConfigTroop_Name_401029",
  ["至尊赤鲸潜航号", "Supreme Red Whale Diver", "Buceador Ballena Roja Supremo", "Plongeur Baleine Rouge Suprême", "Penyelam Paus Merah Agung", "Erhabener Rotwal-Taucher", "최상급 붉은고래 잠항선", "至尊赤鯨潛航號", "Высший красный кит-подлодка", "Верховний червоний кит-підводник", "至高の赤鯨潜航号", "Sommergibile Balena Rossa Supremo", "Najwyższy Czerwony Wieloryb Nurek", "Mergulhador Baleia-Vermelha Supremo", "Yüce Kızıl Balina Dalgıcı", "เรือดำน้ำวาฬแดงสูงสุด"]),
 ("TXT_ShipSkin_Name_33",
  ["刺豚护卫", "Pufferfish Escort", "Escolta de Peces Globo", "Escorte de Poissons-Globes", "Pengawal Ikan Buntal", "Kugelfisch-Eskorte", "복어 호위대", "刺豚護衛", "Эскорт иглобрюхов", "Ескорт риб-їжаків", "フグの護衛", "Scorta di Pesci Palla", "Eskorta Rozdymek", "Escolta de Baiacus", "Balon Balığı Muhafızları", "ผู้คุ้มกันปลาปักเป้า"]),
 ("TXT_ShipSkin_Name_34",
  ["蝠鲼风筝", "Manta Kite", "Cometa Manta", "Cerf-volant Raie Manta", "Layang-layang Pari Manta", "Mantadrachen", "만타 연", "蝠鱝風箏", "Воздушный змей-манта", "Повітряний змій-манта", "マンタの凧", "Aquilone Manta", "Latawiec Manta", "Pipa Manta", "Manta Uçurtması", "ว่าวกระเบนราหู"]),
 ("TXT_ShipSkin_Name_35",
  ["海豚逐浪", "Dolphin Surf", "Delfines entre Olas", "Dauphins dans les Vagues", "Lumba-lumba Pengejar Ombak", "Delfinbrandung", "파도 타는 돌고래", "海豚逐浪", "Дельфины на волнах", "Дельфіни на хвилях", "波乗りイルカ", "Delfini tra le Onde", "Delfiny na Falach", "Golfinhos nas Ondas", "Dalga Yunusları", "ฝูงโลมาโต้คลื่น"]),
 ("TXT_ShipSkin_Name_36|TXT_UnitConfigTroop_Name_401030",
  ["鲸歌巨舰", "Whalesong Leviathan", "Leviatán Canto de Ballena", "Léviathan Chant des Baleines", "Leviathan Nyanyian Paus", "Walgesang-Leviathan", "고래의 노래 거함", "鯨歌巨艦", "Левиафан песни китов", "Левіафан пісні китів", "鯨歌の巨艦", "Leviatano Canto di Balena", "Lewiatan Pieśni Wielorybów", "Leviatã Canto da Baleia", "Balina Şarkısı Leviathanı", "เรือยักษ์บทเพลงวาฬ"]),
 ("TXT_ShipSkinSuit_Name_1002",
  ["深海鲸歌", "Deep Sea Whalesong", "Canto de Ballena Abisal", "Chant des Baleines Abyssal", "Nyanyian Paus Laut Dalam", "Tiefsee-Walgesang", "심해의 고래 노래", "深海鯨歌", "Песнь китов глубин", "Пісня китів глибин", "深海の鯨歌", "Canto di Balena degli Abissi", "Pieśń Wielorybów Głębin", "Canto da Baleia das Profundezas", "Derin Deniz Balina Şarkısı", "บทเพลงวาฬใต้ทะเลลึก"]),
]
PERM = ["（永久）", " (Permanent)", " (Permanente)", " (Permanent)", " (Permanen)", " (Permanent)", "(영구)", "（永久）", " (навсегда)", " (назавжди)", "（永久）", " (Permanente)", " (Na stałe)", " (Permanente)", " (Kalıcı)", " (ถาวร)"]
for iid, src in zip(range(15173, 15178), R[:5]):
    R.append(("TXT_Item_Name_%d" % iid, [n + p for n, p in zip(src[1], PERM)]))
SUIT = R[6][1]
DESC = {
 15173: ["使用后可获得史诗级船只皮肤。「深海鲸歌」套装的基础船体，灰鲸潜艇在深海中安静巡航。",
         "Use to obtain an Epic ship skin. The base hull of the Deep Sea Whalesong suit: a grey whale submarine cruising quietly through the deep."],
 15174: ["使用后可获得传说级船只皮肤。「深海鲸歌」套装的高级船体，赤鲸潜艇满载金饰，劈波而行。",
         "Use to obtain a Legendary ship skin. The advanced hull of the Deep Sea Whalesong suit: a gold-trimmed red whale submarine cleaving the waves."],
 15175: ["使用后可获得「深海鲸歌」套装的翅膀部件，穿戴于套装船体之上。集齐全部部位并穿戴可激活套装。",
         "Use to obtain the Wing part of the Deep Sea Whalesong suit, worn on the suit hull. Collect and equip all parts to activate the suit."],
 15176: ["使用后可获得「深海鲸歌」套装的炮台部件，穿戴于套装船体之上。集齐全部部位并穿戴可激活套装。",
         "Use to obtain the Cannon part of the Deep Sea Whalesong suit, worn on the suit hull. Collect and equip all parts to activate the suit."],
 15177: ["使用后可获得「深海鲸歌」套装的特效部件，穿戴于套装船体之上。集齐全部部位并穿戴可激活套装。",
         "Use to obtain the Effect part of the Deep Sea Whalesong suit, worn on the suit hull. Collect and equip all parts to activate the suit."],
}
# 其余语言的描述：按「部位 + 套装名」模板生成
PART = {15175: "wing", 15176: "cannon", 15177: "effect"}
T_PART = {  # sp fr id de kr zh ru ua jp it pl po tr th
 "tpl": ["Úsalo para obtener la pieza de {p} del conjunto {s}, que se equipa sobre el casco del conjunto. Reúne y equipa todas las piezas para activar el conjunto.",
         "Utilisez pour obtenir la pièce {p} de l'ensemble {s}, portée sur la coque de l'ensemble. Réunissez et équipez toutes les pièces pour activer l'ensemble.",
         "Gunakan untuk mendapatkan bagian {p} dari set {s}, dipasang pada lambung set. Kumpulkan dan pasang semua bagian untuk mengaktifkan set.",
         "Verwenden, um das {p}-Teil des Sets {s} zu erhalten, das auf dem Set-Rumpf getragen wird. Sammle und rüste alle Teile aus, um das Set zu aktivieren.",
         "사용 시 「{s}」 세트의 {p} 부품을 획득합니다. 세트 선체 위에 장착하며, 모든 부위를 모아 장착하면 세트가 활성화됩니다.",
         "使用後可獲得「{s}」套裝的{p}部件，穿戴於套裝船體之上。集齊全部部位並穿戴可啟動套裝。",
         "Используйте, чтобы получить деталь «{p}» набора «{s}», надеваемую на корпус набора. Соберите и наденьте все детали, чтобы активировать набор.",
         "Використайте, щоб отримати деталь «{p}» набору «{s}», що вдягається на корпус набору. Зберіть і вдягніть усі деталі, щоб активувати набір.",
         "使用すると「{s}」セットの{p}パーツを獲得。セットの船体に装着します。全部位を集めて装着するとセットが有効になります。",
         "Usa per ottenere la parte {p} del set {s}, indossata sullo scafo del set. Raccogli ed equipaggia tutte le parti per attivare il set.",
         "Użyj, aby otrzymać część {p} zestawu {s}, zakładaną na kadłub zestawu. Zbierz i załóż wszystkie części, aby aktywować zestaw.",
         "Use para obter a peça de {p} do conjunto {s}, equipada sobre o casco do conjunto. Reúna e equipe todas as peças para ativar o conjunto.",
         "Kullanarak {s} setinin {p} parçasını elde edin; set gövdesinin üzerine giyilir. Seti etkinleştirmek için tüm parçaları toplayıp kuşanın.",
         "ใช้เพื่อรับชิ้นส่วน{p}ของชุด {s} สวมบนตัวเรือของชุด สะสมและสวมใส่ทุกชิ้นเพื่อเปิดใช้งานชุด"],
 "wing":   ["Ala", "Aile", "Sayap", "Flügel", "날개", "翅膀", "Крылья", "Крила", "翼", "Ala", "Skrzydła", "Asa", "Kanat", "ปีก"],
 "cannon": ["Cañón", "Canon", "Meriam", "Kanonen", "포대", "炮台", "Орудие", "Гармата", "砲台", "Cannone", "Działo", "Canhão", "Top", "ปืนใหญ่"],
 "effect": ["Efecto", "Effet", "Efek", "Effekt", "효과", "特效", "Эффект", "Ефект", "エフェクト", "Effetto", "Efekt", "Efeito", "Efekt", "เอฟเฟกต์"],
}
HULL = {  # 15173 基础 / 15174 高级：sp..th
 15173: ["Úsalo para obtener un aspecto de barco Épico. El casco base del conjunto {s}: un submarino ballena gris que navega en silencio por las profundidades.",
         "Utilisez pour obtenir une apparence de navire Épique. La coque de base de l'ensemble {s} : un sous-marin baleine grise croisant en silence dans les profondeurs.",
         "Gunakan untuk mendapatkan skin kapal Epik. Lambung dasar set {s}: kapal selam paus abu-abu yang berlayar tenang di laut dalam.",
         "Verwenden, um einen epischen Schiffsskin zu erhalten. Der Basisrumpf des Sets {s}: ein Grauwal-U-Boot, das lautlos durch die Tiefe gleitet.",
         "사용 시 영웅 등급 선박 스킨을 획득합니다. 「{s}」 세트의 기본 선체로, 회색고래 잠수함이 심해를 조용히 항해합니다.",
         "使用後可獲得史詩級船隻造型。「{s}」套裝的基礎船體，灰鯨潛艇在深海中安靜巡航。",
         "Используйте, чтобы получить эпический облик корабля. Базовый корпус набора «{s}»: подлодка-серый кит, бесшумно скользящая в глубине.",
         "Використайте, щоб отримати епічний вигляд корабля. Базовий корпус набору «{s}»: підводний човен-сірий кит, що безшумно пливе в глибині.",
         "使用するとエピック船スキンを獲得。「{s}」セットの基本船体。灰色の鯨潜水艇が深海を静かに航行する。",
         "Usa per ottenere una skin nave Epica. Lo scafo base del set {s}: un sottomarino balena grigia che naviga silenzioso negli abissi.",
         "Użyj, aby otrzymać epicki wygląd statku. Podstawowy kadłub zestawu {s}: łódź podwodna-szary wieloryb, sunąca cicho w głębinach.",
         "Use para obter uma aparência de navio Épica. O casco base do conjunto {s}: um submarino baleia-cinzenta navegando em silêncio pelas profundezas.",
         "Kullanarak Destansı bir gemi görünümü elde edin. {s} setinin temel gövdesi: derinlerde sessizce süzülen gri balina denizaltısı.",
         "ใช้เพื่อรับสกินเรือระดับมหากาพย์ ตัวเรือพื้นฐานของชุด {s} เรือดำน้ำวาฬเทาที่ล่องอย่างเงียบเชียบในทะเลลึก"],
 15174: ["Úsalo para obtener un aspecto de barco Legendario. El casco avanzado del conjunto {s}: un submarino ballena roja adornado en oro que surca las olas.",
         "Utilisez pour obtenir une apparence de navire Légendaire. La coque avancée de l'ensemble {s} : un sous-marin baleine rouge orné d'or fendant les flots.",
         "Gunakan untuk mendapatkan skin kapal Legendaris. Lambung lanjutan set {s}: kapal selam paus merah berhias emas yang membelah ombak.",
         "Verwenden, um einen legendären Schiffsskin zu erhalten. Der fortgeschrittene Rumpf des Sets {s}: ein goldverziertes Rotwal-U-Boot, das die Wellen teilt.",
         "사용 시 전설 등급 선박 스킨을 획득합니다. 「{s}」 세트의 고급 선체로, 금장식을 두른 붉은고래 잠수함이 파도를 가릅니다.",
         "使用後可獲得傳說級船隻造型。「{s}」套裝的高級船體，赤鯨潛艇滿載金飾，劈波而行。",
         "Используйте, чтобы получить легендарный облик корабля. Улучшенный корпус набора «{s}»: подлодка-красный кит с золотой отделкой, рассекающая волны.",
         "Використайте, щоб отримати легендарний вигляд корабля. Покращений корпус набору «{s}»: підводний човен-червоний кит із золотим оздобленням, що розтинає хвилі.",
         "使用するとレジェンド船スキンを獲得。「{s}」セットの上級船体。金の装飾をまとった赤い鯨潜水艇が波を切り裂く。",
         "Usa per ottenere una skin nave Leggendaria. Lo scafo avanzato del set {s}: un sottomarino balena rossa ornato d'oro che fende le onde.",
         "Użyj, aby otrzymać legendarny wygląd statku. Zaawansowany kadłub zestawu {s}: zdobiona złotem łódź podwodna-czerwony wieloryb, tnąca fale.",
         "Use para obter uma aparência de navio Lendária. O casco avançado do conjunto {s}: um submarino baleia-vermelha adornado em ouro cortando as ondas.",
         "Kullanarak Efsanevi bir gemi görünümü elde edin. {s} setinin gelişmiş gövdesi: dalgaları yaran altın süslemeli kızıl balina denizaltısı.",
         "ใช้เพื่อรับสกินเรือระดับตำนาน ตัวเรือขั้นสูงของชุด {s} เรือดำน้ำวาฬแดงประดับทองที่ฝ่าคลื่นไป"],
}
for iid in range(15173, 15178):
    cn, en = DESC[iid]
    s = SUIT[2:]  # sp..th 对应 SUIT 下标 2..15
    if iid in HULL:
        rest = [HULL[iid][k].format(s=s[k]) for k in range(14)]
    else:
        rest = [T_PART["tpl"][k].format(p=T_PART[PART[iid]][k], s=s[k]) for k in range(14)]
    R.append(("TXT_Item_Desc_%d" % iid, [cn, en] + rest))
OBT = ["深海鲸歌套装活动获取", "Obtained from the Deep Sea Whalesong suit event", "Se obtiene en el evento del conjunto Canto de Ballena Abisal",
       "Obtenu lors de l'événement de l'ensemble Chant des Baleines Abyssal", "Didapat dari event set Nyanyian Paus Laut Dalam",
       "Erhältlich im Event zum Set Tiefsee-Walgesang", "「심해의 고래 노래」 세트 이벤트에서 획득", "深海鯨歌套裝活動獲取",
       "Можно получить в событии набора «Песнь китов глубин»", "Можна отримати в події набору «Пісня китів глибин»",
       "「深海の鯨歌」セットイベントで入手", "Si ottiene dall'evento del set Canto di Balena degli Abissi",
       "Do zdobycia w wydarzeniu zestawu Pieśń Wielorybów Głębin", "Obtido no evento do conjunto Canto da Baleia das Profundezas",
       "Derin Deniz Balina Şarkısı seti etkinliğinden elde edilir", "ได้รับจากกิจกรรมชุดบทเพลงวาฬใต้ทะเลลึก"]
R.append(("|".join("TXT_Item_ObtainTips_%d" % i for i in range(15173, 15178)), OBT))

raw = io.open(P, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in raw[:2000] else "\n"
lines = raw.split(nl)
keys = set()
for l in lines:
    for k in l.split("\t", 1)[0].split("|"): keys.add(k)
out = []
for k, v in R:
    assert len(v) == 16, (k, len(v))
    for kk in k.split("|"): assert kk not in keys, "key 已存在: " + kk
    assert all(x and "\t" not in x and "\n" not in x for x in v), k
    out.append("\t".join([k, "AI", ""] + v + [""] * 9))
idx = [i for i, l in enumerate(lines) if l.startswith("TXT_ShipSkinSuit_Name_1001\t")]
assert len(idx) == 1
ref = lines[idx[0]].count("\t")
assert all(o.count("\t") == ref for o in out), (ref, [o.count("\t") for o in out])
lines[idx[0] + 1:idx[0] + 1] = out
io.open(P, "w", encoding="utf-8", newline="").write(nl.join(lines))
print("inserted", len(out), "rows after line", idx[0] + 1, "nl=", repr(nl), "cols=", ref + 1)
