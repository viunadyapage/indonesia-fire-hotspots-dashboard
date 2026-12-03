# Indonesia Fire Hotspots Dashboard

Dashboard interaktif untuk tugas Data Visualisasi (kelompok Trio Byte), dibangun dengan Streamlit dan Plotly.
Seluruh analisis mengikuti notebook `DV_PA1_code_Triobyte.ipynb`.

## Deskripsi

Dashboard ini menampilkan hasil analisis titik panas (hotspot) di Indonesia dari data NASA FIRMS. Semua angka, KPI,
dan kalimat insight dihitung dari data dan filter yang sedang aktif, tidak ada angka yang ditulis manual.

## Dataset

**Indonesia Fire Hotspots (NASA FIRMS)**, Kaggle: `danielaijdkx/indonesia-fire-hotspots-nasa-firms`

| File | Isi | Kolom |
|---|---|---|
| `daily_province.csv` | Agregasi harian per provinsi | `date`, `province`, `hotspots_snpp`, `hotspots_noaa20`, `high_confidence_snpp`, `frp_sum_snpp` |
| `monthly_province.csv` | Agregasi bulanan per provinsi (satelit SNPP) | `month`, `province`, `hotspots`, `high_confidence`, `frp_sum` |

Preprocessing mengikuti notebook: kolom tanggal diubah menjadi datetime dan nilai kosong `frp_sum_snpp` diisi 0
(seluruhnya terjadi saat `hotspots_snpp = 0`). Tidak ada baris yang dihapus dan outlier dipertahankan.

Nama provinsi pada dataset berbahasa Inggris. Dashboard menampilkannya dalam Bahasa Indonesia (pemetaan ada di `NAMA_PROVINSI_ID`, `utils/data_loader.py`); nilai angka tidak diubah.

## Tujuan dan pertanyaan analisis

1. Mengetahui persebaran titik panas berdasarkan wilayah. Provinsi mana yang memiliki jumlah titik panas tertinggi?
2. Mengetahui perkembangan jumlah titik panas berdasarkan waktu. Bagaimana perkembangannya dari waktu ke waktu?
3. Mengidentifikasi periode dengan jumlah titik panas tertinggi. Pada bulan atau periode apa jumlahnya paling tinggi?

## Fitur dashboard

- **Filter global** (sidebar): rentang tahun dan provinsi. Filter memengaruhi semua halaman.
- **Ringkasan**: empat KPI (total titik panas, wilayah tertinggi, periode tertinggi, jumlah provinsi), dua grafik ringkas (Top 5 wilayah dan tren harian), dan tiga pertanyaan analisis.
- **Persebaran Geospasial**: `scatter_geo` Plotly dengan koordinat pusat provinsi dari notebook; ukuran dan warna gelembung = total titik panas.
- **Tren Titik Panas**: total harian dan rata-rata bergerak 7 periode (data daily, `hotspots_snpp`).
- **Distribusi Provinsi**: ranking Top 5 atau Top 10 (data monthly, `hotspots`).
- **Analisis Temporal**: 10 periode bulan-tahun tertinggi dan rata-rata per bulan kalender pada tahun lengkap 2013-2025.
- **Data Explorer**: tabel interaktif data harian atau bulanan, dengan unduhan CSV.
- **Quick Insight** di tiap halaman disembunyikan dalam panah (expander) dan dibuka dengan klik.
- **Insight dan Rekomendasi**: rangkuman hasil dan rekomendasi yang diturunkan dari data aktif.

Dashboard tidak memiliki filter metrik karena notebook hanya menganalisis jumlah titik panas (`hotspots_snpp` pada daily
dan `hotspots` pada monthly). Dashboard bersifat deskriptif dan tidak memprediksi kebakaran.

## Cara menjalankan secara lokal

1. Unduh `daily_province.csv` dan `monthly_province.csv` dari Kaggle, lalu letakkan di folder `data/`.
2. Jalankan:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Dashboard terbuka di http://localhost:8501.

## Deploy ke Streamlit Community Cloud

1. Pastikan folder `data/` berisi kedua file CSV, lalu push seluruh project ke repository GitHub.
2. Buka https://share.streamlit.io dan masuk dengan akun GitHub.
3. Pilih **Create app**, lalu pilih repository dan branch.
4. Isi **Main file path** dengan `app.py`.
5. Klik **Deploy**. Streamlit Cloud memasang dependency dari `requirements.txt` secara otomatis.

Catatan: batas ukuran file GitHub adalah 100 MB per file. Jika CSV melebihi batas tersebut, gunakan Git LFS.

## Struktur folder

```text
project/
├── .devcontainer/
│   └── devcontainer.json
├── .streamlit/
│   └── config.toml          # tema warna
├── data/
│   ├── daily_province.csv
│   └── monthly_province.csv
├── utils/
│   ├── __init__.py
│   ├── data_loader.py       # load CSV, preprocessing, koordinat provinsi
│   ├── analysis.py          # KPI, agregasi, ranking, insight dinamis
│   ├── charts.py            # chart Plotly dan helper visual
│   ├── icons.py             # ikon Lucide (SVG inline)
│   └── styles.py            # CSS dashboard
├── app.py
├── requirements.txt
├── README.md
└── DV_PA1_code_Triobyte.ipynb
```

## Ikon

Ikon memakai [Lucide](https://lucide.dev) (lisensi ISC). Path SVG disalin dari paket `lucide-static` ke `utils/icons.py`,
sehingga tidak ada dependency tambahan.
