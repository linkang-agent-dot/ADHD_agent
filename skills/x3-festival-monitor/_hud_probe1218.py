import x3_xmas_daily as x
for d,e in [('2026-12-17','2026-12-18'),('2026-11-15','2026-11-16')]:
 try:
  print(x.query(f"""select control_id,count(distinct user_id) n, max(created_at) t from v1090.ods_pb_user_click where partition_date between '{d}' and '{e}' and regexp_like(control_id,'^UI_ActvGroup_[0-9]+_hud_cli$') group by 1 order by 2 desc limit 10"""),flush=True)
 except Exception as exc:print(type(exc).__name__)
