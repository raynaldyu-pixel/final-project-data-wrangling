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


# ---------------------------------------------------------------------------
# Task D: pemeriksaan skema (kolom wajib, tipe data) dan konsistensi turunan
# ---------------------------------------------------------------------------
import datetime as _dt
from pandas.api import types as _pt

# Skema tujuan per tabel: nama kolom -> jenis tipe yang diharapkan.
# Jenis: int, int_null (Int64 boleh kosong), float, bool, str, datetime, time, category
SKEMA = {
    'attendance_c': {'team': 'str', 'team_name': 'str', 'year': 'int', 'total': 'int', 'home': 'int',
                     'away': 'int', 'week': 'int', 'weekly_attendance': 'int'},
    'games_c': {'year': 'int', 'week': 'int_null', 'round': 'category', 'home_team': 'str', 'away_team': 'str',
                'winner': 'str', 'is_tie': 'bool', 'day': 'category', 'date': 'datetime', 'time': 'time',
                'pts_win': 'int', 'pts_loss': 'int', 'yds_win': 'int', 'turnovers_win': 'int',
                'yds_loss': 'int', 'turnovers_loss': 'int', 'home_team_name': 'str',
                'home_team_city': 'str', 'away_team_name': 'str', 'away_team_city': 'str'},
    'standings_c': {'team': 'str', 'team_name': 'str', 'year': 'int', 'wins': 'int', 'loss': 'int',
                    'points_for': 'int', 'points_against': 'int', 'points_differential': 'int',
                    'margin_of_victory': 'float', 'strength_of_schedule': 'float', 'simple_rating': 'float',
                    'offensive_ranking': 'float', 'defensive_ranking': 'float', 'playoffs': 'bool',
                    'sb_winner': 'bool'},
    'NFL_dataset': {'game_id': 'str', 'year': 'int', 'week': 'int', 'date': 'datetime', 'is_tie': 'bool',
                    'home_win': 'float', 'pts_home': 'int', 'pts_away': 'int', 'home_margin': 'int',
                    'kickoff_hour': 'float', 'weekly_attendance': 'int', 'att_rel': 'float',
                    'flag_lokasi_non_standar': 'bool', 'flag_att_ekstrem': 'bool', 'wins_home': 'int',
                    'simple_rating_home': 'float', 'simple_rating_away': 'float', 'rating_diff': 'float',
                    'playoffs_home': 'bool'},
    'NFL_team_season': {'team_name': 'str', 'year': 'int', 'wins': 'int', 'win_pct': 'float',
                        'simple_rating': 'float', 'offensive_ranking': 'float', 'defensive_ranking': 'float',
                        'playoffs': 'bool', 'att_mean': 'float', 'n_home': 'int'},
}

# Skema tabel mentah (nama kolom asli) dengan tipe tujuan; dipakai untuk ukuran "kebenaran tipe" sebelum pembersihan.
SKEMA_MENTAH = {
    'attendance': {'team': 'str', 'team_name': 'str', 'year': 'int', 'total': 'int', 'home': 'int', 'away': 'int',
                   'week': 'int', 'weekly_attendance': 'int'},
    'games': {'year': 'int', 'week': 'int_null', 'home_team': 'str', 'away_team': 'str', 'winner': 'str',
              'tie': 'bool', 'day': 'category', 'date': 'datetime', 'time': 'time', 'pts_win': 'int',
              'pts_loss': 'int', 'yds_win': 'int', 'turnovers_win': 'int', 'yds_loss': 'int',
              'turnovers_loss': 'int', 'home_team_name': 'str', 'home_team_city': 'str',
              'away_team_name': 'str', 'away_team_city': 'str'},
    'standings': {k: v for k, v in SKEMA['standings_c'].items()},
}
# kolom mentah yang berganti nama setelah pembersihan (dipakai saat menilai tabel bersih)
GANTI_NAMA = {'games': {'tie': 'is_tie'}}


def _tipe_cocok(seri: pd.Series, jenis: str) -> bool:
    if jenis == 'int':
        return _pt.is_integer_dtype(seri) and not seri.isna().any()
    if jenis == 'int_null':  # bilangan bulat; kosong diizinkan (minggu playoff tidak bernomor)
        return _pt.is_integer_dtype(seri)
    if jenis == 'float':
        return _pt.is_float_dtype(seri)
    if jenis == 'bool':
        return _pt.is_bool_dtype(seri)
    if jenis == 'str':
        return _pt.is_string_dtype(seri) and not isinstance(seri.dtype, pd.CategoricalDtype)
    if jenis == 'datetime':
        return _pt.is_datetime64_any_dtype(seri)
    if jenis == 'category':
        return isinstance(seri.dtype, pd.CategoricalDtype)
    if jenis == 'time':
        isi = seri.dropna()
        return len(isi) > 0 and isi.map(lambda v: isinstance(v, _dt.time)).all()
    raise ValueError(jenis)


def persen_tipe_benar(df: pd.DataFrame, skema: dict, ganti_nama: dict | None = None) -> float:
    """Persentase kolom pada skema yang bertipe sesuai tujuan (kolom hilang dihitung salah)."""
    ganti_nama = ganti_nama or {}
    benar = 0
    for kolom, jenis in skema.items():
        nama = ganti_nama.get(kolom, kolom)
        benar += int(nama in df.columns and _tipe_cocok(df[nama], jenis))
    return 100 * benar / len(skema)


def pemeriksaan_skema(tabel: dict) -> pd.DataFrame:
    """Kolom wajib ada (V0) dan tipe data benar (V0b) untuk setiap tabel pada SKEMA."""
    hasil = []
    for nama, skema in SKEMA.items():
        df = tabel[nama]
        hilang = [k for k in skema if k not in df.columns]
        hasil.append(_cek(f'V0a-{nama}', f'Kolom wajib ada di {nama}', not hilang,
                          f'hilang: {hilang}' if hilang else f'{len(skema)} kolom wajib lengkap'))
        salah = [k for k, j in skema.items() if k in df.columns and not _tipe_cocok(df[k], j)]
        hasil.append(_cek(f'V0b-{nama}', f'Tipe data benar di {nama}', not salah,
                          f'tipe salah: {salah}' if salah else f'{len(skema)} kolom bertipe sesuai'))
    return pd.DataFrame(hasil)


def pemeriksaan_turunan(attendance_c, standings_c, nfl, team_season) -> pd.DataFrame:
    """Konsistensi variabel turunan dan kelengkapan struktur hasil penggabungan."""
    hasil = []
    musim = attendance_c.groupby(['year', 'team_name'])
    ringkas = musim.agg(total=('total', 'first'), home=('home', 'first'), away=('away', 'first'),
                        jumlah=('weekly_attendance', 'sum'), laga=('weekly_attendance', 'size'))
    hasil.append(_cek('V5d', 'attendance: total = home + away', (ringkas['total'] == ringkas['home'] + ringkas['away']).all()))
    hasil.append(_cek('V5e', 'attendance: jumlah weekly_attendance sepanjang musim = total resmi, 16 laga per tim-musim',
                      ((ringkas['jumlah'] == ringkas['total']) & (ringkas['laga'] == 16)).all()))
    sr_gap = (standings_c['simple_rating'] - standings_c['offensive_ranking'] - standings_c['defensive_ranking']).abs().max()
    hasil.append(_cek('V5f', 'standings: simple_rating = offensive + defensive (toleransi pembulatan 0,15)',
                      sr_gap <= 0.15, f'selisih maks {sr_gap:.2f}'))
    hasil.append(_cek('V5g', 'standings: points_differential = points_for - points_against',
                      (standings_c['points_differential'] == standings_c['points_for'] - standings_c['points_against']).all()))
    hasil.append(_cek('V5h', 'standings: tepat satu juara Super Bowl per musim',
                      (standings_c.groupby('year')['sb_winner'].sum() == 1).all()))
    per_ts = nfl.groupby(['year', 'home_team_name']).size()
    hasil.append(_cek('V3c', 'NFL_dataset: tiap tim-musim punya tepat 8 laga kandang reguler',
                      (per_ts == 8).all() and len(per_ts) == len(team_season), f'{len(per_ts)} tim-musim'))
    att_ts = nfl.groupby(['year', 'home_team_name'])['weekly_attendance'].mean()
    cek_att = team_season.set_index(['year', 'team_name'])['att_mean']
    cek_att.index.names = ['year', 'home_team_name']
    hasil.append(_cek('V5i', 'NFL_team_season.att_mean = rata-rata weekly_attendance laga kandang di NFL_dataset',
                      np.allclose(att_ts.sort_index().values, cek_att.sort_index().values)))
    return pd.DataFrame(hasil)


KATEGORI_KODE = {'V0': 'Kolom wajib / tipe data', 'V1': 'Keunikan identifier', 'V2': 'Kelengkapan',
                 'V3': 'Struktur hasil penggabungan', 'V4': 'Struktur hasil penggabungan',
                 'V5': 'Konsistensi variabel turunan', 'V6': 'Batas domain'}


def beri_status(df: pd.DataFrame) -> pd.DataFrame:
    """Tambahkan kolom kategori dan status PASS/FAIL yang mudah dibaca."""
    h = df.copy()
    h['kategori'] = h['kode'].str[:2].map(KATEGORI_KODE)
    h['status'] = np.where(h['lolos'], 'PASS', 'FAIL')
    return h[['kode', 'kategori', 'pemeriksaan', 'status', 'detail']].sort_values('kode', kind='stable').reset_index(drop=True)


def kualitas_sebelum_sesudah(mentah: dict, bersih: dict) -> pd.DataFrame:
    """Indikator kualitas yang sama dihitung pada tabel mentah dan tabel bersih (persen, makin tinggi makin baik)."""
    kunci_mentah = {'attendance': ['year', 'team_name', 'week'], 'games': ['year', 'week', 'home_team_name'],
                    'standings': ['year', 'team_name']}
    kunci_bersih = {'attendance': ['year', 'team_name', 'week'], 'games': ['year', 'week', 'home_team_name', 'round'],
                    'standings': ['year', 'team_name']}
    bersih_nama = {'attendance': 'attendance_c', 'games': 'games_c', 'standings': 'standings_c'}
    baris = []
    for t in mentah:
        m, b = mentah[t], bersih[t]
        # kosong struktural = minggu bye (attendance), penanda seri (games.tie), playoff tanpa minggu / seri tanpa winner (games_c)
        if t == 'attendance':
            struktural_m, struktural_b = int(m['weekly_attendance'].isna().sum()), 0
        elif t == 'games':
            struktural_m = int(m['tie'].isna().sum())
            struktural_b = int(b['week'].isna().sum() + b['winner'].isna().sum())
        else:
            struktural_m = struktural_b = 0
        baris += [
            ('Kelengkapan sel (%)', t, 100 * (1 - m.isna().sum().sum() / m.size), 100 * (1 - b.isna().sum().sum() / b.size)),
            ('Kelengkapan tanpa kosong struktural (%)', t,
             100 * (1 - (m.isna().sum().sum() - struktural_m) / m.size),
             100 * (1 - (b.isna().sum().sum() - struktural_b) / b.size)),
            ('Keunikan kunci (%)', t, 100 * (1 - m.duplicated(kunci_mentah[t]).mean()),
             100 * (1 - b.duplicated(kunci_bersih[t]).mean())),
            ('Kebenaran tipe kolom (%)', t, persen_tipe_benar(m, SKEMA_MENTAH[t]),
             persen_tipe_benar(b, SKEMA_MENTAH[t], GANTI_NAMA.get(t))),
        ]
    return pd.DataFrame(baris, columns=['indikator', 'tabel', 'sebelum', 'sesudah']).assign(
        perubahan=lambda d: d['sesudah'] - d['sebelum'])
