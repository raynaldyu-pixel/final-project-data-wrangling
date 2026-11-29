# Final Project: NFL Data Wrangling

Data wrangling tiga tabel NFL musim 2000-2019 (`attendance`, `games`, `standings`) untuk menjawab tiga pertanyaan analitis:

1. **Q1**: Apakah kekuatan ofensif atau defensif lebih berpengaruh pada jumlah kemenangan?
2. **Q2**: Adakah keunggulan bermain di kandang (*home-field advantage*)?
3. **Q3**: Apakah keberhasilan tim berhubungan dengan jumlah penonton?

Status: Task A, B, dan C (notebook 01-03) selesai. Validasi dan EDA belum termasuk dalam repo ini.

## Struktur

```
final-project-data-wrangling/
├── data/
│   ├── raw/          # data mentah (attendance, games, standings)
│   ├── interim/      # tabel bersih hasil C2 (*_clean.csv)
│   └── processed/    # NFL_dataset.csv, NFL_team_season.csv (hasil integrasi C4)
├── notebooks/
│   ├── 01_data_understanding.ipynb       # Task A
│   ├── 02_quality_assessment.ipynb       # Task B
│   └── 03_cleaning_transformation.ipynb  # Task C
├── src/
│   ├── cleaning.py          # fungsi bersihkan_* (C2)
│   └── transformation.py    # fitur dan integrasi (C3, C4)
├── reports/
│   ├── data_dictionary.csv
│   ├── quality_issue_log.csv
│   └── final_report.md
├── figures/
├── requirements.txt
├── README.md
└── .gitignore
```

## Output wajib

| Task | Output | Lokasi |
|---|---|---|
| A | Data profiling notebook, data dictionary, tiga pertanyaan analitis, workflow diagram | `notebooks/01_...`, `reports/data_dictionary.csv`, `figures/workflow_diagram.png` |
| B | Quality assessment notebook, issue log, visualisasi pendukung, ringkasan kualitas | `notebooks/02_...`, `reports/quality_issue_log.csv`, `figures/b*.png` |
| C | Kode preprocessing, dataset terproses, perbandingan metode missing-data, sensitivity analysis, keputusan metodologis | `src/`, `data/processed/`, `notebooks/03_...`, `figures/c*.png`, `reports/final_report.md` |

## Cara menjalankan

```bash
pip install -r requirements.txt
cd notebooks
# jalankan berurutan: 01 -> 02 -> 03
jupyter nbconvert --to notebook --execute --inplace 01_data_understanding.ipynb
```

Tiap notebook membaca dari `data/` dan menulis ke `data/`, `reports/`, atau `figures/` lewat path relatif ke akar proyek. Notebook 01-03 berdiri sendiri (memuat data mentah sendiri).

## Menjalankan di Kaggle

Repo: https://github.com/raynaldyu-pixel/final-project-data-wrangling (publik)

1. **Settings > Internet: ON** pada notebook Kaggle.
2. Sel konfigurasi di tiap notebook sudah terisi (`REPO_URL`, `REPO_DIR`). Saat dijalankan, repo di-clone dari GitHub ke `/kaggle/working/final-project-data-wrangling` dan data dibaca dari `data/raw`. Clone repo publik tidak membutuhkan token.
3. **Run All**. Keluaran (CSV, gambar) tersimpan di folder kerja Kaggle, tidak dikirim ke GitHub.
4. Simpan notebook ke GitHub lewat **File > Link to GitHub** (commit otomatis tiap Save Version).

## Catatan

- Fungsi di `src/` disalin dari notebook 03. Bila fungsi di notebook 03 diubah, salin ulang ke `src/`.
- `reports/final_report.md` ditulis dari hasil yang tercetak di notebook, jadi angkanya perlu dicek ulang bila data atau metode berubah.
