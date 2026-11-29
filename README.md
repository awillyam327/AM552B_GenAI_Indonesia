# Analisis Komparatif Sentimen Berbasis Aspek (ABSA) dan Pemodelan Topik Pengalaman Pengguna terhadap Aplikasi Mobile Generative AI di Indonesia

Repositori ini berisi kode program, dataset, eksperimen notebook, laporan akhir, dan prototipe aplikasi web untuk Proyek Akhir mata kuliah **AM552 - Data Science of IS** (Program Studi S1 Sistem Informasi, Fakultas Teknologi Informasi, Universitas Kristen Satya Wacana).

- **Aplikasi Web (Streamlit)**: [https://genai-indonesia-am552b.streamlit.app](https://genai-indonesia-am552b.streamlit.app)
- **Repositori GitHub**: [https://github.com/awillyam327/AM552B_GenAI_Indonesia](https://github.com/awillyam327/AM552B_GenAI_Indonesia)

---

## Anggota Kelompok (Kelompok 2)

| Nama Mahasiswa | NIM | Pembagian Tugas Utama |
| :--- | :---: | :--- |
| **Arthur Willyam Liang** | 682024046 | Pemodelan klasifikasi sentimen (5-Fold CV), pemodelan topik (LDA), evaluasi forensik, explainability, dan deployment Streamlit |
| **Brendan Wilson Santoso** | 682024016 | Persiapan data, kamus normalisasi 8.618 slang & koreksi typo otomatis, pelabelan aspek (ABSA), filter rentang tanggal, dan pengujian skenario |
| **Tiara Agustien Kusumawati** | 682024059 | Eksplorasi data (EDA), analisis bukti keunggulan Microsoft Copilot, visualisasi UI & perbandingan performa model per aplikasi, serta penyusunan laporan |

---

## Ringkasan Penelitian

Penelitian ini menganalisis **71.221 ulasan unik** berbahasa Indonesia di Google Play Store pada 8 aplikasi mobile Generative AI periode **31 Mei 2023 – 17 November 2026**:
1. **ChatGPT (OpenAI)** — 22.000 ulasan (rata-rata rating 4,46)
2. **Google Gemini** — 12.600 ulasan (rata-rata rating 4,29)
3. **Character.AI** — 12.000 ulasan (rata-rata rating 1,58)
4. **Perplexity - Ask Anything** — 8.043 ulasan (rata-rata rating 4,54)
5. **Microsoft Copilot** — 5.459 ulasan (rata-rata rating 4,65; peringkat #1 Indeks Komposit 85,53 dan Rating Aktual 4,62)
6. **DeepSeek - AI Assistant** — 5.374 ulasan (rata-rata rating 3,77)
7. **Claude by Anthropic** — 4.009 ulasan (rata-rata rating 3,85)
8. **Poe - Fast AI Chat** — 1.736 ulasan (rata-rata rating 4,66)

### Ruang Lingkup Analisis
- **Klasifikasi Sentimen 3-Kelas**: `Negatif` (Bintang 1–2), `Netral` (Bintang 3), dan `Positif` (Bintang 4–5) menggunakan **TF-IDF (1–2 Gram, 15.000 fitur) + Tuned Logistic Regression (`C=0,5`, Balanced)** dengan Test **Macro F1 = 0,6502**, **ROC-AUC = 0,8831**, **Balanced Accuracy = 0,6986**, dan **MCC = 0,6745**.
- **Clause-Level ABSA (4 Aspek Layanan)**:
  - **A1 (Akurasi & Kecerdasan AI)**: kualitas jawaban, penalaran, bantuan tugas/koding, atau masalah halusinasi.
  - **A2 (Harga & Limitasi Kuota)**: batas kuota harian versi gratis dan biaya berlangganan.
  - **A3 (Performa, UI/UX & Server)**: kecepatan aplikasi, kendala *server sibuk*, gagal *login*, iklan, atau bug antarmuka.
  - **A4 (Bahasa Indonesia)**: keluwesan bahasa Indonesia, konteks lokal, dan kualitas terjemahan.
- **Deteksi *Rating-Text Discrepancy***: Mengidentifikasi ulasan ketika rating bintang bertentangan dengan isi teks serta menghitung *Discrepancy-Adjusted Rating*.
- **Pemodelan Topik (*Latent Dirichlet Allocation* / LDA)**: Menemukan **5 klaster topik keluhan** (14.317 ulasan) dan **5 klaster topik pujian** (15.703 ulasan) yang divalidasi dengan koherensi $C_{\text{UMass}}$ dan *perplexity*.

---

## Struktur Folder

```text
├── README.md
├── Laporan Project Akhir_Kelompok 2.docx              # Laporan Akhir Proyek (Format 7 Bab FTI UKSW)
├── requirements.txt
├── scrape_genai_indonesia.py                          # Skrip pengambilan data ulasan Google Play Store
├── verify_dataset.py                                  # Skrip verifikasi integritas baris dan kolom dataset
│
├── dataset/
│   ├── RAW_DATASET_GENAI_INDONESIA_AM522B.csv         # Dataset utama (71.221 baris unik, 11 kolom)
│   └── audit_summary.json                             # Ringkasan statistik dataset
│
├── notebooks/
│   ├── 01_Data_Understanding_dan_EDA.ipynb            # Bab 2: Pemahaman Data, EDA, Korelasi & Copilot #1
│   ├── 02_Data_Preparation_dan_ABSA.ipynb             # Bab 3: Normalisasi 8.618 Slang, ABSA & Split 80:20
│   ├── 03_Modeling_Tuning_dan_Evaluasi.ipynb          # Bab 4 & 5: Tuning 5-Fold, ROC/PR, XAI & Audit 6 Gerbang
│   └── 04_Topic_Modeling_LDA_Clause_ABSA_dan_Verifikasi_Prototipe.ipynb
│
├── 01_business_understanding/
│   └── project_charter_dan_definisi_aspek.md          # Rumusan masalah dan definisi 4 aspek ABSA
│
├── 02_data_understanding/
│   ├── run_initial_eda.py                             # Skrip EDA awal
│   ├── eda_summary_report.md                          # Ringkasan eksplorasi data
│   ├── analisis_keunggulan_microsoft_copilot.md       # Analisis bukti empiris keunggulan Microsoft Copilot
│   └── figures/                                       # Grafik eksplorasi data
│
├── 03_data_preparation/
│   ├── slang_dictionary_id.json                       # Kamus normalisasi slang bahasa Indonesia (8.618 entri)
│   ├── preprocessing_pipeline_template.py             # Modul pembersihan teks dan ekstraksi aspek
│   └── sample_preprocessed_absa_1000.csv              # Sampel 1.000 baris hasil preprocessing
│
├── 04_modeling/
│   ├── train_sentiment_models.py                      # Pelatihan 4 model klasifikasi & ekspor .joblib
│   ├── run_topic_modeling_experiment.py               # Eksperimen pemodelan topik LDA (K=3..8, optimal K=5)
│   ├── topic_modeling_results.json                    # Hasil lengkap klaster topik LDA & matriks 8x5
│   ├── topic_modeling_report.md                       # Ringkasan pemodelan topik LDA
│   └── figures/                                       # Visualisasi topik LDA
│
├── 05_evaluation/
│   ├── metric_sanity_audit.py                         # Audit forensik 6 gerbang anti-leakage
│   ├── audit_results.json                             # Hasil metrik audit dalam format JSON
│   ├── metric_sanity_audit_report.md                  # Laporan audit metrik evaluasi
│   ├── confident_errors_fp_fn.csv                     # Sampel kesalahan prediksi & discrepancy
│   └── figures/                                       # Plot Confusion Matrix dan Feature Attribution
│
├── 06_deployment_reporting/
│   ├── 682024046_KEL_DS_Presentasi.pdf                # Slide presentasi kelompok (PDF)
│   ├── 682024046_KEL_DS_Presentasi.pptx               # Slide presentasi kelompok (PowerPoint)
│   └── figures/                                       # Diagram DSLC & arsitektur teknologi prototipe
│
├── models/
│   ├── genai_absa_pipeline.joblib                     # Artefak model terbaik (TF-IDF + Logistic Regression)
│   ├── modeling_results_summary.json                  # Ringkasan evaluasi model, ABSA & rating terkoreksi
│   ├── copilot_excellence_analysis.json               # Data komparasi indeks komposit 8 aplikasi
│   ├── dashboard_daily_metrics.csv                    # Agregasi harian untuk filter rentang tanggal
│   └── dashboard_dated_complaints.csv                 # Daftar keluhan bertanggal untuk dashboard
│
├── tools/
│   ├── analyze_microsoft_copilot_excellence.py        # Skrip analisis komparatif keunggulan Copilot
│   ├── build_dashboard_timeseries.py                  # Skrip agregasi time-series dashboard
│   └── expand_slang_dictionary.py                     # Skrip perluasan kamus slang bahasa Indonesia
│
└── prototype/
    ├── app.py                                         # Aplikasi web Streamlit (5 menu interaktif)
    ├── core_predictor.py                              # Mesin inferensi, koreksi typo, Clause-ABSA & XAI
    ├── test_prototype_scenarios.py                    # Pengujian otomatis 7 skenario operasional
    ├── test_scenarios_bab6_5_results.json             # Log hasil uji skenario (JSON)
    ├── test_scenarios_bab6_5_results.md               # Ringkasan hasil uji skenario (Markdown)
    ├── README_DEPLOY.md                               # Panduan menjalankan dan deploy Streamlit
    └── requirements.txt                               # Dependensi Streamlit Community Cloud
```

---

## Cara Menjalankan Proyek secara Lokal

1. **Instalasi pustaka Python**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Menjalankan Jupyter Notebook**:
   Buka folder `notebooks/` menggunakan VS Code atau Jupyter Lab, lalu jalankan berurutan dari Notebook `01` hingga `04`.

3. **Menjalankan Aplikasi Prototype Streamlit**:
   ```bash
   streamlit run prototype/app.py
   ```
   Aplikasi akan berjalan di `http://localhost:8501`.
