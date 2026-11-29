"""Fungsi transformasi fitur dan integrasi dataset (Task C3 dan C4).

Disalin dari notebooks/03_cleaning_transformation.ipynb agar dapat dipakai ulang.
"""
import numpy as np
import pandas as pd

# C3. Transformasi: fungsi yang dapat dipakai ulang

def buat_fitur_laga(games_c):
    l = games_c[games_c['round'] == 'Regular'].copy() # 1. filtering: musim reguler
    l['week'] = l['week'].astype(int)
    # 3. feature construction
    menang_home = l['winner'] == l['home_team'] 
    l['pts_home'] = np.where(menang_home, l['pts_win'], l['pts_loss'])
    l['pts_away'] = np.where(menang_home, l['pts_loss'], l['pts_win'])
    l['home_margin'] = l['pts_home'] - l['pts_away']
    l['home_win'] = np.where(l['is_tie'], np.nan, menang_home.astype(float))
    l['game_id'] = l['year'].astype(str) + '-W' + l['week'].astype(str).str.zfill(2) + '-' + l['home_team_name']
    jam = pd.to_datetime(l['time'].astype(str), format='%H:%M:%S') # 2. date/time transformation
    l['kickoff_hour'] = (jam.dt.hour + jam.dt.minute / 60).round(2)
    l['kickoff_slot'] = pd.cut(l['kickoff_hour'], [0, 12, 16, 19, 24], right=False,
                               labels=['Pagi', 'Siang', 'Sore', 'Malam'])
    hari = l['day'].astype(str)
    l['day_group'] = hari.where(hari.isin(['Sun', 'Mon', 'Thu', 'Sat']), 'Lainnya')
    kolom = ['game_id', 'year', 'week', 'date', 'day', 'day_group', 'time', 'kickoff_hour', 'kickoff_slot',
             'is_tie', 'home_win', 'pts_home', 'pts_away', 'home_margin', 'home_team', 'away_team',
             'home_team_name', 'away_team_name']
    return l[kolom]

def _iqr(x):
    """Mendeteksi outlier berdasarkan rentang interkuartil (1.5 * IQR)."""
    q1 = x.quantile(0.25)
    q3 = x.quantile(0.75)
    iqr = q3 - q1
    return (x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)

def tandai_laga(laga, attendance_c):
    # Penandaan anomali tanpa penghapusan menggunakan kuartil (IQR).
    r = laga[['year', 'week', 'home_team_name', 'kickoff_hour']].merge(
        attendance_c[['team_name', 'year', 'week', 'weekly_attendance']].rename(
            columns={'team_name': 'home_team_name'}
        ),
        on=['home_team_name', 'year', 'week'],
        how='left',
        validate='1:1'
    )
    
    # Rasio penonton laga ini dibanding median kandang tim di musim tersebut
    median_tim = r.groupby(['year', 'home_team_name'])['weekly_attendance'].transform('median')
    r['att_rel'] = r['weekly_attendance'] / median_tim
    
    # 1. Lokasi non-standar: kickoff pagi (< 12) berarti bukan di Amerika Serikat
    r['flag_lokasi_non_standar'] = r['kickoff_hour'] < 12
    
    # 2. Penonton anjlok tidak wajar: rasio att_rel jatuh di bawah batas bawah kuartil (Q1 - 1.5*IQR)
    q1 = r['att_rel'].quantile(0.25)
    q3 = r['att_rel'].quantile(0.75)
    batas_bawah = q1 - 1.5 * (q3 - q1)
    r['flag_att_ekstrem'] = r['att_rel'] < batas_bawah
    
    return r[['year', 'week', 'home_team_name', 'att_rel', 'flag_lokasi_non_standar', 'flag_att_ekstrem']]  
def buat_fitur_standings(standings_c):
    s = standings_c.copy()
    s['period'] = pd.cut(s['year'], [1999, 2004, 2009, 2014, 2019], labels=['2000-04', '2005-09', '2010-14', '2015-19'])
    s['ties'] = 16 - s['wins'] - s['loss']
    s['win_pct'] = (s['wins'] + 0.5 * s['ties']) / 16 # 7. encoding: persentase menang (seri = 0,5)
    s['playoffs_int'] = s['playoffs'].astype(int)
    for kol, nama in [('offensive_ranking', 'off'), ('defensive_ranking', 'def')]:
        s[f'{nama}_z'] = (s[kol] - s[kol].mean()) / s[kol].std() # 7. scaling: z-score global
        s[f'{nama}_rank'] = s.groupby('year')[kol].rank(ascending=False, method='min').astype(int) # 6. ranking
    s['sr_rank'] = s.groupby('year')['simple_rating'].rank(ascending=False, method='min').astype(int)
    return s.sort_values(['year', 'sr_rank']).reset_index(drop=True) # 6. sorting

def agregasi_kehadiran(laga, attendance_c):
    h = laga.merge(
        attendance_c[['team_name', 'year', 'week', 'weekly_attendance']],
        left_on=['home_team_name', 'year', 'week'],
        right_on=['team_name', 'year', 'week'],
        how='left'
    )
    return (h.groupby(['home_team_name', 'year'], as_index=False)['weekly_attendance']
             .agg(att_mean='mean', att_median='median', n_home='count'))


def build_nfl_dataset(attendance_c, laga_fitur, flag_laga, standings_c):
    #Gabungkan tabel bersih menjadi 1 baris per laga musim reguler (sudut pandang tim kandang).

    # 1. Kehadiran untuk tim kandang
    att_home = attendance_c[['team_name', 'year', 'week', 'weekly_attendance']].rename(
        columns={'team_name': 'home_team_name'}
    )
    # 2. Profil tim kandang dan tim lawan dari standings
    kolom_tim = ['wins', 'offensive_ranking', 'defensive_ranking', 'simple_rating', 'playoffs']
    profil_home = standings_c[['team_name', 'year'] + kolom_tim].add_suffix('_home').rename(
        columns={'team_name_home': 'home_team_name', 'year_home': 'year'}
    )
    profil_away = standings_c[['team_name', 'year', 'simple_rating']].rename(
        columns={'team_name': 'away_team_name', 'simple_rating': 'simple_rating_away'}
    )
    # 3. Gabungkan semuanya
    nfl = (
        laga_fitur.merge(att_home,    on=['home_team_name', 'year', 'week'], how='left', validate='1:1')
                  .merge(flag_laga,   on=['home_team_name', 'year', 'week'], how='left', validate='1:1')
                  .merge(profil_home, on=['home_team_name', 'year'],         how='left', validate='m:1')
                  .merge(profil_away, on=['away_team_name', 'year'],         how='left', validate='m:1')
    )
    nfl['rating_diff'] = nfl['simple_rating_home'] - nfl['simple_rating_away']   # selisih kekuatan (pengendali Q2)
    return nfl.sort_values(['year', 'week', 'date', 'home_team_name']).reset_index(drop=True)

def build_team_season(standings_fitur, kehadiran_ts):
    # Gabungkan standings turunan dengan agregasi kehadiran kandang: 1 baris per tim-musim.
    return standings_fitur.merge(kehadiran_ts.rename(columns={'home_team_name': 'team_name'}),
                                 on=['team_name', 'year'], how='left', validate='1:1')
