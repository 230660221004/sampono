```python
# ============================================================
# DASHBOARD PENJUALAN SAMPONO
# Modern Dark Analytics | Streamlit
# Versi final: validasi, visualisasi, rekonsiliasi, dan UX
# ============================================================

import io
import os
import re
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter


# ============================================================
# 1. KONFIGURASI APLIKASI
# ============================================================

st.set_page_config(
    page_title="Sampono | Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Palet Modern Dark
NAVY = "#101827"
PANEL = "#182438"
PANEL_2 = "#202F45"
BIRU = "#60A5FA"
JINGGA = "#F59E0B"
HIJAU = "#34D399"
MERAH = "#FB7185"
PUTIH = "#F1F5F9"
ABU = "#94A3B8"
GRID = "#34445B"

PETA_WARNA = {
    "Baccarat": JINGGA,
    "Dior Sauvage": BIRU,
    "Afnan 9pm Rebel": "#A78BFA",
    "Desire Blue": "#38BDF8",
}

FONT = next(
    (
        f.name
        for f in fm.fontManager.ttflist
        if f.name in ["Inter", "Arial", "Liberation Sans", "DejaVu Sans"]
    ),
    "DejaVu Sans"
)

plt.rcParams.update({
    "font.family": FONT,
    "figure.facecolor": NAVY,
    "axes.facecolor": PANEL,
    "axes.edgecolor": GRID,
    "axes.labelcolor": ABU,
    "axes.titlecolor": PUTIH,
    "xtick.color": ABU,
    "ytick.color": ABU,
    "text.color": PUTIH,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.65,
    "savefig.facecolor": NAVY,
})

# ============================================================
# 2. CUSTOM CSS - MODERN DARK
# ============================================================

st.markdown("""
<style>
    .stApp {
        background: #101827;
        color: #F1F5F9;
    }

    [data-testid="stHeader"] {
        background: rgba(16, 24, 39, 0.95);
    }

    [data-testid="stSidebar"] {
        background: #111D30;
        border-right: 1px solid #34445B;
    }

    [data-testid="stSidebar"] * {
        color: #E2E8F0;
    }

    [data-testid="stSidebar"] .stRadio label {
        padding: 7px 4px;
    }

    h1, h2, h3 {
        color: #F8FAFC !important;
        letter-spacing: -0.5px;
    }

    p, label, span {
        color: #CBD5E1;
    }

    [data-testid="stMetric"] {
        background: #182438;
        border: 1px solid #34445B;
        padding: 19px 20px;
        border-radius: 13px;
        min-height: 120px;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
        font-size: 13px;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFC !important;
        font-size: 25px;
        font-weight: 700;
    }

    [data-testid="stMetricDelta"] {
        font-size: 12px;
    }

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid #34445B;
        border-radius: 10px;
        overflow: hidden;
    }

    [data-testid="stPlotlyChart"],
    [data-testid="stImage"] {
        border-radius: 12px;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    .section-card {
        background: #182438;
        border: 1px solid #34445B;
        border-radius: 13px;
        padding: 18px 20px;
        margin-bottom: 15px;
    }

    .section-label {
        color: #94A3B8;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .main-heading {
        font-size: 29px;
        font-weight: 750;
        color: #F8FAFC;
        margin-bottom: 4px;
    }

    .sub-heading {
        font-size: 13px;
        color: #94A3B8;
        margin-bottom: 20px;
    }

    .status-pill {
        display: inline-block;
        background: #173C39;
        color: #6EE7B7;
        padding: 5px 11px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 700;
    }

    div.stButton > button {
        border-radius: 9px;
        border: 1px solid #34445B;
        background: #202F45;
        color: #F1F5F9;
        font-weight: 600;
    }

    div.stButton > button:hover {
        border-color: #60A5FA;
        color: #60A5FA;
    }

    div.stDownloadButton > button {
        background: #2563EB;
        color: white;
        border-radius: 9px;
        border: none;
    }

    div[data-baseweb="select"] > div {
        background: #202F45;
        border-color: #34445B;
    }

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    hr {
        border-color: #34445B;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. KONSTANTA DAN KAMUS DATA
# ============================================================

HARI = [
    "Senin", "Selasa", "Rabu", "Kamis",
    "Jumat", "Sabtu", "Minggu"
]

BULAN = [
    "Jan", "Feb", "Mar", "Apr",
    "Mei", "Jun", "Jul", "Agu"
]

BULAN_CMH = {
    7: "Jul",
    8: "Agu",
    9: "Sep",
    10: "Okt"
}

URUT_BULAN = [
    "Jan", "Feb", "Mar", "Apr", "Mei",
    "Jun", "Jul", "Agu", "Sep", "Okt"
]

WAJIB = {
    "id_transaksi",
    "tanggal",
    "hari",
    "jam",
    "bulan",
    "varian",
    "jumlah_unit",
    "harga_satuan",
    "diskon_persen",
    "total_bayar",
    "jenis_pelanggan",
    "gender",
    "metode_bayar",
}

DEF_CIK = "transaksi_sampono_jan_agu_2026.csv"

DEF_CMH = [
    "cimahi_harian.csv",
    "cimahi_harian_template.csv"
]

HAL = [
    "1. Ringkasan",
    "2. Produk",
    "3. Waktu & Distribusi",
    "4. Lokasi (Cikarang vs Cimahi)",
    "5. Kamus & Uji Rekonsiliasi",
]

KAMUS = pd.DataFrame([
    [
        "Total Pendapatan",
        "Nilai penjualan setelah diskon",
        "SUM(total_bayar)",
        "total_bayar",
        "Rupiah",
        "Nilai kosong diabaikan",
        "Anggota 1"
    ],
    [
        "Total Unit Terjual",
        "Jumlah produk terjual",
        "SUM(jumlah_unit)",
        "jumlah_unit",
        "Unit",
        "Nilai kosong diabaikan",
        "Anggota 2"
    ],
    [
        "Jumlah Transaksi",
        "Jumlah transaksi unik",
        "COUNT DISTINCT(id_transaksi)",
        "id_transaksi",
        "Transaksi",
        "ID kosong tidak dihitung",
        "Anggota 3"
    ],
    [
        "Rata-rata Nilai Transaksi",
        "Pendapatan per transaksi",
        "Total Pendapatan / Jumlah Transaksi",
        "total_bayar, id_transaksi",
        "Rp/transaksi",
        "Transaksi nol menghasilkan kosong",
        "Anggota 4"
    ],
    [
        "Total Harian Cimahi",
        "Pendapatan harian dari buku catatan",
        "Nilai harian yang tercatat",
        "total_harian",
        "Rupiah",
        "Hari kosong tidak dihitung nol",
        "Anggota 5"
    ],
], columns=[
    "Metrik",
    "Definisi bisnis",
    "Rumus",
    "Sumber kolom",
    "Satuan",
    "Perlakuan nilai hilang",
    "Pemilik"
])


# ============================================================
# 4. FORMAT ANGKA DAN UTILITAS
# ============================================================

def rb(v):
    if pd.isna(v):
        return "-"
    return f"{v:,.0f}".replace(",", ".")


def rp(v):
    if pd.isna(v):
        return "Rp-"
    return "Rp" + rb(v)


def rbfmt(v, _):
    return rb(v)


def rupiah_formatter():
    return FuncFormatter(rbfmt)


def judul(ax, t, subtitle=None):
    ax.set_title(
        t,
        loc="left",
        fontsize=13,
        fontweight="bold",
        color=PUTIH,
        pad=22 if subtitle else 10
    )

    if subtitle:
        ax.text(
            0,
            1.035,
            subtitle,
            transform=ax.transAxes,
            fontsize=9,
            color=ABU
        )


def tampil(fig):
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def tidak_ada_data(ax, pesan=None):
    ax.clear()
    ax.set_facecolor(PANEL)
    ax.axis("off")

    ax.text(
        0.5,
        0.5,
        pesan or "Tidak ada data untuk kombinasi ini.",
        ha="center",
        va="center",
        fontsize=11,
        color=ABU,
        transform=ax.transAxes
    )


def periode_tidak_lengkap(tanggal):
    if pd.isna(tanggal):
        return False

    return tanggal.date() < (
        tanggal + pd.offsets.MonthEnd(0)
    ).date()


def baca_csv(isi):
    """Membaca CSV dengan beberapa encoding umum."""
    error = None

    for encoding in ["utf-8-sig", "utf-8", "latin-1"]:
        try:
            return pd.read_csv(
                io.BytesIO(isi),
                encoding=encoding
            )
        except Exception as e:
            error = e

    raise ValueError(f"CSV tidak dapat dibaca: {error}")


# ============================================================
# 5. PEMBERSIHAN DAN VALIDASI DATA
# ============================================================

@st.cache_data(show_spinner=False)
def bersihkan_cikarang(isi: bytes):

    raw = baca_csv(isi)

    raw.columns = raw.columns.astype(str).str.strip()

    kurang = WAJIB - set(raw.columns)

    if kurang:
        raise ValueError(
            f"Kolom wajib belum tersedia: {sorted(kurang)}"
        )

    d = raw.copy()

    # ID transaksi
    d["id_transaksi"] = (
        d["id_transaksi"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    # Tanggal
    d["tanggal"] = pd.to_datetime(
        d["tanggal"],
        errors="coerce"
    )

    # Numerik
    kolom_angka = [
        "jumlah_unit",
        "harga_satuan",
        "diskon_persen",
        "total_bayar"
    ]

    for c in kolom_angka:
        d[c] = pd.to_numeric(
            d[c],
            errors="coerce"
        )

    # Kategori
    kolom_kategori = [
        "varian",
        "hari",
        "bulan",
        "gender",
        "metode_bayar"
    ]

    for c in kolom_kategori:
        d[c] = (
            d[c]
            .astype("string")
            .str.strip()
        )

    d["jenis_pelanggan"] = (
        d["jenis_pelanggan"]
        .fillna("Tidak Diketahui")
        .astype(str)
        .str.strip()
    )

    # Validasi jam menggunakan regex.
    # Jam yang tidak valid tidak menyebabkan aplikasi crash.
    jam = d["jam"].astype("string").str.strip()

    cocok = jam.str.extract(
        r"^(\d{1,2}):(\d{2})(?::\d{2})?$"
    )

    jam_num = pd.to_numeric(
        cocok[0],
        errors="coerce"
    )

    menit_num = pd.to_numeric(
        cocok[1],
        errors="coerce"
    )

    valid_jam = (
        jam_num.between(0, 23)
        & menit_num.between(0, 59)
    )

    d["jam_int"] = jam_num.where(valid_jam)

    # Bulan dihitung dari tanggal sebagai sumber kebenaran.
    # Nama bulan yang salah diperbaiki otomatis.
    d["bulan"] = pd.Categorical(
        d["tanggal"].dt.month.map(
            dict(enumerate(BULAN, start=1))
        ),
        categories=BULAN,
        ordered=True
    )

    # Hari juga mengikuti tanggal.
    d["hari"] = pd.Categorical(
        d["tanggal"].dt.dayofweek.map(
            dict(enumerate(HARI))
        ),
        categories=HARI,
        ordered=True
    )

    return d


@st.cache_data(show_spinner=False)
def bersihkan_cimahi(isi: bytes):

    c = baca_csv(isi)

    c.columns = c.columns.astype(str).str.strip()

    wajib = {"tanggal", "total_harian"}

    kurang = wajib - set(c.columns)

    if kurang:
        raise ValueError(
            f"Kolom wajib Cimahi belum tersedia: {sorted(kurang)}"
        )

    c["tanggal"] = pd.to_datetime(
        c["tanggal"],
        errors="coerce"
    )

    c["total_harian"] = pd.to_numeric(
        c["total_harian"],
        errors="coerce"
    )

    c["bulan"] = c["tanggal"].dt.month.map(
        BULAN_CMH
    )

    if "catatan_keraguan" not in c.columns:
        c["catatan_keraguan"] = np.nan

    return c


def baca_sumber(unggahan, default):

    if unggahan is not None:
        return unggahan.getvalue()

    daftar = (
        [default]
        if isinstance(default, str)
        else default
    )

    for p in daftar:
        if os.path.exists(p):
            with open(p, "rb") as f:
                return f.read()

    return None


# ============================================================
# 6. METRIK UTAMA - SINGLE SOURCE OF TRUTH
# ============================================================

def ukuran(d):

    pendapatan = d["total_bayar"].sum(min_count=1)

    if pd.isna(pendapatan):
        pendapatan = 0

    unit = d["jumlah_unit"].sum(min_count=1)

    if pd.isna(unit):
        unit = 0

    transaksi = d["id_transaksi"].nunique()

    rata = (
        pendapatan / transaksi
        if transaksi > 0
        else np.nan
    )

    return {
        "Total Pendapatan": pendapatan,
        "Total Unit Terjual": unit,
        "Jumlah Transaksi": transaksi,
        "Rata-rata Nilai Transaksi": rata
    }


# ============================================================
# 7. FUNGSI GRAFIK
# ============================================================

def g_tren(d, ax):

    b = (
        d.groupby("bulan", observed=True)["total_bayar"]
        .sum()
        .reindex(BULAN)
        .dropna()
    )

    if b.empty:
        tidak_ada_data(ax)
        return b

    ax.plot(
        b.index.astype(str),
        b.values,
        color=BIRU,
        lw=2.8,
        marker="o",
        markersize=6
    )

    tmax = b.idxmax()
    tmin = b.idxmin()

    ax.scatter(
        [str(tmax)],
        [b[tmax]],
        color=JINGGA,
        zorder=5,
        s=75
    )

    ax.annotate(
        f"Tertinggi: {tmax}\n{rp(b[tmax])}",
        (str(tmax), b[tmax]),
        xytext=(8, 12),
        textcoords="offset points",
        fontsize=9,
        color=JINGGA,
        fontweight="bold"
    )

    if len(b) > 1:
        ax.annotate(
            f"Terendah: {tmin}",
            (str(tmin), b[tmin]),
            xytext=(-15, -22),
            textcoords="offset points",
            fontsize=9,
            color=ABU
        )

    ax.yaxis.set_major_formatter(rupiah_formatter())
    ax.set_ylabel("Pendapatan (Rp)")
    ax.set_ylim(bottom=0, top=max(b.max() * 1.30, 1))

    judul(
        ax,
        "Tren Pendapatan Bulanan",
        "Cikarang · Januari–Agustus 2026"
    )

    return b


def g_batang(d, ax, metrik="total_bayar"):

    s = (
        d.groupby("varian", observed=True)[metrik]
        .sum()
        .sort_values(ascending=False)
        .dropna()
    )

    if s.empty:
        tidak_ada_data(ax)
        return s

    warna = [
        PETA_WARNA.get(v, ABU)
        for v in s.index
    ]

    bars = ax.bar(
        s.index.astype(str),
        s.values,
        color=warna,
        width=0.58,
        edgecolor="none"
    )

    offset = max(s.max() * 0.015, 0.1)

    for bar, v in zip(bars, s.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + offset,
            rb(v),
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color=PUTIH
        )

    if metrik == "total_bayar":
        ax.yaxis.set_major_formatter(rupiah_formatter())
        ax.set_ylabel("Pendapatan (Rp)")
        nama = "pendapatan"
    else:
        ax.set_ylabel("Jumlah Unit")
        nama = "unit terjual"

    ax.grid(axis="x", visible=False)
    ax.tick_params(axis="x", rotation=15)

    judul(
        ax,
        f"Perbandingan Varian berdasarkan {nama.title()}",
        "Performa setiap varian produk"
    )

    return s


def g_hist(d, ax):

    data = d["total_bayar"].dropna()

    if data.empty:
        tidak_ada_data(ax)
        return

    p99 = data.quantile(0.99)

    clipped = data.clip(upper=p99)

    ax.hist(
        clipped,
        bins=20,
        color=BIRU,
        edgecolor=PANEL,
        alpha=0.9
    )

    n = int((data > p99).sum())

    if n:
        ax.text(
            0.98,
            0.92,
            f"{n} transaksi > {rp(p99)}\n"
            "digabung di batas atas histogram",
            transform=ax.transAxes,
            ha="right",
            fontsize=9,
            color=JINGGA
        )

    ax.xaxis.set_major_formatter(rupiah_formatter())
    ax.set_xlabel("Total Bayar per Transaksi (Rp)")
    ax.set_ylabel("Jumlah Baris")

    judul(
        ax,
        "Distribusi Nilai Transaksi",
        "Nilai ekstrem dibatasi pada persentil ke-99"
    )


def g_heat(d, ax):

    data = d.dropna(
        subset=["hari", "jam_int", "id_transaksi"]
    )

    if data.empty:
        tidak_ada_data(
            ax,
            "Tidak ada data jam dan hari yang valid."
        )
        return

    p = data.pivot_table(
        index="hari",
        columns="jam_int",
        values="id_transaksi",
        aggfunc="nunique",
        observed=False
    )

    p = (
        p.reindex(HARI)
        .fillna(0)
        .reindex(
            columns=range(24),
            fill_value=0
        )
    )

    im = ax.imshow(
        p.values,
        aspect="auto",
        cmap="Blues"
    )

    ax.set_xticks(
        range(24),
        [f"{j:02d}" for j in range(24)]
    )

    ax.set_yticks(
        range(len(p.index)),
        p.index
    )

    ax.set_xlabel("Jam Transaksi")
    ax.set_ylabel("Hari")

    cb = plt.colorbar(
        im,
        ax=ax,
        fraction=0.035,
        pad=0.03
    )

    cb.set_label(
        "Jumlah Transaksi",
        color=ABU
    )

    cb.ax.yaxis.set_tick_params(color=ABU)
    plt.setp(cb.ax.get_yticklabels(), color=ABU)

    ax.grid(False)

    judul(
        ax,
        "Pola Transaksi berdasarkan Hari dan Jam",
        "Warna semakin terang = transaksi semakin banyak"
    )


# ============================================================
# 8. KOMPONEN UI
# ============================================================

def header_halaman(hal, filter_varian, filter_bulan):

    st.markdown(
        f"""
        <div class="main-heading">Dashboard Penjualan Sampono</div>
        <div class="sub-heading">
            Business Intelligence · Sales Performance · 2026
        </div>
        <div class="section-card">
            <span class="section-label">Halaman aktif</span>
            <div style="font-size:17px;font-weight:700;margin-top:5px">
                {hal}
            </div>
            <div style="font-size:12px;color:#94A3B8;margin-top:6px">
                Filter varian: {filter_varian}
                &nbsp; | &nbsp;
                Filter bulan: {filter_bulan}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def kartu_kpi(m):

    cols = st.columns(4)

    data = [
        (
            "TOTAL PENDAPATAN",
            rp(m["Total Pendapatan"])
        ),
        (
            "UNIT TERJUAL",
            rb(m["Total Unit Terjual"])
        ),
        (
            "JUMLAH TRANSAKSI",
            rb(m["Jumlah Transaksi"])
        ),
        (
            "RATA-RATA / TRANSAKSI",
            rp(m["Rata-rata Nilai Transaksi"])
        )
    ]

    for col, (label, value) in zip(cols, data):
        with col:
            st.metric(label, value)


# ============================================================
# 9. SIDEBAR DAN SUMBER DATA
# ============================================================

st.sidebar.markdown(
    """
    <div style="padding:10px 0 18px 0">
        <div style="font-size:25px;font-weight:800;color:#F8FAFC">
            SAMPONO<span style="color:#60A5FA">.</span>
        </div>
        <div style="font-size:11px;color:#94A3B8;letter-spacing:1px">
            SALES ANALYTICS
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

with st.sidebar.expander(
    "📁 Sumber Data",
    expanded=False
):

    up_cik = st.file_uploader(
        "CSV Cikarang (Transaksi)",
        type=["csv"],
        key="up_cik"
    )

    up_cmh = st.file_uploader(
        "CSV Cimahi (Total Harian)",
        type=["csv"],
        key="up_cmh"
    )


# Data Cikarang
b_cik = baca_sumber(up_cik, DEF_CIK)

if b_cik is None:
    st.error(
        f"File {DEF_CIK} tidak ditemukan. "
        "Simpan file di folder yang sama dengan app.py "
        "atau unggah melalui sidebar."
    )
    st.stop()

try:
    df = bersihkan_cikarang(b_cik)

except Exception as e:
    st.error(f"Data Cikarang tidak valid: {e}")
    st.stop()


# Validasi data Cikarang
if df.empty:
    st.error("File Cikarang tidak memiliki baris data.")
    st.stop()

if df["tanggal"].isna().all():
    st.error("Semua tanggal Cikarang tidak valid.")
    st.stop()

if df["id_transaksi"].notna().sum() == 0:
    st.error("Tidak ditemukan ID transaksi yang valid.")
    st.stop()


# Data Cimahi
b_cmh = baca_sumber(up_cmh, DEF_CMH)

cmh = None

if b_cmh is not None:
    try:
        cmh = bersihkan_cimahi(b_cmh)
    except Exception as e:
        st.sidebar.error(f"Data Cimahi tidak valid: {e}")


# ============================================================
# 10. NAVIGASI DAN FILTER GLOBAL
# ============================================================

st.sidebar.markdown("---")

st.sidebar.markdown("### Navigasi")

if "halaman" not in st.session_state:
    st.session_state["halaman"] = HAL[0]

st.sidebar.radio(
    "Pilih halaman",
    HAL,
    key="halaman",
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Filter Global")

varian_tersedia = sorted(
    df["varian"].dropna().astype(str).unique()
)

opsi_varian = ["Semua"] + varian_tersedia

st.sidebar.selectbox(
    "Varian Produk",
    opsi_varian,
    key="f_varian"
)

st.sidebar.selectbox(
    "Bulan",
    ["Semua"] + BULAN,
    key="f_bulan"
)


def reset_filter():
    st.session_state["f_varian"] = "Semua"
    st.session_state["f_bulan"] = "Semua"


st.sidebar.button(
    "↺ Reset Filter",
    use_container_width=True,
    on_click=reset_filter
)


tanggal_akhir = df["tanggal"].max()

st.sidebar.markdown("---")

st.sidebar.caption(
    f"Data transaksi terakhir: "
    f"{tanggal_akhir:%d %B %Y}"
)

st.sidebar.caption(
    f"Diperbarui: {datetime.now():%d-%m-%Y %H:%M}"
)

st.sidebar.markdown(
    """
    <div style="font-size:10px;color:#64748B;margin-top:20px">
        SAMPONO SALES ANALYTICS<br>
        Academic Dashboard · 2026
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 11. FILTER DATA
# ============================================================

d = df.copy()

if st.session_state["f_varian"] != "Semua":
    d = d[
        d["varian"] == st.session_state["f_varian"]
    ]

if st.session_state["f_bulan"] != "Semua":
    d = d[
        d["bulan"] == st.session_state["f_bulan"]
    ]


hal = st.session_state["halaman"]

header_halaman(
    hal,
    st.session_state["f_varian"],
    st.session_state["f_bulan"]
)

m = ukuran(d)


# Halaman selain lokasi membutuhkan data filter.
if hal != HAL[3] and d.empty:

    st.warning(
        "Tidak ada data untuk kombinasi filter ini. "
        "Silakan ubah filter atau tekan Reset Filter."
    )

    st.stop()


# ============================================================
# 12. HALAMAN 1 - RINGKASAN
# ============================================================

if hal == HAL[0]:

    st.markdown("### Ringkasan Performa")

    kartu_kpi(m)

    st.markdown("---")

    fig, ax = plt.subplots(
        figsize=(12, 4.5)
    )

    g_tren(d, ax)

    tampil(fig)

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Informasi Periode")

        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-label">Periode transaksi</div>
                <h3 style="margin-top:10px">
                    {d["tanggal"].min():%d %b %Y}
                    –
                    {d["tanggal"].max():%d %b %Y}
                </h3>
                <div style="color:#94A3B8;font-size:12px">
                    Berdasarkan data setelah filter
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown("#### Status Data")

        tanggal_akhir_filter = d["tanggal"].max()

        if periode_tidak_lengkap(tanggal_akhir_filter):

            st.warning(
                f"Bulan terakhir baru tercatat sampai "
                f"{tanggal_akhir_filter.day} {tanggal_akhir_filter:%B}. "
                "Jangan membandingkannya sebagai bulan penuh."
            )

        else:

            st.success(
                "Tanggal terakhir berada di akhir bulan."
            )


# ============================================================
# 13. HALAMAN 2 - ANALISIS PRODUK
# ============================================================

elif hal == HAL[1]:

    st.markdown("### Analisis Performa Produk")

    metrik = st.radio(
        "Pilih ukuran analisis",
        ["Pendapatan", "Unit"],
        horizontal=True,
        key="metrik_bar"
    )

    kolom = (
        "total_bayar"
        if metrik == "Pendapatan"
        else "jumlah_unit"
    )

    fig, ax = plt.subplots(
        figsize=(11, 5)
    )

    s = g_batang(d, ax, kolom)

    tampil(fig)

    if not s.empty:

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### Produk Teratas")

            st.metric(
                "Varian dengan performa tertinggi",
                str(s.index[0])
            )

        with col2:

            st.markdown("#### Nilai Tertinggi")

            st.metric(
                f"Total {metrik}",
                rp(s.iloc[0])
                if metrik == "Pendapatan"
                else rb(s.iloc[0])
            )

    st.caption(
        "Warna produk konsisten pada setiap pembaruan. "
        "Varian baru otomatis menggunakan warna netral."
    )


# ============================================================
# 14. HALAMAN 3 - WAKTU DAN DISTRIBUSI
# ============================================================

elif hal == HAL[2]:

    st.markdown("### Analisis Waktu & Distribusi")

    c1, c2 = st.columns(2, gap="large")

    with c1:

        fig, ax = plt.subplots(
            figsize=(7, 4.8)
        )

        g_hist(d, ax)

        tampil(fig)

    with c2:

        fig, ax = plt.subplots(
            figsize=(7, 4.8)
        )

        g_heat(d, ax)

        tampil(fig)

    st.markdown("---")

    st.markdown("#### Kualitas Data Waktu")

    tidak_valid_jam = int(
        d["jam_int"].isna().sum()
    )

    tanggal_invalid = int(
        d["tanggal"].isna().sum()
    )

    q1, q2, q3 = st.columns(3)

    q1.metric(
        "Jam Tidak Valid",
        rb(tidak_valid_jam)
    )

    q2.metric(
        "Tanggal Tidak Valid",
        rb(tanggal_invalid)
    )

    q3.metric(
        "Baris Data",
        rb(len(d))
    )

    if tidak_valid_jam > 0 or tanggal_invalid > 0:

        st.warning(
            "Sebagian data waktu tidak valid dan tidak digunakan "
            "pada visualisasi yang memerlukan informasi tersebut."
        )


# ============================================================
# 15. HALAMAN 4 - LOKASI CIKARANG VS CIMAHI
# ============================================================

elif hal == HAL[3]:

    st.markdown("### Perbandingan Dua Lokasi")

    st.info(
        "Cikarang berasal dari data transaksi yang diagregasi "
        "menjadi harian. Cimahi berasal dari buku catatan total "
        "harian. Filter varian dan bulan tidak berlaku di halaman ini. "
        "Perbandingan utama dibatasi pada Juli–Agustus 2026."
    )

    # Agregasi harian Cikarang
    harian_cik = (
        df.dropna(subset=["tanggal"])
        .groupby("tanggal", as_index=False)["total_bayar"]
        .sum()
        .rename(
            columns={"total_bayar": "total_harian"}
        )
    )

    harian_cik["bulan"] = (
        harian_cik["tanggal"]
        .dt.month
        .map(
            {
                1: "Jan", 2: "Feb", 3: "Mar",
                4: "Apr", 5: "Mei", 6: "Jun",
                7: "Jul", 8: "Agu"
            }
        )
    )

    # Uji agregasi harian
    total_agregasi = harian_cik["total_harian"].sum()

    total_transaksi = df["total_bayar"].sum()

    if not np.isclose(
        total_agregasi,
        total_transaksi,
        atol=1
    ):

        st.error(
            "Rekonsiliasi agregasi harian Cikarang gagal."
        )

    else:

        st.success(
            "Agregasi harian Cikarang sesuai dengan total transaksi."
        )

    if cmh is None:

        st.warning(
            "File Cimahi belum tersedia. "
            "Unggah cimahi_harian.csv melalui sidebar."
        )

    else:

        cm = cmh.dropna(
            subset=["tanggal", "total_harian"]
        ).copy()

        terisi = len(cm)
        total_hari = len(cmh)

        if terisi == 0:

            st.warning(
                "Belum ada nilai total_harian Cimahi yang valid."
            )

        else:

            if terisi < total_hari:

                st.warning(
                    f"Baru {terisi} dari {total_hari} baris "
                    "Cimahi memiliki nilai yang valid. "
                    "Hari kosong tidak dihitung nol."
                )

            n_ragu = int(
                cmh["catatan_keraguan"].notna().sum()
            )

            if n_ragu:

                st.caption(
                    f"⚠️ {n_ragu} hari memiliki catatan keraguan "
                    "dan perlu diverifikasi dari buku catatan."
                )

            akhir_c = cm["tanggal"].max()

            parsial = periode_tidak_lengkap(akhir_c)

            if parsial:

                st.info(
                    f"Data Cimahi terakhir sampai tanggal "
                    f"{akhir_c.day} {akhir_c:%B}. "
                    "Bulan terakhir belum lengkap."
                )

            # Gabungkan data
            gab = pd.concat(
                [
                    harian_cik.assign(
                        lokasi="Cikarang"
                    ),
                    cm[
                        [
                            "tanggal",
                            "total_harian",
                            "bulan"
                        ]
                    ].assign(
                        lokasi="Cimahi"
                    )
                ],
                ignore_index=True
            )

            # Periode pembanding
            irisan = gab[
                gab["bulan"].isin(["Jul", "Agu"])
            ].copy()

            rata = (
                irisan.groupby("lokasi")["total_harian"]
                .mean()
            )

            col1, col2 = st.columns(
                [1, 1.5],
                gap="large"
            )

            KOORD = {
                "Cikarang": (-6.26, 107.15),
                "Cimahi": (-6.88, 107.54)
            }

            with col1:

                fig, ax = plt.subplots(
                    figsize=(5.5, 5)
                )

                for lokasi, (lat, lon) in KOORD.items():

                    if lokasi in rata.index:

                        ukuran_bubble = max(
                            rata[lokasi] / 4000,
                            20
                        )

                        ax.scatter(
                            lon,
                            lat,
                            s=ukuran_bubble,
                            color=(
                                JINGGA
                                if lokasi == "Cimahi"
                                else BIRU
                            ),
                            alpha=0.8,
                            edgecolor=PUTIH,
                            linewidth=1.2
                        )

                        ax.annotate(
                            f"{lokasi}\n"
                            f"{rp(rata[lokasi])}/hari",
                            (lon, lat),
                            xytext=(12, -4),
                            textcoords="offset points",
                            fontsize=9,
                            color=PUTIH,
                            fontweight="bold"
                        )

                ax.set_xlim(106.9, 107.9)
                ax.set_ylim(-7.05, -6.1)
                ax.set_aspect("equal")

                ax.set_xlabel("Bujur")
                ax.set_ylabel("Lintang")

                judul(
                    ax,
                    "Lokasi dan Rata-rata Harian",
                    "Ukuran lingkaran = rata-rata pendapatan Jul–Agu"
                )

                tampil(fig)

            with col2:

                fig, ax = plt.subplots(
                    figsize=(8, 5)
                )

                tr = (
                    gab.groupby(
                        ["lokasi", "bulan"]
                    )["total_harian"]
                    .mean()
                    .unstack("lokasi")
                    .reindex(URUT_BULAN)
                )

                if "Cikarang" in tr.columns:

                    ax.plot(
                        tr.index,
                        tr["Cikarang"],
                        color=BIRU,
                        lw=2.5,
                        marker="o",
                        label="Cikarang"
                    )

                if "Cimahi" in tr.columns:

                    pts = tr["Cimahi"].dropna()

                    ax.plot(
                        pts.index,
                        pts.values,
                        color=JINGGA,
                        lw=2.5,
                        marker="o",
                        linestyle="--" if parsial else "-",
                        label="Cimahi (hari terisi)"
                    )

                ax.axvspan(
                    5.5,
                    7.5,
                    color=GRID,
                    alpha=0.35
                )

                ax.yaxis.set_major_formatter(
                    rupiah_formatter()
                )

                ax.set_ylabel(
                    "Rata-rata per Hari (Rp)"
                )

                ax.legend(
                    frameon=False
                )

                judul(
                    ax,
                    "Tren Bulanan per Lokasi",
                    "Area abu-abu = periode pembanding Juli–Agustus"
                )

                tampil(fig)

            # Tabel ringkasan
            st.markdown("---")

            st.markdown(
                "#### Ringkasan Perbandingan Harian"
            )

            ring = (
                irisan.groupby(
                    ["lokasi", "bulan"]
                )["total_harian"]
                .agg(
                    hari_terisi="count",
                    rata_per_hari="mean",
                    total="sum"
                )
                .round(0)
                .reset_index()
            )

            st.dataframe(
                ring,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Catatan: perbandingan menggunakan rata-rata "
                "hari yang memiliki catatan valid, bukan total "
                "bulanan mentah."
            )


# ============================================================
# 16. HALAMAN 5 - REKONSILIASI DAN KAMUS METRIK
# ============================================================

elif hal == HAL[4]:

    st.markdown("### Uji Rekonsiliasi Data")

    st.write(
        "Memastikan nilai pendapatan dari KPI, grafik tren, "
        "dan grafik produk menghasilkan total yang konsisten."
    )

    v_kpi = m["Total Pendapatan"]

    v_tren = (
        d.groupby(
            "bulan",
            observed=True
        )["total_bayar"]
        .sum()
        .sum()
    )

    v_bar = (
        d.groupby(
            "varian",
            observed=True
        )["total_bayar"]
        .sum()
        .sum()
    )

    hasil = pd.DataFrame({
        "Visual": [
            "Kartu KPI",
            "Grafik Tren",
            "Bar Chart Produk"
        ],
        "Total Pendapatan (Rp)": [
            v_kpi,
            v_tren,
            v_bar
        ]
    })

    hasil["Sama dengan KPI?"] = np.where(
        np.isclose(
            hasil["Total Pendapatan (Rp)"],
            v_kpi
        ),
        "YA",
        "TIDAK"
    )

    st.dataframe(
        hasil,
        use_container_width=True,
        hide_index=True
    )

    if (
        hasil["Sama dengan KPI?"] == "YA"
    ).all():

        st.success(
            "✓ Rekonsiliasi lolos. "
            "Ketiga visual menghasilkan nilai identik."
        )

    else:

        st.error(
            "Rekonsiliasi gagal. "
            "Periksa kategori yang kosong atau nilai yang tidak valid."
        )

    st.markdown("---")

    # Pembanding laporan UTS
    if (
        st.session_state["f_varian"] == "Semua"
        and st.session_state["f_bulan"] == "Semua"
    ):

        target = 361669500

        cocok = np.isclose(
            v_kpi,
            target,
            atol=0.5
        )

        st.markdown("#### Pembanding Laporan UTS")

        st.metric(
            "Target Pendapatan",
            rp(target)
        )

        st.metric(
            "Pendapatan Aktual",
            rp(v_kpi)
        )

        if cocok:
            st.success("Pendapatan sesuai dengan laporan UTS.")
        else:
            st.warning(
                f"Selisih dengan laporan UTS: "
                f"{rp(v_kpi - target)}"
            )

    else:

        st.caption(
            "Pembanding laporan UTS hanya berlaku saat "
            "semua filter berada pada kondisi default."
        )

    # Kamus metrik
    st.markdown("---")

    st.markdown("### Kamus Metrik")

    st.dataframe(
        KAMUS,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇ Unduh Kamus Metrik (CSV)",
        data=KAMUS.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="kamus_metrik_sampono.csv",
        mime="text/csv"
    )

    # Kasus tepi
    st.markdown("---")

    st.markdown("### Pengujian Enam Kasus Tepi")

    baru = sorted(
        set(df["varian"].dropna().astype(str))
        - set(PETA_WARNA)
    )

    jumlah_ekstrem = int(
        (
            df["total_bayar"]
            > df["total_bayar"].quantile(0.99)
        ).sum()
    )

    tgl_akhir = df["tanggal"].max()

    status_periode = (
        "Ada: bulan terakhir belum lengkap"
        if periode_tidak_lengkap(tgl_akhir)
        else "Tanggal terakhir akhir bulan"
    )

    kasus = pd.DataFrame({

        "Kasus": [
            "1. Filter tanpa hasil",
            "2. Pembagian nol",
            "3. Nilai ekstrem",
            "4. Periode belum lengkap",
            "5. Kategori baru",
            "6. Data terlambat"
        ],

        "Penanganan": [
            "Peringatan dan tombol reset filter",
            "Rata-rata kosong jika transaksi nol",
            "Histogram dibatasi persentil 99",
            "Peringatan periode parsial",
            "Warna netral untuk varian baru",
            "Timestamp pembaruan data"
        ],

        "Status": [
            "Aktif",
            "Aktif",
            f"{jumlah_ekstrem} transaksi di atas P99",
            status_periode,
            (
                "Varian baru: " + ", ".join(baru)
                if baru
                else "Tidak ada varian baru"
            ),
            "Aktif"
        ]
    })

    st.dataframe(
        kasus,
        use_container_width=True,
        hide_index=True
    )

    # Kualitas data
    st.markdown("---")

    st.markdown("### Ringkasan Kualitas Data")

    kualitas = pd.DataFrame({
        "Pemeriksaan": [
            "Tanggal kosong / tidak valid",
            "ID transaksi kosong",
            "Total bayar kosong",
            "Jumlah unit kosong",
            "Jam tidak valid",
            "Varian kosong"
        ],

        "Jumlah": [
            df["tanggal"].isna().sum(),
            df["id_transaksi"].isna().sum(),
            df["total_bayar"].isna().sum(),
            df["jumlah_unit"].isna().sum(),
            df["jam_int"].isna().sum(),
            df["varian"].isna().sum()
        ]
    })

    st.dataframe(
        kualitas,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Nilai yang tidak valid ditampilkan sebagai temuan "
        "kualitas data dan tidak otomatis diubah menjadi nol."
    )


# ============================================================
# 17. FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        padding:10px;
        color:#64748B;
        font-size:11px;
    ">
        <b style="color:#94A3B8">SAMPONO SALES ANALYTICS</b>
        <br>
        Modern Dark Dashboard · 2026
        <br>
        Data Analytics & Business Intelligence
    </div>
    """,
    unsafe_allow_html=True
)
```