# Laporan: NFL Data Wrangling (Task A-E)

Data: `attendance` (10.846 baris), `games` (5.324), `standings` (638), musim 2000-2019. Semua angka di bawah berasal dari keluaran notebook 01-04.

## 1. Pemahaman data (Task A, notebook 01)
- Unit observasi: `attendance` = tim-minggu, `games` = laga, `standings` = tim-musim.
- Kunci: `team` berisi kota dan ambigu (Los Angeles dipakai Rams dan Chargers), sehingga penggabungan memakai `team_name`.
- Kamus data tersimpan di `data_dictionary.csv`; diagram alur kerja di `figures/workflow_diagram.png`.

## 2. Penilaian kualitas (Task B, notebook 02)
Terdapat 12 catatan pada `quality_issue_log.csv`:
- **Struktural, bukan error:** 638 baris `weekly_attendance` kosong adalah minggu *bye*; kolom `tie` kosong pada 5.314 laga karena hanya terisi untuk laga seri; 220 laga playoff tidak punya nomor minggu.
- **Tidak ada isu:** `standings` tanpa nilai kosong; 0 duplikat pada kunci ketiga tabel.
- **Perlu perbaikan di Task C:** `week` di `games` bertipe campuran (angka dan teks playoff); `date` dan `time` berupa teks; `weekly_attendance` bertipe float padahal bulat; kunci `team` vs `team_name`.
- **Outlier valid:** 268 baris kehadiran dan 205 catatan skor/yard/rating ekstrem terdeteksi IQR, tetapi valid secara domain, sehingga ditandai dan tidak dihapus.

## 3. Pembersihan dan transformasi (Task C, notebook 03)
- **Missing data:** eksperimen missingness terkendali membandingkan empat metode imputasi, tetapi pada data nyata 638 baris *bye* dibuang karena bukan nilai yang hilang (tidak ada laga). Imputasi hanya menjadi cadangan.
- **Standardisasi:** `week` reguler menjadi integer dan playoff masuk kolom `round`; `tie` menjadi `is_tie`; `date` memakai tahun kalender nyata (laga Januari/Februari dihitung ke tahun berikutnya); `playoffs` dan `sb_winner` menjadi boolean.
- **Fitur baru:** `home_margin`, `home_win`, `game_id`, `kickoff_slot`, `win_pct`, z-score dan peringkat ofensif/defensif, rasio kehadiran `att_rel`, serta penanda `flag_lokasi_non_standar` dan `flag_att_ekstrem`.
- **Integrasi:** `NFL_dataset` (5.104 laga reguler × 29 kolom) dan `NFL_team_season` (638 tim-musim × 27 kolom).
- **Cakupan:** laga playoff tidak ikut dataset akhir karena `attendance` hanya mencatat musim reguler. Status lolos playoff tetap tersedia sebagai atribut tim (`playoffs`, `sb_winner`).

## 4. Sensitivity analysis (C5)
Angka berikut adalah korelasi dan uji sensitivitas dari notebook 03. Hasilnya bersifat asosiasi, bukan bukti sebab-akibat.

- **Q1:** korelasi dengan `wins` pada 638 tim-musim: ofensif r = 0,73 (Spearman 0,73), defensif r = 0,64 (Spearman 0,65). Pada musim 2002 ke atas: 0,74 dan 0,64. Ofensif lebih kuat di semua skenario yang diuji.
- **Q2:** tim kandang menang 56,87% laga (semua laga) dan 56,92% setelah laga dengan lokasi non-standar dikeluarkan, jadi hampir tidak berubah. Uji chi-square pada C5 menguji apakah peluang menang kandang bergantung pada slot jam kickoff: p = 0,56 dan p = 0,88, sehingga tidak ada ketergantungan yang terdeteksi. Uji ini tidak menguji keunggulan kandang terhadap 50%.
- **Q3:** r (wins vs kehadiran) 0,15 pada baseline, 0,09 tanpa ekstrem, 0,15 dengan winsorize, 0,14 pada level per laga. Arah positif, ukuran kecil.

## 5. Keterbatasan
- `home_win` kosong pada 10 laga seri.
- `NFL_team_season` hanya memuat kehadiran kandang; `att_mean` dihitung dari 8 laga kandang reguler tiap tim-musim.
- Q1 dijawab pada level tim-musim. Pertanyaan tentang perubahan pengaruh selama 20 tahun belum dijawab; hanya ada skenario 2002 ke atas.

## 6. Validasi dan reproduksibilitas (Task D, notebook 04)
- **22 pemeriksaan otomatis** (`src/validation.py`) mencakup kolom wajib, tipe data, batas domain, keunikan kunci, kelengkapan variabel kunci, konsistensi variabel turunan, dan struktur hasil penggabungan: 22 PASS, 0 FAIL (`reports/validation_results.csv`).
- **Sebelum vs sesudah** (`reports/quality_comparison.csv`): sel kosong `attendance` 638 menjadi 0 (kelengkapan 99,26% menjadi 100%) karena 638 baris minggu *bye* dibuang; `games` 5.314 menjadi 230 (94,75% menjadi 99,78%), sisanya struktural (220 laga playoff tanpa minggu dan 10 laga seri tanpa pemenang); `standings` tetap 100%. Tidak ada duplikat sebelum maupun sesudah.
- **Reproduksibilitas:** notebook 04 menjalankan ulang pipeline dari `data/raw` dengan path relatif; dependensi tercatat di `requirements.txt`.

## 7. Eksplorasi dan temuan (Task E, notebook 04)
Seluruh hasil adalah asosiasi, bukan sebab-akibat.
1. **Q1:** ofensif lebih berpengaruh: `r = 0,727` vs `0,644` untuk defensif; +1 SD ofensif menambah 1,893 kemenangan dan defensif 1,560. Ofensif unggul di keempat periode lima tahunan, dengan selisih menyempit dari 0,589 (2005-09) menjadi 0,154 (2015-19).
2. **Q2:** tim kandang menang 56,87% laga reguler dengan keunggulan sekitar 2,36 poin setelah kekuatan tim dikontrol; tidak ada bukti perbedaan menurut tahun (p = 0,0786), hari (p = 0,2335), atau jam kick-off (p = 0,0928).
3. **Q3:** `wins` (r = 0,151) dan `simple_rating` (r = 0,167) berhubungan positif tetapi lemah dengan kehadiran; tim yang lolos playoff rata-rata dihadiri 1.907 penonton lebih banyak. Identitas tim menjelaskan 60,4% variasi kehadiran.
- **Dampak preprocessing:** Q3 paling sensitif; membuang 658 laga `flag_att_ekstrem` menurunkan r `wins`-kehadiran dari 0,151 menjadi 0,088 karena yang dibuang terutama laga tim lemah, sehingga laga tersebut hanya ditandai. Q2 (56,87% menjadi 56,92%) dan Q1 (era 2002-2019) stabil.
- **Keterbatasan:** hanya musim reguler, tanpa kapasitas stadion/harga tiket/ukuran pasar, analisis deskriptif (asosiasi), 10 laga seri dikeluarkan dari win rate, dan 13 laga di luar AS berstatus kandang nominal.

## 8. Publikasi
Notebook 01-04 dipublikasikan di Kaggle (akun `raynaldyu`); tautannya dirangkum di `notebooks/05_kaggle_publication.ipynb` dan README.
