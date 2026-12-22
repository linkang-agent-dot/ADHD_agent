"""Append only missing dig-parent keys, preserving all existing Text bytes."""
import argparse
import csv
import io
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    p = args.repo / 'gdconfig/tsv/i18n/Text__Text.tsv'
    if not p.is_file():
        raise FileNotFoundError(p)
    raw = p.read_bytes()
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), delimiter='\t'))
    langs = rows[0][3:19]
    lookup = {key: row for row in rows[4:] if row for key in row[0].split('|')}
    keys = ['TXT_ActvOnline_ActvName_108502', 'TXT_ActvOnline_ActvDesc_108502']
    if any(key in lookup for key in keys):
        raise ValueError('Keys already exist; review rather than overwrite')
    title = lookup['TXT_Abyss_Title'][3:19]
    desc = {
        'cn': '潜入深渊海底，消耗打捞铲挖开地块，把埋藏的深渊秘宝完整挖出即可通关；每消耗1个打捞铲还能为「深渊加冕」排行榜积1分！',
        'en': 'Dive into the abyss and spend Salvage Shovels to uncover tiles. Fully uncover the buried treasure to clear the stage. Each Salvage Shovel spent also earns 1 point on the Abyssal Coronation leaderboard!',
        'sp': 'Sumérgete en el abismo y gasta Palas de Rescate para descubrir casillas. Desentierra todo el tesoro para superar la fase. ¡Cada Pala de Rescate gastada también otorga 1 punto en la clasificación de Coronación abisal!',
        'fr': "Plongez dans l'abîme et utilisez des Pelles de Récupération pour découvrir les cases. Déterrez entièrement le trésor pour terminer le niveau. Chaque Pelle de Récupération utilisée rapporte aussi 1 point au classement du Couronnement abyssal !",
        'id': 'Selami jurang dan gunakan Sekop Salvage untuk membuka petak. Temukan seluruh harta yang terkubur untuk menyelesaikan tahap. Setiap 1 Sekop Salvage yang digunakan juga memberi 1 poin di papan peringkat Penobatan Jurang!',
        'de': 'Tauche in den Abgrund und verbrauche Bergungsschaufeln, um Felder aufzudecken. Lege den vergrabenen Schatz vollständig frei, um die Stufe abzuschließen. Jede verbrauchte Bergungsschaufel bringt außerdem 1 Punkt in der Rangliste Krönung des Abgrunds!',
        'kr': '심해로 잠수해 인양 삽으로 칸을 파내세요. 묻힌 보물을 완전히 발굴하면 스테이지를 클리어합니다. 인양 삽 1개를 소모할 때마다 심연의 대관식 랭킹 점수도 1점 획득합니다!',
        'zh': '潛入深淵海底，消耗打撈鏟挖開地塊，把埋藏的深淵秘寶完整挖出即可通關；每消耗1個打撈鏟還能為「深淵加冕」排行榜積1分！',
        'ru': 'Погрузитесь в бездну и тратьте Лопаты подъёма, чтобы раскапывать клетки. Полностью раскопайте спрятанное сокровище, чтобы пройти этап. Каждая потраченная Лопата подъёма также даёт 1 очко в рейтинге «Коронация бездны»!',
        'ua': 'Пірніть у безодню й витрачайте Лопати підйому, щоб розкопувати клітинки. Повністю розкопайте схований скарб, щоб пройти етап. Кожна витрачена Лопата підйому також дає 1 очко в рейтингу «Коронація безодні»!',
        'jp': '深淵に潜り、サルベージシャベルを消費してマスを掘りましょう。埋もれた宝物をすべて掘り出すとステージクリアです。サルベージシャベルを1本消費するたびに「深淵の戴冠」ランキングでも1ポイント獲得できます！',
        'it': "Immergiti nell'abisso e usa le Pale di Recupero per scoprire le caselle. Porta alla luce l'intero tesoro sepolto per completare la fase. Ogni Pala di Recupero usata assegna anche 1 punto nella classifica di Incoronazione abissale!",
        'pl': 'Zanurkuj w otchłań i wydawaj Łopaty Wydobywcze, aby odkrywać pola. Odkop cały ukryty skarb, aby ukończyć etap. Każda wydana Łopata Wydobywcza daje też 1 punkt w rankingu Koronacji Otchłani!',
        'po': 'Mergulhe no abismo e use Pás de Resgate para descobrir casas. Desenterre todo o tesouro para concluir a fase. Cada Pá de Resgate usada também concede 1 ponto na classificação da Coroação abissal!',
        'tr': 'Uçuruma dal ve kareleri açmak için Kurtarma Küreklerini kullan. Aşamayı tamamlamak için gömülü hazinenin tamamını ortaya çıkar. Harcanan her Kurtarma Küreği, Uçurum Taç Giyme Töreni sıralamasında da 1 puan kazandırır!',
        'th': 'ดำดิ่งสู่ห้วงลึก ใช้พลั่วกู้ซากขุดเปิดช่อง ขุดสมบัติที่ฝังอยู่ให้ครบเพื่อผ่านด่าน พลั่วกู้ซากทุก 1 อันที่ใช้ยังมอบ 1 คะแนนในอันดับราชาภิเษกห้วงลึกด้วย!',
    }
    assert set(langs) == set(desc)
    new = [[keys[0], 'AI', '', *title], [keys[1], 'AI', '', *(desc[lang] for lang in langs)]]
    assert all(len(row) == 19 and all(row[3:19]) for row in new)
    text = io.StringIO(newline='')
    csv.writer(text, delimiter='\t', lineterminator='\n').writerows(new)
    append = text.getvalue().encode('utf-8')
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / '108502_父活动两键.tsv').write_bytes(append)
    (args.output / '108502_父活动两键.json').write_text(json.dumps(dict(zip(keys, [dict(zip(langs, title)), desc])), ensure_ascii=False, indent=2), encoding='utf-8')
    p.write_bytes(raw + (b'' if raw.endswith(b'\n') else b'\n') + append)
    assert p.read_bytes().startswith(raw)
    print('Appended exactly 2 keys x 16 languages; all existing bytes preserved')


if __name__ == '__main__':
    main()
