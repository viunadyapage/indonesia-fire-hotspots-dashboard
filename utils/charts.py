"""Fungsi pembuat chart Plotly dan helper visual (KPI card, judul bagian).

Gaya chart mengikuti notebook: warna merah untuk nilai tertinggi, oranye untuk
lainnya, skala warna YlOrRd pada peta, dan garis merah untuk rata-rata bergerak.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils import icons
from utils.analysis import format_label_periode

WARNA_MERAH = "#D62828"
WARNA_ORANYE = "orange"
WARNA_HARIAN = "#2C3E50"
WARNA_TEKS = "#1B2430"
WARNA_GRID = "#E6E9EE"
FONT = "IBM Plex Sans, Segoe UI, sans-serif"


def _terapkan_gaya_dasar(fig: go.Figure, tinggi: int = 420) -> go.Figure:
    """Gaya umum: latar transparan, font seragam, pemisah angka gaya Indonesia."""
    fig.update_layout(
        height=tinggi,
        font=dict(family=FONT, color=WARNA_TEKS, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=20, t=50, b=10),
        title=dict(font=dict(size=16), x=0, xanchor="left"),
        hoverlabel=dict(font=dict(family=FONT)),
        separators=",.",  # desimal koma, ribuan titik
    )
    return fig


# --------------------------------------------------------------------------- #
# Helper visual HTML
# --------------------------------------------------------------------------- #
def judul_halaman(ikon: str, judul: str, subjudul: str) -> str:
    return (
        f'<div class="judul-halaman">{icons.svg(ikon, 26)}'
        f'<div><h1>{judul}</h1><p>{subjudul}</p></div></div>'
    )


def judul_bagian(ikon: str, teks: str) -> str:
    return f'<h3 class="judul-bagian">{icons.svg(ikon, 18)}<span>{teks}</span></h3>'


def kartu_pertanyaan(ikon: str, judul: str, pertanyaan: str, halaman_rujukan: str) -> str:
    return (
        '<div class="kpi-kartu">'
        f'<div class="kpi-ikon">{icons.svg(ikon, 20)}</div>'
        '<div class="kpi-isi">'
        f'<div class="kpi-label">{judul}</div>'
        f'<div class="kartu-tanya">{pertanyaan}</div>'
        f'<div class="kpi-ket">Dijawab di: {halaman_rujukan}</div>'
        '</div></div>'
    )


def kartu_kpi(ikon: str, label: str, nilai: str, keterangan: str = "") -> str:
    ket = f'<div class="kpi-ket">{keterangan}</div>' if keterangan else ""
    return (
        '<div class="kpi-kartu">'
        f'<div class="kpi-ikon">{icons.svg(ikon, 20)}</div>'
        '<div class="kpi-isi">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-nilai">{nilai}</div>'
        f"{ket}</div></div>"
    )


# --------------------------------------------------------------------------- #
# Chart geospasial (notebook 4.1)
# --------------------------------------------------------------------------- #
def peta_titik_panas(geo: pd.DataFrame, rentang_tahun: tuple[int, int]) -> go.Figure:
    """scatter_geo: ukuran dan warna gelembung = Total Titik Panas, label untuk top 5."""
    fig = px.scatter_geo(
        geo,
        lat="lat",
        lon="lon",
        size="Total Titik Panas",
        color="Total Titik Panas",
        hover_name="Provinsi",
        text="label",
        hover_data={"lat": False, "lon": False, "Total Titik Panas": ":,.0f", "label": False},
        color_continuous_scale="YlOrRd",
        size_max=55,
        title=f"Persebaran Total Titik Panas Berdasarkan Provinsi ({rentang_tahun[0]}-{rentang_tahun[1]})",
    )
    fig.update_traces(textposition="top center")
    fig.update_geos(
        lataxis_range=[-12, 7],
        lonaxis_range=[94, 142],
        showland=True,
        landcolor="#EEEEEE",
        showcountries=True,
        countrycolor="gray",
        showocean=True,
        oceancolor="#DCEBFA",
    )
    _terapkan_gaya_dasar(fig, tinggi=620)
    fig.update_layout(
        margin=dict(l=0, r=0, t=50, b=0),
        coloraxis_colorbar=dict(title="Total Titik Panas", thickness=14),
    )
    return fig


# --------------------------------------------------------------------------- #
# Chart tren harian (notebook 4.2)
# --------------------------------------------------------------------------- #
def tren_harian(
    harian: pd.Series,
    bergerak: pd.Series,
    tampilkan_harian: bool = True,
    tampilkan_bergerak: bool = True,
    ringkas: bool = False,
) -> go.Figure:
    fig = go.Figure()
    if tampilkan_harian:
        fig.add_trace(go.Scatter(
            x=harian.index, y=harian.values, mode="lines", name="Jumlah Titik Panas Harian",
            line=dict(color=WARNA_HARIAN, width=1), opacity=0.45,
            hovertemplate="%{x|%d/%m/%Y}<br>Titik panas: %{y:,.0f}<extra></extra>",
        ))
    if tampilkan_bergerak:
        fig.add_trace(go.Scatter(
            x=bergerak.index, y=bergerak.values, mode="lines", name="Rata-rata Bergerak (7 Periode)",
            line=dict(color=WARNA_MERAH, width=2),
            hovertemplate="%{x|%d/%m/%Y}<br>Rata-rata 7 periode: %{y:,.0f}<extra></extra>",
        ))
    _terapkan_gaya_dasar(fig, tinggi=420 if ringkas else 500)
    fig.update_layout(
        title=dict(text="Tren Perkembangan Jumlah Titik Panas di Indonesia", y=0.96, yanchor="top"),
        xaxis=dict(
            title="Tanggal", showgrid=False, rangeslider=dict(visible=not ringkas, thickness=0.06),
            hoverformat="%d/%m/%Y",
            tickformatstops=[
                dict(dtickrange=[None, "M1"], value="%d/%m/%Y"),
                dict(dtickrange=["M1", "M12"], value="%m/%Y"),
                dict(dtickrange=["M12", None], value="%Y"),
            ],
        ),
        yaxis=dict(title="Jumlah Titik Panas", gridcolor=WARNA_GRID, zeroline=False),
        # legenda ditaruh tepat di atas area plot, di bawah judul, agar tidak bertabrakan
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(l=10, r=20, t=100, b=10),
        hovermode="x unified",
    )
    return fig


# --------------------------------------------------------------------------- #
# Chart ranking provinsi (notebook 4.1, top 5)
# --------------------------------------------------------------------------- #
def ranking_provinsi(per_provinsi: pd.Series, jumlah: int) -> go.Figure:
    data = per_provinsi.head(jumlah).sort_values()  # terbesar di posisi paling atas
    warna = [WARNA_ORANYE] * (len(data) - 1) + [WARNA_MERAH]
    fig = go.Figure(go.Bar(
        x=data.values, y=data.index, orientation="h", marker_color=warna,
        text=data.values, texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>Titik panas: %{x:,.0f}<extra></extra>",
    ))
    _terapkan_gaya_dasar(fig, tinggi=max(320, 60 * len(data) + 120))
    fig.update_layout(
        title=f"{len(data)} Provinsi dengan Total Titik Panas Tertinggi",
        xaxis=dict(title="Jumlah Titik Panas", gridcolor=WARNA_GRID, zeroline=False),
        yaxis=dict(title=""),
        margin=dict(l=10, r=60, t=50, b=10),
    )
    return fig


# --------------------------------------------------------------------------- #
# Chart temporal (notebook 4.3)
# --------------------------------------------------------------------------- #
def periode_tertinggi_bar(top: pd.Series) -> go.Figure:
    data = top.sort_values()
    label = [format_label_periode(t) for t in data.index]
    warna = [WARNA_ORANYE] * (len(data) - 1) + [WARNA_MERAH]
    fig = go.Figure(go.Bar(
        x=data.values, y=label, orientation="h", marker_color=warna,
        text=data.values, texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>Titik panas: %{x:,.0f}<extra></extra>",
    ))
    _terapkan_gaya_dasar(fig, tinggi=max(340, 44 * len(data) + 120))
    fig.update_layout(
        title=f"{len(data)} Periode dengan Jumlah Titik Panas Tertinggi",
        xaxis=dict(title="Jumlah Titik Panas", gridcolor=WARNA_GRID, zeroline=False),
        yaxis=dict(title="Periode Bulan-Tahun", type="category"),
        margin=dict(l=10, r=70, t=50, b=10),
    )
    return fig


def pola_bulanan_bar(pola: pd.Series, rentang_pola: tuple[int, int]) -> go.Figure:
    posisi_puncak = list(pola.index).index(pola.idxmax())
    warna = [WARNA_ORANYE] * len(pola)
    warna[posisi_puncak] = WARNA_MERAH
    fig = go.Figure(go.Bar(
        x=list(pola.index), y=pola.values, marker_color=warna,
        text=pola.values, texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False,
        hovertemplate="<b>%{x}</b><br>Rata-rata titik panas: %{y:,.0f}<extra></extra>",
    ))
    _terapkan_gaya_dasar(fig, tinggi=440)
    fig.update_layout(
        title=f"Rata-rata Jumlah Titik Panas Berdasarkan Bulan ({rentang_pola[0]}-{rentang_pola[1]})",
        xaxis=dict(title="Bulan", categoryorder="array", categoryarray=list(pola.index)),
        yaxis=dict(title="Rata-rata Jumlah Titik Panas", gridcolor=WARNA_GRID, zeroline=False),
        margin=dict(l=10, r=20, t=50, b=10),
    )
    return fig
