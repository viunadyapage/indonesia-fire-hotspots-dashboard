"""Pemuatan dan preprocessing data untuk dashboard Indonesia Fire Hotspots.

Preprocessing di sini hanya mengulang langkah yang sudah dilakukan di notebook
(DV_PA1_code_Triobyte.ipynb, bagian 2.4 dan 2.6):

1. Kolom tanggal (`date` pada daily, `month` pada monthly) diubah menjadi datetime.
2. Nilai kosong pada `frp_sum_snpp` (daily) diisi 0. Seluruh nilai kosong tersebut
   terjadi pada baris dengan `hotspots_snpp = 0` (structural missing).

Tidak ada baris yang dihapus dan tidak ada nilai outlier yang diubah.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
FILE_DAILY = DATA_DIR / "daily_province.csv"
FILE_MONTHLY = DATA_DIR / "monthly_province.csv"

KOLOM_DAILY = [
    "date",
    "province",
    "hotspots_snpp",
    "hotspots_noaa20",
    "high_confidence_snpp",
    "frp_sum_snpp",
]
KOLOM_MONTHLY = ["month", "province", "hotspots", "high_confidence", "frp_sum"]

# Koordinat pusat provinsi (perkiraan) yang dipakai di notebook, bagian 4.1.
# Kunci memakai nama provinsi pada dataset (Bahasa Inggris). Koordinat ini adalah pusat
# provinsi, bukan lokasi titik api yang sebenarnya.
_KOORDINAT_ASLI = {
    "Aceh": (4.7, 96.7),
    "North Sumatra": (2.1, 99.5),
    "West Sumatra": (-0.9, 100.4),
    "Riau": (0.5, 101.7),
    "Riau Islands": (1.0, 104.5),
    "Jambi": (-1.6, 103.6),
    "South Sumatra": (-3.2, 104.2),
    "Bangka-Belitung Islands": (-2.7, 106.4),
    "Bengkulu": (-3.8, 102.3),
    "Lampung": (-4.9, 105.0),
    "Banten": (-6.4, 106.1),
    "Jakarta Special Capital Region": (-6.2, 106.85),
    "West Java": (-6.9, 107.6),
    "Central Java": (-7.2, 110.2),
    "Special Region of Yogyakarta": (-7.9, 110.4),
    "East Java": (-7.7, 112.2),
    "Bali": (-8.4, 115.2),
    "West Nusa Tenggara": (-8.65, 117.4),
    "East Nusa Tenggara": (-9.5, 121.0),
    "West Kalimantan": (0.0, 110.8),
    "Central Kalimantan": (-1.7, 113.4),
    "South Kalimantan": (-3.0, 115.3),
    "East Kalimantan": (0.5, 116.4),
    "North Kalimantan": (3.1, 116.0),
    "North Sulawesi": (1.0, 124.5),
    "Gorontalo": (0.7, 122.4),
    "Central Sulawesi": (-1.4, 121.4),
    "West Sulawesi": (-2.5, 119.4),
    "South Sulawesi": (-3.7, 120.0),
    "Southeast Sulawesi": (-4.1, 122.1),
    "Maluku": (-3.2, 129.5),
    "North Maluku": (1.6, 127.8),
    "West Papua": (-1.3, 133.0),
    "Papua": (-4.0, 138.0),
}


# Nama provinsi pada dataset berbahasa Inggris; dashboard menampilkannya dalam Bahasa Indonesia.
# Nama yang tidak ada dalam peta ini dibiarkan seperti pada dataset.
NAMA_PROVINSI_ID = {
    "Aceh": "Aceh",
    "North Sumatra": "Sumatera Utara",
    "West Sumatra": "Sumatera Barat",
    "Riau": "Riau",
    "Riau Islands": "Kepulauan Riau",
    "Jambi": "Jambi",
    "South Sumatra": "Sumatera Selatan",
    "Bangka-Belitung Islands": "Kepulauan Bangka Belitung",
    "Bengkulu": "Bengkulu",
    "Lampung": "Lampung",
    "Banten": "Banten",
    "Jakarta Special Capital Region": "DKI Jakarta",
    "West Java": "Jawa Barat",
    "Central Java": "Jawa Tengah",
    "Special Region of Yogyakarta": "DI Yogyakarta",
    "East Java": "Jawa Timur",
    "Bali": "Bali",
    "West Nusa Tenggara": "Nusa Tenggara Barat",
    "East Nusa Tenggara": "Nusa Tenggara Timur",
    "West Kalimantan": "Kalimantan Barat",
    "Central Kalimantan": "Kalimantan Tengah",
    "South Kalimantan": "Kalimantan Selatan",
    "East Kalimantan": "Kalimantan Timur",
    "North Kalimantan": "Kalimantan Utara",
    "North Sulawesi": "Sulawesi Utara",
    "Gorontalo": "Gorontalo",
    "Central Sulawesi": "Sulawesi Tengah",
    "West Sulawesi": "Sulawesi Barat",
    "South Sulawesi": "Sulawesi Selatan",
    "Southeast Sulawesi": "Sulawesi Tenggara",
    "Maluku": "Maluku",
    "North Maluku": "Maluku Utara",
    "West Papua": "Papua Barat",
    "Papua": "Papua",
}

# Koordinat pusat provinsi dengan kunci nama Bahasa Indonesia (sama dengan nama yang tampil di dashboard).
KOORDINAT_PROVINSI = {NAMA_PROVINSI_ID[nama]: koordinat for nama, koordinat in _KOORDINAT_ASLI.items()}


def _baca_csv(path: Path, kolom_wajib: list[str], nama_kolom_waktu: str) -> pd.DataFrame:
    """Baca CSV, cek kolom wajib, lalu ubah kolom waktu menjadi datetime."""
    if not path.exists():
        raise FileNotFoundError(
            f"File `{path.name}` tidak ditemukan di folder `data/`. "
            "Unduh dataset 'Indonesia Fire Hotspots (NASA FIRMS)' dari Kaggle "
            "(danielaijdkx/indonesia-fire-hotspots-nasa-firms), lalu letakkan "
            "`daily_province.csv` dan `monthly_province.csv` di folder `data/`."
        )

    df = pd.read_csv(path)

    kolom_hilang = [k for k in kolom_wajib if k not in df.columns]
    if kolom_hilang:
        raise ValueError(
            f"File `{path.name}` tidak memiliki kolom: {', '.join(kolom_hilang)}. "
            f"Kolom yang ditemukan: {', '.join(df.columns)}."
        )

    # Sama dengan notebook: errors='coerce'. Baris yang gagal diparse menjadi NaT
    # dan otomatis tidak ikut terhitung saat difilter berdasarkan tahun.
    df[nama_kolom_waktu] = pd.to_datetime(df[nama_kolom_waktu], errors="coerce")

    # Tampilkan nama provinsi dalam Bahasa Indonesia (tidak mengubah nilai angka apa pun).
    df["province"] = df["province"].replace(NAMA_PROVINSI_ID)
    return df


@st.cache_data(show_spinner="Memuat data harian...")
def muat_data_daily() -> pd.DataFrame:
    """Data harian per provinsi (`daily_province.csv`)."""
    df = _baca_csv(FILE_DAILY, KOLOM_DAILY, "date")
    # Notebook 2.4: kosong hanya terjadi saat hotspots_snpp = 0, sehingga diisi 0.
    df["frp_sum_snpp"] = df["frp_sum_snpp"].fillna(0)
    return df


@st.cache_data(show_spinner="Memuat data bulanan...")
def muat_data_monthly() -> pd.DataFrame:
    """Data bulanan per provinsi (`monthly_province.csv`)."""
    return _baca_csv(FILE_MONTHLY, KOLOM_MONTHLY, "month")
