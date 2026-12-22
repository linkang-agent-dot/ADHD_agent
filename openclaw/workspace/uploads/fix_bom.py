# -*- coding: utf-8 -*-
import os
hist_file = r'C:\ADHD_agent\openclaw\workspace\flight_data\flight_history.json'
os.makedirs(os.path.dirname(hist_file), exist_ok=True)
with open(hist_file, 'w', encoding='utf-8-sig') as f:
    f.write('{}')
print('Done - wrote empty dict to', hist_file)
