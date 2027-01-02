"""Compare alarms.csv with the Pikud HaOref telegram channel and report alerts the source missed.
Warn only: alarms.csv is not changed. New misses are added to data/missed_alarms.csv, each is reported once.
Prints nothing when all is well.
usage: python code/check_missed.py [hours back, default 3] [alarms csv, default data/alarms.csv]"""
import html
import os
import re
import sys
import numpy as np
import pandas as pd
import requests

local = '/home/yuval/alarms/'
if os.path.isdir(local):
    os.chdir(local)
URL = 'https://t.me/s/PikudHaOref_all'
OUT = 'data/missed_alarms.csv'
WAIT_MIN = 10  # the source may be late, newer alerts are not checked yet
TOLERANCE_SEC = 60
THREATS = {'ירי רקטות וטילים': 0, 'חדירת כלי טיס עוין': 5}
HAIFA = 'חיפה - כרמל, הדר ועיר תחתית'
ALIAS = {'אשדוד -יא,יב,טו,יז,מרינה,סיטי': 'אשדוד -יא,יב,טו,יז,מרינה,סיט'}  # telegram name: name in the source


def read_channel(since):
    """Messages back to the given time: list of (id, Israel time, text)"""
    msgs, before = {}, None
    for _ in range(150):
        r = requests.get(URL + (f'?before={before}' if before else ''), timeout=30)
        r.raise_for_status()
        chunks = r.text.split('data-post="PikudHaOref_all/')[1:]
        if len(chunks) == 0:
            if before is None:
                raise Exception('no messages in the telegram page')
            break
        for ch in chunks:
            mid = int(re.match(r'\d+', ch).group())
            tm = re.search(r'<time datetime="([^"]+)"', ch)
            tx = re.search(r'js-message_text[^>]*>(.*?)</div>', ch, re.S)
            if tm and tx:
                text = re.sub(r'<br\s*/?>', '\n', tx.group(1))
                time = pd.Timestamp(tm.group(1)).tz_convert('Israel').tz_localize(None)
                msgs[mid] = (mid, time, html.unescape(re.sub(r'<[^>]+>', '', text)))
        before = min(int(re.match(r'\d+', ch).group()) for ch in chunks)
        if msgs and min(m[1] for m in msgs.values()) < since:
            break
    return sorted(msgs.values())


def parse(msgs, known):
    rows = []
    for mid, time, text in msgs:
        lines = [x.strip() for x in text.strip().split('\n')]
        threat = [v for k, v in THREATS.items() if k in lines[0]]
        if not threat or 'עדכון' in lines[0] or 'תרגיל' in lines[0]:
            continue
        for line in lines[1:]:
            line = re.sub(r'\([^()]*\)$', '', line).strip()  # time to shelter
            for city in line.replace(HAIFA, '@').split(', '):
                city = city.strip().replace('@', HAIFA)
                city = ALIAS.get(city, city)
                if city in known:  # skips area names and instructions
                    rows.append([time, city, threat[0], mid])
    return pd.DataFrame(rows, columns=['time', 'cities', 'threat', 'telegram_id']).drop_duplicates()


def main():
    hours = float(sys.argv[1]) if len(sys.argv) > 1 else 3
    alarms = pd.read_csv(sys.argv[2] if len(sys.argv) > 2 else 'data/alarms.csv', low_memory=False)
    now = pd.Timestamp.now(tz='Israel').tz_localize(None)
    since = now - pd.Timedelta(hours=hours)
    tele = parse(read_channel(since), set(pd.read_csv('data/coord.csv')['loc']))
    tele = tele[(tele['time'] >= since) & (tele['time'] <= now - pd.Timedelta(minutes=WAIT_MIN))]
    alarms['time'] = pd.to_datetime(alarms['time'])
    alarms = alarms[alarms['time'] >= since - pd.Timedelta(minutes=5)]
    have = {k: v.values for k, v in alarms.groupby(['cities', 'threat'])['time']}
    tol = np.timedelta64(TOLERANCE_SEC, 's')
    missed = [not (np.abs(have.get((c, th), np.array([], 'datetime64[ns]')) - np.datetime64(t)) <= tol).any()
              for t, c, th in zip(tele['time'], tele['cities'], tele['threat'])]
    missed = tele[np.array(missed, bool)].copy()
    missed['time'] = missed['time'].dt.strftime('%Y-%m-%d %H:%M:%S')
    if os.path.isfile(OUT) and len(missed):
        old = pd.read_csv(OUT)
        seen = set(zip(old['telegram_id'], old['cities']))
        missed = missed[[x not in seen for x in zip(missed['telegram_id'], missed['cities'])]]
    if len(missed) == 0:
        return
    missed.to_csv(OUT, mode='a', header=not os.path.isfile(OUT), index=False)
    eg = ', '.join(missed['cities'].unique()[:3])
    print(f"{len(missed)} alerts missing from the source, {missed['time'].min()} to {missed['time'].max()[11:]} ({eg}), see {OUT}")


if __name__ == '__main__':
    main()
