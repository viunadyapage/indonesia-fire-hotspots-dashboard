"""CSS kustom dashboard.

Ikon navigasi di sidebar memakai Lucide melalui CSS mask pada `st.radio`,
sehingga navigasi tetap berfungsi penuh (hanya teks) seandainya ikon tidak tampil
pada versi Streamlit tertentu.
"""

from utils import icons

WARNA_AKSEN = "#D62828"
WARNA_AKSEN_MUDA = "#FDECEA"
WARNA_TEKS = "#1B2430"
WARNA_TEKS_REDUP = "#5B6675"
WARNA_GARIS = "#E3E6EB"


def _css_ikon_navigasi(nama_ikon: list[str]) -> str:
    """Satu aturan CSS per item radio: ikon Lucide ditempel sebagai ::before."""
    aturan = []
    for urutan, nama in enumerate(nama_ikon, start=1):
        aturan.append(
            f'section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-of-type({urutan})::before '
            f'{{ -webkit-mask-image: url("{icons.data_uri(nama)}"); mask-image: url("{icons.data_uri(nama)}"); }}'
        )
    return "\n".join(aturan)


def bangun_css(nama_ikon_navigasi: list[str]) -> str:
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');

.stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp input, .stApp textarea, .stApp button {{ font-family: 'IBM Plex Sans', 'Segoe UI', sans-serif; }}
/* Ikon bawaan Streamlit (panah expander, dll.) harus tetap memakai font ikonnya */
span[data-testid="stIconMaterial"], .material-symbols-rounded, .material-icons {{
    font-family: 'Material Symbols Rounded', 'Material Icons' !important; }}
.block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1280px; }}
header[data-testid="stHeader"] {{ background: transparent; }}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {{ border-right: 1px solid {WARNA_GARIS}; }}
section[data-testid="stSidebar"] .block-container {{ padding-top: 1.5rem; }}
.brand {{ display: flex; align-items: center; gap: .6rem; margin-bottom: 1.4rem; color: {WARNA_TEKS}; }}
.brand .brand-ikon {{ display: grid; place-items: center; width: 34px; height: 34px; border-radius: 8px;
    background: {WARNA_AKSEN}; color: #fff; }}
.brand .brand-nama {{ font-size: 1.05rem; font-weight: 600; line-height: 1.15; }}
.label-sidebar {{ display: flex; align-items: center; gap: .45rem; margin: 1.1rem 0 .5rem;
    font-size: .88rem; font-weight: 600; color: {WARNA_TEKS}; }}
.label-sidebar svg {{ color: {WARNA_TEKS_REDUP}; }}

/* Navigasi: radio disamarkan menjadi daftar menu dengan ikon Lucide */
section[data-testid="stSidebar"] div[role="radiogroup"] {{ gap: .15rem; }}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
    display: flex; align-items: center; gap: .65rem; width: 100%;
    padding: .5rem .7rem; border-radius: 8px; cursor: pointer; color: {WARNA_TEKS_REDUP};
}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {{ display: none; }}
section[data-testid="stSidebar"] div[role="radiogroup"] > label::before {{
    content: ""; flex: 0 0 18px; width: 18px; height: 18px; background-color: currentColor;
    -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
    -webkit-mask-position: center; mask-position: center;
    -webkit-mask-size: contain; mask-size: contain;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] > label p {{ font-size: .95rem; margin: 0; color: inherit; }}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{ background: #F0F2F5; color: {WARNA_TEKS}; }}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {{
    background: {WARNA_AKSEN_MUDA}; color: {WARNA_AKSEN}; font-weight: 600;
}}
{_css_ikon_navigasi(nama_ikon_navigasi)}

/* ---------- Judul halaman dan bagian ---------- */
.judul-halaman {{ display: flex; align-items: flex-start; gap: .85rem; margin-bottom: 1.4rem; color: {WARNA_TEKS}; }}
.judul-halaman > svg {{ margin-top: .45rem; color: {WARNA_AKSEN}; flex: 0 0 auto; }}
.judul-halaman h1 {{ font-size: 1.85rem; font-weight: 600; line-height: 1.2; margin: 0; padding: 0; }}
.judul-halaman p {{ margin: .3rem 0 0; color: {WARNA_TEKS_REDUP}; font-size: 1rem; max-width: 70ch; }}
.judul-bagian {{ display: flex; align-items: center; gap: .5rem; margin: 1.8rem 0 .8rem; padding: 0;
    font-size: 1.15rem; font-weight: 600; color: {WARNA_TEKS}; }}
.judul-bagian svg {{ color: {WARNA_AKSEN}; }}

/* ---------- KPI ---------- */
.kpi-kartu {{ display: flex; gap: .9rem; align-items: flex-start; height: 100%;
    background: #fff; border: 1px solid {WARNA_GARIS}; border-radius: 10px; padding: 1rem 1.1rem; }}
.kpi-ikon {{ display: grid; place-items: center; flex: 0 0 38px; width: 38px; height: 38px;
    border-radius: 8px; background: {WARNA_AKSEN_MUDA}; color: {WARNA_AKSEN}; }}
.kpi-isi {{ min-width: 0; }}
.kpi-label {{ font-size: .86rem; color: {WARNA_TEKS_REDUP}; line-height: 1.3; }}
.kpi-nilai {{ font-size: 1.5rem; font-weight: 600; color: {WARNA_TEKS}; line-height: 1.25; margin-top: .15rem;
    font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }}
.kartu-tanya {{ font-size: 1rem; font-weight: 500; line-height: 1.4; color: {WARNA_TEKS}; margin-top: .2rem; }}
.kpi-ket {{ font-size: .82rem; color: {WARNA_TEKS_REDUP}; margin-top: .2rem; }}

/* ---------- Kotak berborder (insight, catatan) ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {{ background: #fff; border-color: {WARNA_GARIS}; border-radius: 10px; }}
div[data-testid="stPlotlyChart"] {{ background: #fff; border: 1px solid {WARNA_GARIS}; border-radius: 10px; padding: .4rem; }}
.sub-judul {{ font-size: 1rem; font-weight: 600; color: {WARNA_TEKS}; margin: 0 0 .4rem; }}

/* ---------- Layar sempit (ponsel) ---------- */
@media (max-width: 640px) {{
    .block-container {{ padding: 1.2rem 1rem 2rem; }}
    .judul-halaman h1 {{ font-size: 1.4rem; }}
    .judul-halaman p {{ font-size: .92rem; }}
    .kpi-nilai {{ font-size: 1.25rem; }}
}}
</style>
"""
