"""Indonesia Fire Hotspots Dashboard.

Dashboard Streamlit berdasarkan notebook DV_PA1_code_Triobyte.ipynb
(Indonesia Fire Hotspots, NASA FIRMS, Kaggle).

Jalankan dengan:  streamlit run app.py
"""

import streamlit as st

from utils import analysis as an
from utils import charts as ch
from utils import data_loader as dl
from utils import icons, styles

# --------------------------------------------------------------------------- #
# Konfigurasi halaman
# --------------------------------------------------------------------------- #
st.set_page_config(
    page_title="Indonesia Fire Hotspots",
    layout="wide",
    initial_sidebar_state="expanded",
)

MENU = {
    "Ringkasan": "layout-dashboard",
    "Persebaran Geospasial": "map",
    "Tren Titik Panas": "chart-line",
    "Distribusi Provinsi": "chart-bar",
    "Analisis Temporal": "calendar",
    "Data Explorer": "database",
    "Insight dan Rekomendasi": "lightbulb",
}

st.markdown(styles.bangun_css(list(MENU.values())), unsafe_allow_html=True)


def tampilkan_judul(ikon: str, judul: str, subjudul: str) -> None:
    st.markdown(ch.judul_halaman(ikon, judul, subjudul), unsafe_allow_html=True)


def tampilkan_bagian(ikon: str, teks: str) -> None:
    st.markdown(ch.judul_bagian(ikon, teks), unsafe_allow_html=True)


def tampilkan_insight_lipat(label: str, kalimat: list[str]) -> None:
    """Insight disembunyikan dalam panah (expander); pengguna klik untuk membukanya."""
    with st.expander(label):
        for isi in kalimat:
            st.markdown(f"- {isi}")


# --------------------------------------------------------------------------- #
# Memuat data
# --------------------------------------------------------------------------- #
try:
    df_daily = dl.muat_data_daily()
    df_monthly = dl.muat_data_monthly()
except (FileNotFoundError, ValueError) as galat:
    st.error(str(galat))
    st.stop()

# --------------------------------------------------------------------------- #
# Sidebar: nama dashboard, filter global, navigasi
# --------------------------------------------------------------------------- #
tahun_tersedia = an.daftar_tahun(df_monthly)

with st.sidebar:
    st.markdown(
        f'<div class="brand"><div class="brand-ikon">{icons.svg("flame", 20)}</div>'
        '<div class="brand-nama">Indonesia Fire Hotspots</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="label-sidebar">{icons.svg("sliders-horizontal", 16)}<span>Filter Data</span></div>',
        unsafe_allow_html=True,
    )
    rentang_tahun = st.select_slider(
        "Tahun",
        options=tahun_tersedia,
        value=(tahun_tersedia[0], tahun_tersedia[-1]),
    )
    provinsi_dipilih = st.multiselect(
        "Provinsi",
        options=sorted(df_monthly["province"].unique()),
        placeholder="Semua provinsi",
    )
    for catatan in an.catatan_kelengkapan_data(df_daily):
        st.caption(catatan)

    st.markdown(
        f'<div class="label-sidebar">{icons.svg("layers", 16)}<span>Navigasi</span></div>',
        unsafe_allow_html=True,
    )
    halaman = st.radio("Navigasi", list(MENU), label_visibility="collapsed")

# --------------------------------------------------------------------------- #
# Terapkan filter global lalu hitung agregasi yang dipakai banyak halaman
# --------------------------------------------------------------------------- #
monthly_f = an.terapkan_filter(df_monthly, "month", rentang_tahun, provinsi_dipilih)
daily_f = an.terapkan_filter(df_daily, "date", rentang_tahun, provinsi_dipilih)

if monthly_f.empty or daily_f.empty:
    st.warning("Tidak ada data untuk kombinasi filter yang dipilih. Ubah rentang tahun atau pilihan provinsi.")
    st.stop()

per_provinsi = an.total_per_provinsi(monthly_f)
bulanan = an.total_bulanan(monthly_f)
harian = an.total_harian(daily_f)
bergerak_7 = an.rata_bergerak_7(harian)
pola_bulan, rentang_pola = an.pola_per_bulan_kalender(bulanan, rentang_tahun)

teks_provinsi = "semua provinsi" if not provinsi_dipilih else f"{len(provinsi_dipilih)} provinsi terpilih"
konteks_filter = f"Tahun {rentang_tahun[0]}-{rentang_tahun[1]}, {teks_provinsi}."


# --------------------------------------------------------------------------- #
# Halaman
# --------------------------------------------------------------------------- #
def halaman_ringkasan() -> None:
    tampilkan_judul(
        "layout-dashboard",
        "Ringkasan",
        "Gambaran umum jumlah titik panas di Indonesia berdasarkan data NASA FIRMS.",
    )
    st.caption(f"Filter aktif: {konteks_filter}")

    kpi = an.hitung_kpi(monthly_f)
    kolom = st.columns(4, gap="medium")
    kartu = [
        ("flame", "Total Titik Panas", an.format_angka(kpi["total"]), "Jumlah deteksi pada data yang ditampilkan"),
        (
            "map-pin",
            "Wilayah dengan Titik Panas Tertinggi",
            kpi["provinsi_tertinggi"],
            f"{an.format_angka(kpi['total_provinsi_tertinggi'])} titik panas",
        ),
        (
            "calendar-range",
            "Periode dengan Titik Panas Tertinggi",
            an.format_label_periode(kpi["periode_tertinggi"]),
            f"{an.format_angka(kpi['total_periode_tertinggi'])} titik panas",
        ),
        ("layers", "Jumlah Provinsi yang Dianalisis", str(kpi["jumlah_provinsi"]), "Provinsi pada data yang ditampilkan"),
    ]
    for isi_kolom, (ikon, label, nilai, keterangan) in zip(kolom, kartu):
        isi_kolom.markdown(ch.kartu_kpi(ikon, label, nilai, keterangan), unsafe_allow_html=True)

    st.caption(
        "Seluruh KPI dihitung dari data bulanan (monthly_province.csv) sesuai filter yang aktif."
    )

    tampilkan_bagian("chart-bar", "Gambaran Singkat")
    kolom_ranking, kolom_tren = st.columns(2, gap="medium")
    with kolom_ranking:
        st.plotly_chart(ch.ranking_provinsi(per_provinsi, 5), width="stretch")
    with kolom_tren:
        st.plotly_chart(ch.tren_harian(harian, bergerak_7, ringkas=True), width="stretch")
    st.caption(
        "Versi ringkas. Grafik lengkap ada di halaman Distribusi Provinsi dan Tren Titik Panas."
    )

    tampilkan_bagian("info", "Pertanyaan Analisis")
    pertanyaan = [
        ("map", "Pertanyaan 1", "Provinsi mana yang memiliki jumlah titik panas tertinggi?",
         "Persebaran Geospasial dan Distribusi Provinsi"),
        ("chart-line", "Pertanyaan 2", "Bagaimana perkembangan jumlah titik panas di Indonesia dari waktu ke waktu?",
         "Tren Titik Panas"),
        ("calendar", "Pertanyaan 3", "Pada bulan atau periode apa jumlah titik panas mencapai tingkat tertinggi?",
         "Analisis Temporal"),
    ]
    for isi_kolom, (ikon, judul, teks, rujukan) in zip(st.columns(3, gap="medium"), pertanyaan):
        isi_kolom.markdown(ch.kartu_pertanyaan(ikon, judul, teks, rujukan), unsafe_allow_html=True)


def halaman_geospasial() -> None:
    tampilkan_judul(
        "map",
        "Persebaran Geospasial",
        "Perbandingan total titik panas antarprovinsi pada peta Indonesia.",
    )
    tampilkan_bagian("map-pin", "Peta Persebaran Titik Panas di Indonesia")

    geo, tanpa_koordinat = an.siapkan_data_geo(per_provinsi)
    if tanpa_koordinat:
        st.warning(
            "Provinsi berikut tidak memiliki koordinat dan tidak tampil pada peta: "
            + ", ".join(tanpa_koordinat)
        )
    st.plotly_chart(ch.peta_titik_panas(geo, rentang_tahun), width="stretch")

    kiri, kanan = st.columns([3, 2], gap="medium")
    with kiri:
        with st.container(border=True):
            st.markdown('<div class="sub-judul">Cara membaca peta</div>', unsafe_allow_html=True)
            st.markdown(
                "Setiap gelembung mewakili satu provinsi. Semakin besar dan semakin gelap gelembungnya, "
                "semakin tinggi total titik panas provinsi tersebut pada filter yang aktif. "
                "Arahkan kursor ke gelembung untuk melihat nama provinsi dan jumlah titik panas. "
                f"Label nama ditampilkan untuk {an.JUMLAH_LABEL_PETA} provinsi dengan total tertinggi."
            )
    with kanan:
        with st.container(border=True):
            st.markdown('<div class="sub-judul">Catatan</div>', unsafe_allow_html=True)
            st.markdown(
                "Gelembung berada di pusat provinsi, bukan di lokasi titik api yang sebenarnya. "
                "Karena itu peta dipakai untuk membandingkan persebaran antarprovinsi."
            )
    tampilkan_insight_lipat("Lihat insight persebaran wilayah", an.insight_provinsi(per_provinsi))


def halaman_tren() -> None:
    tampilkan_judul(
        "chart-line",
        "Tren Titik Panas",
        "Perkembangan jumlah titik panas harian di Indonesia dari waktu ke waktu.",
    )
    st.caption(f"Filter aktif: {konteks_filter} Sumber: data harian, kolom hotspots_snpp.")

    kolom_a, kolom_b, _ = st.columns([1, 1, 2])
    tampil_harian = kolom_a.checkbox("Tampilkan data harian", value=True)
    tampil_bergerak = kolom_b.checkbox("Tampilkan rata-rata bergerak 7 periode", value=True)

    if not (tampil_harian or tampil_bergerak):
        st.info("Pilih minimal satu garis untuk ditampilkan.")
    else:
        st.plotly_chart(
            ch.tren_harian(harian, bergerak_7, tampil_harian, tampil_bergerak),
            width="stretch",
        )
    st.caption(
        "Garis harian menunjukkan total titik panas seluruh provinsi yang dipilih pada setiap tanggal. "
        "Rata-rata bergerak 7 periode meredam fluktuasi harian agar periode kenaikan dan penurunan lebih mudah dibaca."
    )

    tampilkan_insight_lipat("Lihat Quick Insight", an.insight_tren(harian, bergerak_7))


def halaman_provinsi() -> None:
    tampilkan_judul(
        "chart-bar",
        "Distribusi Provinsi",
        "Peringkat provinsi berdasarkan total jumlah titik panas.",
    )
    st.caption(f"Filter aktif: {konteks_filter} Sumber: data bulanan, kolom hotspots.")

    pilihan = st.radio("Jumlah provinsi yang ditampilkan", ["Top 5", "Top 10"], horizontal=True)
    jumlah = 5 if pilihan == "Top 5" else 10
    st.plotly_chart(ch.ranking_provinsi(per_provinsi, jumlah), width="stretch")

    tampilkan_insight_lipat("Lihat insight wilayah tertinggi", an.insight_provinsi(per_provinsi))

    with st.expander("Lihat seluruh provinsi"):
        tabel = per_provinsi.rename("Total Titik Panas").reset_index()
        tabel.columns = ["Provinsi", "Total Titik Panas"]
        tabel.insert(0, "Peringkat", range(1, len(tabel) + 1))
        st.dataframe(tabel, hide_index=True, width="stretch")


def halaman_temporal() -> None:
    tampilkan_judul(
        "calendar",
        "Analisis Temporal",
        "Bulan dan periode ketika jumlah titik panas mencapai tingkat tertinggi.",
    )
    st.caption(f"Filter aktif: {konteks_filter} Sumber: data bulanan, kolom hotspots.")

    tab_periode, tab_pola = st.tabs(["10 Periode Tertinggi", "Rata-rata per Bulan"])
    with tab_periode:
        st.plotly_chart(ch.periode_tertinggi_bar(an.periode_tertinggi(bulanan)), width="stretch")
        st.caption("Total titik panas seluruh provinsi yang dipilih pada setiap bulan, diurutkan dari yang tertinggi.")
    with tab_pola:
        if pola_bulan.empty:
            st.info(
                f"Rata-rata per bulan memakai tahun lengkap {an.TAHUN_LENGKAP_AWAL}-{an.TAHUN_LENGKAP_AKHIR}. "
                "Rentang tahun pada filter tidak mencakup tahun tersebut."
            )
        else:
            st.plotly_chart(ch.pola_bulanan_bar(pola_bulan, rentang_pola), width="stretch")
            st.caption(
                f"Rata-rata dihitung pada tahun lengkap saja ({an.TAHUN_LENGKAP_AWAL}-{an.TAHUN_LENGKAP_AKHIR}) "
                f"yang beririsan dengan filter tahun, yaitu {rentang_pola[0]}-{rentang_pola[1]}. "
                "Dengan begitu setiap bulan kalender memiliki jumlah tahun pengamatan yang sama."
            )

    tampilkan_insight_lipat("Lihat Quick Insight", an.insight_temporal(bulanan, pola_bulan, rentang_pola))


def halaman_data_explorer() -> None:
    tampilkan_judul(
        "database",
        "Data Explorer",
        "Lihat data harian dan bulanan per provinsi sesuai filter yang aktif.",
    )
    st.caption(f"Filter aktif: {konteks_filter}")

    pilihan = st.radio("Dataset", ["Data Harian", "Data Bulanan"], horizontal=True)
    if pilihan == "Data Harian":
        data, kolom_titik_panas, nama_file = daily_f, "hotspots_snpp", "daily_province_terfilter.csv"
        konfigurasi = {"date": st.column_config.DateColumn("date", format="YYYY-MM-DD")}
    else:
        data, kolom_titik_panas, nama_file = monthly_f, "hotspots", "monthly_province_terfilter.csv"
        konfigurasi = {"month": st.column_config.DateColumn("month", format="YYYY-MM")}

    hanya_ada_titik_panas = st.checkbox(f"Hanya tampilkan baris dengan {kolom_titik_panas} lebih dari 0")
    if hanya_ada_titik_panas:
        data = data[data[kolom_titik_panas] > 0]

    st.markdown(f"**{an.format_angka(len(data))}** baris ditampilkan.")
    st.dataframe(data, hide_index=True, width="stretch", height=520, column_config=konfigurasi)
    st.download_button(
        "Unduh data yang ditampilkan (CSV)",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name=nama_file,
        mime="text/csv",
    )
    st.caption("Nama provinsi ditampilkan dalam Bahasa Indonesia; pada file CSV asli penulisannya Bahasa Inggris.")
    if pilihan == "Data Harian":
        st.caption(
            "Sesuai notebook, nilai kosong pada frp_sum_snpp (seluruhnya terjadi saat hotspots_snpp = 0) diisi 0."
        )


def halaman_insight() -> None:
    tampilkan_judul(
        "lightbulb",
        "Insight dan Rekomendasi",
        "Rangkuman hasil analisis dan rekomendasi yang diturunkan dari data.",
    )
    st.caption(f"Filter aktif: {konteks_filter}")

    tampilkan_bagian("lightbulb", "Insight Utama")
    kolom_kiri, kolom_tengah, kolom_kanan = st.columns(3, gap="medium")
    with kolom_kiri:
        with st.container(border=True):
            st.markdown('<div class="sub-judul">Persebaran wilayah</div>', unsafe_allow_html=True)
            for kalimat in an.insight_provinsi(per_provinsi):
                st.markdown(f"- {kalimat}")
    with kolom_tengah:
        with st.container(border=True):
            st.markdown('<div class="sub-judul">Tren waktu</div>', unsafe_allow_html=True)
            for kalimat in an.insight_tren(harian, bergerak_7):
                st.markdown(f"- {kalimat}")
    with kolom_kanan:
        with st.container(border=True):
            st.markdown('<div class="sub-judul">Periode tertinggi</div>', unsafe_allow_html=True)
            for kalimat in an.insight_temporal(bulanan, pola_bulan, rentang_pola):
                st.markdown(f"- {kalimat}")

    tampilkan_bagian("lightbulb", "Rekomendasi")
    for judul, isi in an.susun_rekomendasi(per_provinsi, bulanan, pola_bulan):
        with st.container(border=True):
            st.markdown(f'<div class="sub-judul">{judul}</div>', unsafe_allow_html=True)
            st.markdown(isi)


# --------------------------------------------------------------------------- #
# Routing
# --------------------------------------------------------------------------- #
HALAMAN = {
    "Ringkasan": halaman_ringkasan,
    "Persebaran Geospasial": halaman_geospasial,
    "Tren Titik Panas": halaman_tren,
    "Distribusi Provinsi": halaman_provinsi,
    "Analisis Temporal": halaman_temporal,
    "Data Explorer": halaman_data_explorer,
    "Insight dan Rekomendasi": halaman_insight,
}
HALAMAN[halaman]()
