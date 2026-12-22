SELECT table_name FROM iceberg.information_schema.tables WHERE table_schema='v1090' AND (table_name LIKE '%event%' OR table_name LIKE '%rlevel%' OR table_name LIKE '%order%')
