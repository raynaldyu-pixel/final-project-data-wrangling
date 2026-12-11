# Final Project: NFL Data Wrangling

Data wrangling tiga tabel NFL musim 2000-2019 (`attendance`, `games`, `standings`) untuk menjawab tiga pertanyaan analitis:

1. **Q1**: Apakah kekuatan ofensif atau defensif lebih berpengaruh pada jumlah kemenangan?
2. **Q2**: Adakah keunggulan bermain di kandang (*home-field advantage*)?
3. **Q3**: Apakah keberhasilan tim berhubungan dengan jumlah penonton?

Status: Task A sampai E selesai dan dipublikasikan di Kaggle (notebook 01-05).

## Notebook di Kaggle

| No | Task | Notebook Kaggle |
|---|---|---|
| 01 | A — Data understanding | https://www.kaggle.com/code/raynaldyu/01-data-understanding |
| 02 | B — Quality assessment | https://www.kaggle.com/code/raynaldyu/02-quality-assessment |
| 03 | C — Cleaning dan transformation | https://www.kaggle.com/code/raynaldyu/03-cleaning-transformation |
| 04 | D dan E — Validasi dan EDA | https://www.kaggle.com/code/raynaldyu/04-validation-eda |

Notebook `05_kaggle_publication.ipynb` merangkum keempat tautan di atas beserta ringkasan temuan.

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
│   ├── 03_cleaning_transformation.ipynb  # Task C
│   ├── 04_validation_eda.ipynb           # Task D dan E
│   └── 05_kaggle_publication.ipynb       # ringkasan dan tautan publikasi Kaggle
├── src/
│   ├── cleaning.py          # fungsi bersihkan_* (C2)
│   ├── transformation.py    # fitur dan integrasi (C3, C4)
│   ├── validation.py        # pemeriksaan PASS/FAIL dan perbandingan kualitas (D)
│   └── pipeline.py          # opsional: bangun ulang interim dan processed lewat terminal (python -m src.pipeline)
├── reports/
│   ├── data_dictionary.csv
│   ├── validation_results.csv, quality_comparison.csv     # Task D
│   ├── eda_table1..5_*.csv                                # Task E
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
| C | Dataset bersih (interim), dataset terproses, perbandingan metode missing-data, sensitivity analysis, keputusan metodologis | `data/interim/`, `data/processed/`, `notebooks/03_...`, `figures/c*.png`, `reports/final_report.md` |
| D | Kode validasi otomatis, hasil PASS/FAIL, perbandingan kualitas sebelum-sesudah, pipeline reproducible | `src/validation.py`, `src/pipeline.py`, `notebooks/04_...`, `reports/validation_results.csv`, `reports/quality_comparison.csv`, `figures/d2_*.png` |
| E | Notebook EDA, 6 visualisasi (`e1`-`e7`), 5 tabel, 3 temuan, dampak preprocessing, keterbatasan | `notebooks/04_...`, `figures/e*.png`, `reports/eda_table*.csv` |
| Publikasi | Notebook ringkasan dengan tautan Kaggle 01-04 dan repositori GitHub | `notebooks/05_kaggle_publication.ipynb` |

## Cara mengulang dari data mentah (lokal)

```bash
pip install -r requirements.txt
python -m src.pipeline                 # data/raw -> data/interim -> data/processed (--dry-run: hanya hitung)
jupyter nbconvert --to notebook --execute --inplace notebooks/04_validation_eda.ipynb
```

Semua path relatif terhadap root proyek. Notebook 04 menjalankan ulang pipeline dari `data/raw` (memakai `src/cleaning.py`, `src/transformation.py`, `src/validation.py`) sebelum validasi dan EDA.

## Cara menjalankan di Kaggle

Repo: https://github.com/raynaldyu-pixel/final-project-data-wrangling (publik)

1. **Pastikan Setting Internet sudah On** (menu **Settings**; kalau tertulis "Turn off internet", berarti sudah On).
2. Sel konfigurasi di tiap notebook sudah terisi (`REPO_URL`, `REPO_DIR`). Saat dijalankan, repo di-clone dari GitHub ke `/kaggle/working/final-project-data-wrangling` dan data dibaca dari `data/raw`. Clone repo publik tidak membutuhkan token.
3. Klik **Run All**. Keluaran (CSV, gambar) tersimpan di folder kerja Kaggle, tidak dikirim ke GitHub.
4. Simpan notebook ke GitHub lewat **File > Link to GitHub** (commit otomatis tiap Save Version).
