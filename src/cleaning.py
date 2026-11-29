"""Fungsi pembersihan dan standardisasi (Task C2).

Disalin dari notebooks/03_cleaning_transformation.ipynb agar dapat dipakai ulang.
"""
import numpy as np
import pandas as pd

# C2. Pembersihan dan standardisasi: fungsi yang dapat dipakai ulang
BULAN = {m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July',
                                     'August', 'September', 'October', 'November', 'December'], 1)}
RONDE = ['Regular', 'WildCard', 'Division', 'ConfChamp', 'SuperBowl']
HARI = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

def bersihkan_games(games):
    g = games.copy()
    num = pd.to_numeric(g['week'], errors='coerce')
    g['round'] = pd.Categorical(np.where(num.isna(), g['week'], 'Regular'), categories=RONDE, ordered=True)
    g['week'] = num.astype('Int64') # playoff -> <NA>; reguler -> 1..17
    g['is_tie'] = g['tie'].notna() # tie -> boolean is_tie (0 NaN)
    g = g.drop(columns='tie')
    g['winner'] = g['winner'].where(~g['is_tie']) # seri: tidak ada pemenang
    bulan = g['date'].str.split().str[0].map(BULAN)
    tanggal = g['date'].str.split().str[1].astype(int)
    tahun_kal = np.where(bulan <= 2, g['year'] + 1, g['year']) # Jan/Feb milik musim sebelumnya
    g['date'] = pd.to_datetime(dict(year=tahun_kal, month=bulan, day=tanggal))
    g['time'] = pd.to_datetime(g['time'], format='%I:%M%p').dt.time
    g['day'] = pd.Categorical(g['day'], categories=HARI, ordered=True)
    return g

def bersihkan_attendance(attendance, games):
    a = attendance.copy()
    # Verifikasi bahwa seluruh kekosongan weekly_attendance memang minggu bye (bukan laga)
    regular = games[pd.to_numeric(games['week'], errors='coerce').notna()].copy()
    regular['week'] = regular['week'].astype(int)
    tim_bermain = (set(zip(regular['year'], regular['week'], regular['home_team_name']))
                   | set(zip(regular['year'], regular['week'], regular['away_team_name'])))
    kosong = a[a['weekly_attendance'].isna()]
    assert not any((y, w, t) in tim_bermain for y, w, t in zip(kosong['year'], kosong['week'], kosong['team_name'])), \
        'Ada kekosongan yang bukan minggu bye'

    # Buang 638 baris minggu bye (tidak ada laga) -> weekly_attendance menjadi int64 tanpa NaN
    a = a[a['weekly_attendance'].notna()].reset_index(drop=True)
    a['weekly_attendance'] = a['weekly_attendance'].astype('int64')
    return a

def bersihkan_standings(standings):
    s = standings.copy()
    s['playoffs'] = s['playoffs'] == 'Playoffs'
    s['sb_winner'] = s['sb_winner'] == 'Won Superbowl'
    return s
