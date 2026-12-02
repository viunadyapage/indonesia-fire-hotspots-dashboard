"""Fungsi analisis untuk dashboard.

Setiap agregasi mengikuti notebook (DV_PA1_code_Triobyte.ipynb):

- Pertanyaan 1 (provinsi tertinggi)  : data monthly, jumlah `hotspots` per provinsi.
- Pertanyaan 2 (perkembangan waktu)  : data daily, jumlah `hotspots_snpp` per tanggal,
                                       beserta rata-rata bergerak 7 periode.
- Pertanyaan 3 (periode tertinggi)   : data monthly, jumlah `hotspots` per bulan;
                                       10 periode tertinggi dan rata-rata per bulan
                                       kalender pada tahun lengkap 2013-2025.

Semua angka dan kalimat insight dihitung dari dataframe yang sedang aktif
(setelah filter), tidak ada angka yang ditulis manual.
"""

import pandas as pd

from utils.data_loader import KOORDINAT_PROVINSI

NAMA_BULAN = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}

# Notebook 4.3: rata-rata per bulan kalender memakai tahun lengkap saja.
# 2012 dikeluarkan karena data dimulai 20 Januari 2012, 2026 karena belum lengkap.
TAHUN_LENGKAP_AWAL = 2013
TAHUN_LENGKAP_AKHIR = 2025

# Jumlah titik panas pada peta diberi label untuk 5 provinsi teratas (notebook 4.1).
JUMLAH_LABEL_PETA = 5


# --------------------------------------------------------------------------- #
# Format teks
# --------------------------------------------------------------------------- #
def format_angka(nilai: float) -> str:
    """Format angka bulat gaya Indonesia: 678910 -> '678.910'."""
    return f"{nilai:,.0f}".replace(",", ".")


def format_label_periode(tanggal: pd.Timestamp) -> str:
    """Timestamp bulanan -> 'Oktober 2015'."""
    return f"{NAMA_BULAN[tanggal.month]} {tanggal.year}"


def format_tanggal(tanggal: pd.Timestamp) -> str:
    """Timestamp harian -> '18 November 2026'."""
    return f"{tanggal.day} {NAMA_BULAN[tanggal.month]} {tanggal.year}"


# --------------------------------------------------------------------------- #
# Filter global
# --------------------------------------------------------------------------- #
def terapkan_filter(
    df: pd.DataFrame,
    kolom_waktu: str,
    rentang_tahun: tuple[int, int],
    provinsi: list[str],
) -> pd.DataFrame:
    """Saring dataframe berdasarkan rentang tahun dan daftar provinsi.

    Daftar provinsi kosong berarti semua provinsi.
    """
    tahun = df[kolom_waktu].dt.year
    mask = tahun.between(rentang_tahun[0], rentang_tahun[1])
    if provinsi:
        mask &= df["province"].isin(provinsi)
    return df.loc[mask]


def daftar_tahun(df_monthly: pd.DataFrame) -> list[int]:
    """Tahun yang tersedia pada data (urut naik)."""
    return sorted(df_monthly["month"].dt.year.dropna().astype(int).unique().tolist())


def catatan_kelengkapan_data(df_daily: pd.DataFrame) -> list[str]:
    """Catatan tentang tahun awal/akhir yang belum lengkap, dihitung dari data."""
    awal, akhir = df_daily["date"].min(), df_daily["date"].max()
    catatan = []
    if (awal.month, awal.day) != (1, 1):
        catatan.append(f"Data harian dimulai {format_tanggal(awal)}, sehingga {awal.year} belum satu tahun penuh.")
    if (akhir.month, akhir.day) != (12, 31):
        catatan.append(f"Data harian berakhir {format_tanggal(akhir)}, sehingga {akhir.year} belum lengkap.")
    return catatan


# --------------------------------------------------------------------------- #
# Agregasi (mengikuti notebook)
# --------------------------------------------------------------------------- #
def total_per_provinsi(df_monthly: pd.DataFrame) -> pd.Series:
    """Total `hotspots` per provinsi, urut dari tertinggi (notebook 4.1)."""
    return df_monthly.groupby("province")["hotspots"].sum().sort_values(ascending=False)


def total_harian(df_daily: pd.DataFrame) -> pd.Series:
    """Total `hotspots_snpp` seluruh provinsi per tanggal (notebook 4.2)."""
    return df_daily.groupby("date")["hotspots_snpp"].sum().sort_index()


def rata_bergerak_7(harian: pd.Series) -> pd.Series:
    """Rata-rata bergerak 7 periode, window=7 seperti di notebook 4.2."""
    return harian.rolling(window=7).mean()


def total_bulanan(df_monthly: pd.DataFrame) -> pd.Series:
    """Total `hotspots` seluruh provinsi per bulan (notebook 4.3)."""
    return df_monthly.groupby("month")["hotspots"].sum().sort_index()


def periode_tertinggi(bulanan: pd.Series, jumlah: int = 10) -> pd.Series:
    """`jumlah` periode bulan-tahun dengan titik panas tertinggi (notebook 4.3)."""
    return bulanan.nlargest(jumlah)


def pola_per_bulan_kalender(
    bulanan: pd.Series, rentang_tahun: tuple[int, int]
) -> tuple[pd.Series, tuple[int, int]]:
    """Rata-rata total bulanan per bulan kalender pada tahun lengkap (notebook 4.3).

    Rentang tahun lengkap (2013-2025) dipotong dengan rentang tahun pada filter.
    Mengembalikan (rata-rata per bulan dengan indeks nama bulan, rentang tahun yang dipakai).
    """
    awal = max(TAHUN_LENGKAP_AWAL, rentang_tahun[0])
    akhir = min(TAHUN_LENGKAP_AKHIR, rentang_tahun[1])
    data = bulanan[(bulanan.index.year >= awal) & (bulanan.index.year <= akhir)]
    if data.empty:
        return pd.Series(dtype=float), (awal, akhir)

    pola = data.groupby(data.index.month).mean()
    pola.index = [NAMA_BULAN[bulan] for bulan in pola.index]
    return pola, (awal, akhir)


def siapkan_data_geo(per_provinsi: pd.Series) -> tuple[pd.DataFrame, list[str]]:
    """Dataframe geospasial seperti notebook 4.1 (Provinsi, Total Titik Panas, lat, lon, label).

    Mengembalikan juga daftar provinsi yang tidak memiliki koordinat (seharusnya kosong).
    """
    geo = per_provinsi.reset_index()
    geo.columns = ["Provinsi", "Total Titik Panas"]
    geo["lat"] = geo["Provinsi"].map(lambda p: KOORDINAT_PROVINSI.get(p, (None, None))[0])
    geo["lon"] = geo["Provinsi"].map(lambda p: KOORDINAT_PROVINSI.get(p, (None, None))[1])
    geo["label"] = geo["Provinsi"].where(
        geo["Total Titik Panas"].rank(ascending=False) <= JUMLAH_LABEL_PETA, ""
    )
    tanpa_koordinat = geo.loc[geo["lat"].isnull(), "Provinsi"].tolist()
    return geo.dropna(subset=["lat", "lon"]), tanpa_koordinat


# --------------------------------------------------------------------------- #
# KPI
# --------------------------------------------------------------------------- #
def hitung_kpi(df_monthly: pd.DataFrame) -> dict:
    """KPI ringkasan dari data bulanan yang sudah difilter."""
    per_provinsi = total_per_provinsi(df_monthly)
    bulanan = total_bulanan(df_monthly)
    return {
        "total": per_provinsi.sum(),
        "provinsi_tertinggi": per_provinsi.index[0],
        "total_provinsi_tertinggi": per_provinsi.iloc[0],
        "periode_tertinggi": bulanan.idxmax(),
        "total_periode_tertinggi": bulanan.max(),
        "jumlah_provinsi": df_monthly["province"].nunique(),
    }


# --------------------------------------------------------------------------- #
# Insight dinamis (hanya menyatakan hasil hitungan, tanpa klaim sebab-akibat)
# --------------------------------------------------------------------------- #
def insight_provinsi(per_provinsi: pd.Series) -> list[str]:
    total = per_provinsi.sum()
    teratas = per_provinsi.index[0]
    nilai_teratas = per_provinsi.iloc[0]
    kalimat = [
        f"Berdasarkan data yang ditampilkan, provinsi dengan jumlah titik panas tertinggi adalah "
        f"**{teratas}** dengan total **{format_angka(nilai_teratas)}** titik panas."
    ]
    if total > 0 and len(per_provinsi) > 1:
        kalimat.append(
            f"Jumlah tersebut setara {f'{nilai_teratas / total * 100:.1f}'.replace('.', ',')}% dari total titik panas pada data yang ditampilkan."
        )
    if len(per_provinsi) >= 3:
        lima = per_provinsi.head(5)
        urutan = ", ".join(f"{p} ({format_angka(n)})" for p, n in lima.items())
        kalimat.append(f"{len(lima)} provinsi teratas: {urutan}.")
    return kalimat


def insight_tren(harian: pd.Series, bergerak: pd.Series) -> list[str]:
    puncak_tanggal = harian.idxmax()
    kalimat = [
        f"Jumlah titik panas harian tertinggi pada data yang ditampilkan terjadi pada "
        f"**{format_tanggal(puncak_tanggal)}**, yaitu **{format_angka(harian.max())}** titik panas dalam satu hari."
    ]
    if bergerak.notna().any():
        puncak_bergerak = bergerak.idxmax()
        kalimat.append(
            f"Rata-rata bergerak 7 periode mencapai nilai tertinggi **{format_angka(bergerak.max())}** "
            f"titik panas, tercatat pada {format_tanggal(puncak_bergerak)}."
        )
    kalimat.append(
        f"Data mencakup {format_tanggal(harian.index.min())} sampai {format_tanggal(harian.index.max())}."
    )
    return kalimat


def insight_temporal(
    bulanan: pd.Series,
    pola: pd.Series,
    rentang_pola: tuple[int, int],
) -> list[str]:
    tertinggi = periode_tertinggi(bulanan)
    periode_teratas = tertinggi.index[0]
    kalimat = [
        f"Periode dengan jumlah titik panas tertinggi adalah **{format_label_periode(periode_teratas)}** "
        f"dengan total **{format_angka(tertinggi.iloc[0])}** titik panas."
    ]
    if len(tertinggi) > 1:
        kedua = tertinggi.index[1]
        kalimat.append(
            f"Urutan kedua adalah {format_label_periode(kedua)} dengan {format_angka(tertinggi.iloc[1])} titik panas."
        )

    ago_okt = sum(1 for tanggal in tertinggi.index if tanggal.month in (8, 9, 10))
    kalimat.append(
        f"Dari {len(tertinggi)} periode tertinggi, {ago_okt} berada pada bulan Agustus sampai Oktober."
    )

    if not pola.empty:
        bulan_puncak = pola.idxmax()
        kalimat.append(
            f"Berdasarkan rata-rata per bulan kalender pada tahun {rentang_pola[0]}-{rentang_pola[1]}, "
            f"bulan dengan rata-rata tertinggi adalah **{bulan_puncak}** ({format_angka(pola.max())} titik panas)."
        )
    return kalimat


# --------------------------------------------------------------------------- #
# Rekomendasi (diturunkan dari hasil di atas)
# --------------------------------------------------------------------------- #
def susun_rekomendasi(
    per_provinsi: pd.Series,
    bulanan: pd.Series,
    pola: pd.Series,
) -> list[tuple[str, str]]:
    """Daftar (judul, isi) rekomendasi yang merujuk langsung pada hasil data aktif."""
    rekomendasi = []

    lima = per_provinsi.head(5)
    rekomendasi.append((
        "Prioritas pemantauan wilayah",
        f"Pemantauan dapat diprioritaskan pada {', '.join(lima.index)}, yaitu provinsi dengan "
        f"total titik panas tertinggi pada data yang ditampilkan.",
    ))

    if not pola.empty:
        tiga_bulan = pola.nlargest(3).index.tolist()
        urutan_kalender = [b for b in NAMA_BULAN.values() if b in tiga_bulan]
        rekomendasi.append((
            "Prioritas pemantauan waktu",
            f"Intensitas pemantauan dapat ditingkatkan pada {', '.join(urutan_kalender)}, yaitu tiga bulan "
            f"kalender dengan rata-rata titik panas tertinggi.",
        ))

    periode_teratas = bulanan.idxmax()
    rekomendasi.append((
        "Periode puncak sebagai pembanding",
        f"{format_label_periode(periode_teratas)} ({format_angka(bulanan.max())} titik panas) dapat dijadikan "
        f"pembanding saat menilai besarnya jumlah titik panas pada periode lain.",
    ))

    rekomendasi.append((
        "Keterbatasan penggunaan hasil",
        "Peta menempatkan gelembung pada pusat provinsi, bukan pada lokasi titik api yang sebenarnya, sehingga "
        "hasilnya sesuai untuk membandingkan antarprovinsi. Penentuan lokasi pemantauan yang lebih rinci "
        "memerlukan data lokasi titik api. Dashboard ini bersifat deskriptif dan tidak memprediksi kebakaran.",
    ))
    return rekomendasi
