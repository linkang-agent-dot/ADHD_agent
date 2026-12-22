SELECT user_id,created_at,json_extract_scalar(json_attrs,'$.urlPath') path
    FROM iceberg.v1090.ods_pb_client_application_log
    WHERE partition_date='2026-11-23' AND created_at>=TIMESTAMP '2026-11-23 08:00:00'
      AND created_at<TIMESTAMP '2026-11-23 16:00:00' AND user_id IN ('2439630','2744507','1719194','2117087','1044041','2290109','2234406','934998','2747864','1859440','1717540','922506','1888418','2011041','2742497','2475733','2788609','2699249','90313','2196732','2167197','2598801','2743737','2669473','2105947','2684489','2729131','2193556','1966217','2362928','1580379','2623769','2438766','2099114','2633838','1766059','2090027','729515','1799726','1687265','2676354','1827009')
      AND event_name='Video_PlaySuccess'
      AND json_extract_scalar(json_attrs,'$.urlPath') LIKE '%HeroClubVideo/%104703_interact_%'
    ORDER BY user_id,created_at