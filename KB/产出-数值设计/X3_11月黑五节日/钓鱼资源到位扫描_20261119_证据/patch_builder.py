from pathlib import Path
p=Path(__file__).parent/'build_report.py';s=p.read_text(encoding='utf-8-sig').replace('208','233');s=s.replace("keys(lambda k:'Fishing' in k and ('Audio' in k or 'Sound' in k or k.startswith('DK_snd')))", "[r['Asset'] for r in D['df']['selected_tables']['Audio__AudioList'].values()]");s=s.replace("note='按FishingGameAudio及相关音频代码逐条核；", "note='AudioConst 100144—100168→AudioList→25个声音DK逐条核；")
p.write_text(s,encoding='utf-8')
