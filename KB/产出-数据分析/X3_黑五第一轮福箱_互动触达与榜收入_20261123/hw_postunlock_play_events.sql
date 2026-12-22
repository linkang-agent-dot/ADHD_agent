SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.urlPath') path
    FROM iceberg.v1090.ods_pb_client_application_log
    WHERE partition_date='2026-10-26' AND created_at>=TIMESTAMP '2026-10-26 08:00:00'
      AND created_at<TIMESTAMP '2026-10-26 16:00:00' AND user_id IN ('934998','1786382','2234406','1743167','1870542','2020305','714451','2475733','1717540','2078193','1071984','1859440','2542610','2117087','801766','1888418','2439630','2057299','1766059','2090027','2362928','1796061','2687808','2547483','2721153','2699249','691897','663559','2193556','2196732','2458023','1941286','1829344','2008331','1893297','2523272','2105947','1799726','2380426','2288151','2746561','1282444','1687265','2758073','1827009','1735705','1800625','2260735','1676247','2754735','1791232')
      AND event_name='Video_PlaySuccess'
      AND json_extract_scalar(json_attrs,'$.urlPath') LIKE '%HeroClubVideo/%104203_interact_%'
    ORDER BY user_id,created_at