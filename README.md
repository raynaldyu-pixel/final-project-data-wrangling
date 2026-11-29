# Final Project: NFL Data Wrangling

Data wrangling tiga tabel NFL musim 2000-2019 (`attendance`, `games`, `standings`) untuk menjawab tiga pertanyaan analitis:

1. **Q1**: Apakah kekuatan ofensif atau defensif lebih berpengaruh pada jumlah kemenangan?
2. **Q2**: Adakah keunggulan bermain di kandang (*home-field advantage*)?
3. **Q3**: Apakah keberhasilan tim berhubungan dengan jumlah penonton?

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
│   ├── 04_validation_eda.ipynb           # validasi, sebelum vs sesudah, EDA singkat
│   └── 05_kaggle_publication.ipynb       # menyiapkan paket dataset Kaggle
├── src/
│   ├── cleaning.py          # fungsi bersihkan_* (C2)
│   ├── transformation.py    # fitur dan integrasi (C3, C4)
│   └── validation.py        # indikator kualitas dan pemeriksaan integritas
├── reports/
│   ├── data_dictionary.csv
│   ├── quality_issue_log.csv
│   ├── quality_comparison.csv
│   └── final_report.md
├── figures/
├── requirements.txt
├── README.md
└── .gitignore
```

## Cara menjalankan

```bash
pip install -r requirements.txt
cd notebooks
# jalankan berurutan: 01 -> 02 -> 03 -> 04 -> 05
jupyter nbconvert --to notebook --execute --inplace 01_data_understanding.ipynb
```

Tiap notebook membaca dari `data/` dan menulis ke `data/`, `reports/`, atau `figures/` lewat path relatif ke akar proyek, sehingga bisa dijalankan dari `notebooks/` maupun dari akar. Notebook 01-03 berdiri sendiri (memuat data mentah sendiri); 04 membutuhkan keluaran 03.

## Menjalankan di Kaggle (dengan push hasil ke GitHub)

Repo: https://github.com/raynaldyu-pixel/final-project-data-wrangling

1. Buat *fine-grained personal access token* GitHub untuk repo ini (izin **Contents: Read and write**).
2. Di notebook Kaggle: **Add-ons > Secrets**, tambah secret `GITHUB_TOKEN` berisi token itu, lalu aktifkan (*attach*) ke notebook.
3. **Settings > Internet: ON**.
4. Sel konfigurasi di tiap notebook sudah terisi (`REPO_URL`, `REPO_DIR`). Saat dijalankan, repo di-clone ke `/kaggle/working/final-project-data-wrangling`.
5. **Run All**. Sel terakhir notebook 01-03 meng-commit dan push `data/`, `reports/`, `figures/` ke branch `main`. Tanpa secret, sel itu dilewati.

Catatan:
- Notebook 04 dan 05 sengaja tidak di-commit (`.gitignore`). File lokalnya tetap ada.
- Token tidak boleh ditulis di notebook atau di-commit.
- Berkas `.ipynb` hasil run di Kaggle tidak ikut ter-push; unduh dari Kaggle lalu commit manual bila perlu.

## Catatan

- Fungsi di `src/` disalin dari notebook 03. Notebook 04 (V3) membuktikan keduanya menghasilkan data identik dengan `data/processed/`. Bila fungsi di notebook 03 diubah, salin ulang ke `src/` lalu jalankan 04.
- `data/kaggle_package/` dibuat oleh notebook 05 dan tidak di-commit. Isi `KAGGLE_USERNAME` dan periksa lisensi sebelum mengunggah.
- `reports/final_report.md` ditulis dari hasil yang tercetak di notebook, jadi angkanya perlu dicek ulang bila data atau metode berubah.
