"""Fill the empty origin of new rocket alarms with Iran where the rule in guess_iran27 says so."""
import os
import sys
import pandas as pd
local = '/home/yuval/alarms/'
if os.path.isdir(local):
    os.chdir(local)
sys.path.append('./code')
from alarms_origin import guess_iran27

alarms = pd.read_csv('data/alarms.csv')
alarms, filled = guess_iran27(alarms)
if filled > 0:
    alarms['rid'] = pd.to_numeric(alarms['rid'], errors='coerce').astype('Int64')  # avoid 123.0
    alarms.to_csv('data/alarms.csv', index=False)
print(f'{filled} rows set to Iran')
