from pathlib import Path
p=Path(__file__).with_name('ss_pixel_v5_submit_01a1f316_20261120.py');code=p.read_text(encoding='utf-8-sig');old="E/'宿主源码/v5_冻结宿主.json'";assert code.count(old)==1;code=code.replace(old,"E/'宿主源码/v6r2_冻结宿主.json'");exec(compile(code,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
