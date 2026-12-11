"""Pipeline reproducible: data/raw -> data/interim -> data/processed.

Dipakai oleh notebook 04 untuk membuktikan bahwa seluruh alur dapat diulang dari data mentah.
Jalankan dari terminal:  python -m src.pipeline            (tulis ke data/interim dan data/processed)
                         python -m src.pipeline --dry-run  (hanya menghitung, tidak menulis)
"""
import argparse
from pathlib import Path

import pandas as pd

from .cleaning import bersihkan_attendance, bersihkan_games, bersihkan_standings
from .transformation import (agregasi_kehadiran, build_nfl_dataset, build_team_season, buat_fitur_laga,
                             buat_fitur_standings, tandai_laga)

NAMA_MENTAH = ['attendance', 'games', 'standings']


def muat_mentah(root: Path) -> dict:
    return {n: pd.read_csv(Path(root) / 'data' / 'raw' / f'{n}.csv') for n in NAMA_MENTAH}


def jalankan_pipeline(root: Path) -> dict:
    """Menjalankan C2 (pembersihan), C3 (fitur), dan C4 (integrasi) dari data mentah. Tidak menulis berkas."""
    mentah = muat_mentah(root)
    games_c = bersihkan_games(mentah['games'])
    attendance_c = bersihkan_attendance(mentah['attendance'], mentah['games'])
    standings_c = bersihkan_standings(mentah['standings'])
    laga = buat_fitur_laga(games_c)
    flag = tandai_laga(laga, attendance_c)
    standings_f = buat_fitur_standings(standings_c)
    kehadiran = agregasi_kehadiran(laga, attendance_c)
    return {
        'mentah': mentah,
        'games_c': games_c, 'attendance_c': attendance_c, 'standings_c': standings_c,
        'NFL_dataset': build_nfl_dataset(attendance_c, laga, flag, standings_c),
        'NFL_team_season': build_team_season(standings_f, kehadiran),
    }


def tulis_keluaran(hasil: dict, root: Path) -> None:
    root = Path(root)
    for nama, folder in [('games_c', 'interim'), ('attendance_c', 'interim'), ('standings_c', 'interim'),
                         ('NFL_dataset', 'processed'), ('NFL_team_season', 'processed')]:
        berkas = {'games_c': 'games_clean', 'attendance_c': 'attendance_clean',
                  'standings_c': 'standings_clean'}.get(nama, nama)
        hasil[nama].to_csv(root / 'data' / folder / f'{berkas}.csv', index=False)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    arg = ap.parse_args()
    akar = Path(__file__).resolve().parents[1]
    keluaran = jalankan_pipeline(akar)
    print({k: v.shape for k, v in keluaran.items() if k != 'mentah'})
    if not arg.dry_run:
        tulis_keluaran(keluaran, akar)
        print('Tertulis ke data/interim dan data/processed')
