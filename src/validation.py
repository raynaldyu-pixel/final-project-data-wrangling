"""Fungsi validasi dan perbandingan kualitas data (sebelum vs sesudah pembersihan)."""
import numpy as np
import pandas as pd


def indikator_kualitas(df: pd.DataFrame) -> dict:
    """Indikator kualitas ringkas untuk satu tabel."""
    total_sel = df.shape[0] * df.shape[1]
    kosong = int(df.isna().sum().sum())
    return {
        'baris': int(df.shape[0]),
        'kolom': int(df.shape[1]),
        'sel_kosong': kosong,
        'kelengkapan_%': round(100 * (1 - kosong / total_sel), 2),
        'baris_duplikat': int(df.duplicated().sum()),
    }


def bandingkan_kualitas(mentah: dict, bersih: dict) -> pd.DataFrame:
    """Tabel perbandingan indikator kualitas: satu baris per (tabel, indikator)."""
    baris = []
    for nama in mentah:
        sebelum, sesudah = indikator_kualitas(mentah[nama]), indikator_kualitas(bersih[nama])
        for indikator in sebelum:
            baris.append({'tabel': nama, 'indikator': indikator,
                          'sebelum': sebelum[indikator], 'sesudah': sesudah[indikator]})
    return pd.DataFrame(baris)


def _cek(kode, deskripsi, lolos, detail=''):
    return {'kode': kode, 'pemeriksaan': deskripsi, 'lolos': bool(lolos), 'detail': detail}


def jalankan_pemeriksaan(games_c, attendance_c, standings_c, nfl, team_season) -> pd.DataFrame:
    """Pemeriksaan integritas pada tabel bersih dan tabel hasil integrasi."""
    reguler = games_c[games_c['round'] == 'Regular']
    hasil = []

    # V1. Keunikan kunci
    hasil.append(_cek('V1a', 'Kunci attendance_c (year, team_name, week) unik',
                      not attendance_c.duplicated(['year', 'team_name', 'week']).any()))
    hasil.append(_cek('V1b', 'Kunci laga reguler (year, week, home_team_name) unik',
                      not reguler.duplicated(['year', 'week', 'home_team_name']).any()))
    hasil.append(_cek('V1c', 'Kunci standings_c (year, team_name) unik',
                      not standings_c.duplicated(['year', 'team_name']).any()))
    hasil.append(_cek('V1d', 'game_id pada NFL_dataset unik', nfl['game_id'].is_unique))
    hasil.append(_cek('V1e', 'Kunci NFL_team_season (team_name, year) unik',
                      not team_season.duplicated(['team_name', 'year']).any()))

    # V2. Kelengkapan setelah pembersihan
    hasil.append(_cek('V2a', 'weekly_attendance tanpa NaN pada attendance_c',
                      attendance_c['weekly_attendance'].notna().all()))
    hasil.append(_cek('V2b', 'is_tie tanpa NaN pada games_c', games_c['is_tie'].notna().all()))

    # V3. Kardinalitas hasil integrasi
    hasil.append(_cek('V3', 'NFL_dataset = satu baris per laga reguler',
                      len(nfl) == len(reguler), f'{len(nfl)} vs {len(reguler)}'))
    hasil.append(_cek('V3b', 'NFL_team_season = satu baris per tim-musim (standings)',
                      len(team_season) == len(standings_c), f'{len(team_season)} vs {len(standings_c)}'))

    # V4. Cakupan penggabungan (tidak ada baris yang kehilangan pasangan)
    kolom_gabung = ['weekly_attendance', 'wins_home', 'simple_rating_home', 'simple_rating_away', 'att_rel']
    hasil.append(_cek('V4a', 'Tidak ada NaN pada kolom hasil penggabungan NFL_dataset',
                      nfl[kolom_gabung].notna().all().all(),
                      str({k: int(v) for k, v in nfl[kolom_gabung].isna().sum().items() if v})))
    hasil.append(_cek('V4b', 'Tidak ada NaN pada att_mean NFL_team_season', team_season['att_mean'].notna().all()))

    # V5. Konsistensi logika
    margin_ok = (nfl['pts_home'] - nfl['pts_away'] == nfl['home_margin']).all()
    menang_ok = ((nfl['home_margin'] > 0) == (nfl['home_win'] == 1))[~nfl['is_tie']].all()
    seri_ok = (nfl['home_margin'][nfl['is_tie']] == 0).all() and nfl['home_win'][nfl['is_tie']].isna().all()
    hasil.append(_cek('V5a', 'home_margin = pts_home - pts_away', margin_ok))
    hasil.append(_cek('V5b', 'home_win konsisten dengan tanda home_margin', menang_ok))
    hasil.append(_cek('V5c', 'Laga seri: margin 0 dan home_win kosong', seri_ok, f'{int(nfl["is_tie"].sum())} laga seri'))

    # V6. Rentang domain
    hasil.append(_cek('V6a', 'weekly_attendance > 0', (attendance_c['weekly_attendance'] > 0).all()))
    hasil.append(_cek('V6b', 'week reguler dalam 1-17', nfl['week'].between(1, 17).all()))
    hasil.append(_cek('V6c', 'wins dalam 0-16', standings_c['wins'].between(0, 16).all()))
    hasil.append(_cek('V6d', 'year dalam 2000-2019', nfl['year'].between(2000, 2019).all()))
    return pd.DataFrame(hasil)
