from get import *
for name,f,s,cfg in [('bf','黑五','11-23',108502),('an','周年','09-28',108501)]:
 w=where(f,s,7)
 run(name+'lv',f"""select user_id uid,min(date(created_at-interval '8' hour)) firstplay,min(if(try_cast(json_extract_scalar(attribute1,'$.levelId') as integer)>=16,date(created_at-interval '8' hour),null)) reach,max(try_cast(json_extract_scalar(attribute1,'$.levelId') as integer)) lv from v1090.ods_user_activity where {w} and activity_type='19' and json_extract_scalar(attribute1,'$.activityCfgID')='{cfg}' group by 1""")
