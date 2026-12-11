"""Path proyek terpusat. Diimpor oleh semua notebook agar sel konfigurasi cukup beberapa baris."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # root repo, dihitung dari lokasi berkas ini
RAW = ROOT / 'data' / 'raw'

# Keluaran ke repo bila bisa ditulis, selain itu ke /kaggle/working
OUT_ROOT = ROOT if os.access(ROOT, os.W_OK) else Path('/kaggle/working')
INTERIM = OUT_ROOT / 'data' / 'interim'
PROCESSED = OUT_ROOT / 'data' / 'processed'
REPORTS = OUT_ROOT / 'reports'
FIGURES = OUT_ROOT / 'figures'

assert (RAW / 'attendance.csv').exists(), f'data/raw tidak ditemukan di {RAW}'
for _p in (INTERIM, PROCESSED, REPORTS, FIGURES):
    _p.mkdir(parents=True, exist_ok=True)
