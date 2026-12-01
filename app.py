import io, os
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter
import streamlit as st


# ============================================================
# 1. KONFIGURASI APLIKASI
# ============================================================

st.set_page_config(
    page_title="Sampono | Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Palet Modern Light (Clean SaaS Style)
BG_MAIN = "#FFFFFF"
BG_SIDEBAR = "#F8FAFC"
CARD_BG = "#FFFFFF"
BORDER = "#E2E8F0"
TEXT_MAIN = "#0F172A"
TEXT_MUTED = "#64748B"

MINT = "#34D399"
MINT_DARK = "#10B981"
PURPLE = "#8B5CF6"
CORAL = "#F87171"
AMBER = "#FBBF24"
BLUE_SOFT = "#93C5FD"
GRID = "#F1F5F9"

PETA_WARNA = {
    "Baccarat": MINT,
    "Dior Sauvage": PURPLE,
    "Afnan 9pm Rebel": CORAL,
    "Desire Blue": AMBER,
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
    "figure.facecolor": CARD_BG,
    "axes.facecolor": CARD_BG,
    "axes.edgecolor": BORDER,
    "axes.labelcolor": TEXT_MUTED,
    "axes.titlecolor": TEXT_MAIN,
    "xtick.color": TEXT_MUTED,
    "ytick.color": TEXT_MUTED,
    "text.color": TEXT_MAIN,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": True,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 1.0,
    "savefig.facecolor": CARD_BG,
})


# ============================================================
# 2. CUSTOM CSS - MODERN LIGHT SAAS
# ============================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stApp {
        background-color: #FFFFFF;
        color: #0F172A;
    }

    /* Buat header bawaan transparan agar tidak menutupi judul */
    [data-testid="stHeader"] {
        background: transparent;
        pointer-events: none;
    }
    [data-testid="stHeader"] * {
        pointer-events: auto;
    }

    /* Ruang atas yang cukup agar judul "Overview" terlihat penuh */
    .block-container {
        padding-top: 3.4rem !important;
        padding-bottom: 3rem;
        max-width: 1440px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }

    [data-testid="stSidebar"] * {
        color: #334155;
    }

    /* Sembunyikan lingkaran radio button di semua versi Streamlit */
    [data-testid="stSidebar"] [data-testid="stRadio"] input[type="radio"],
    [data-testid="stSidebar"] [data-testid="stRadio"] label > div:first-of-type {
        display: none !important;
        width: 0 !important;
        height: 0 !important;
    }

    /* Menu Sidebar Clean Pill */
    [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
        gap: 4px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {
        background: transparent;
        border-radius: 10px;
        padding: 10px 14px !important;
        margin: 0 !important;
        width: 100%;
        font-size: 14px;
        font-weight: 500;
        color: #475569 !important;
        cursor: pointer;
        transition: all 0.15s ease;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {
        background: #F1F5F9;
        color: #0F172A !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {
        background: #EEF2F6;
        color: #0F172A !important;
        font-weight: 600;
    }

    /* Tipografi */
    h1, h2, h3, h4 {
        color: #0F172A !important;
        letter-spacing: -0.4px;
    }

    .greeting-title {
        font-size: 28px;
        font-weight: 700;
        color: #0F172A;
        line-height: 1.2;
        margin-bottom: 4px;
        letter-spacing: -0.5px;
    }

    .greeting-sub {
        font-size: 14px;
        color: #64748B;
        margin-bottom: 22px;
    }

    /* Kartu KPI ala Finallio */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
        height: 100%;
    }

    .kpi-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 13px;
        font-weight: 500;
        color: #475569;
        margin-bottom: 10px;
    }

    .kpi-info-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 16px;
        height: 16px;
        border-radius: 50%;
        border: 1px solid #CBD5E1;
        color: #94A3B8;
        font-size: 10px;
        flex-shrink: 0;
    }

    /* Ukuran font responsif & satu baris agar Rp361.669.500 tidak patah */
    .kpi-value {
        font-size: clamp(18px, 1.55vw, 22px);
        font-weight: 700;
        color: #0F172A;
        letter-spacing: -0.5px;
        margin-bottom: 10px;
        white-space: nowrap;
    }

    .kpi-footer {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 12px;
        color: #64748B;
    }

    .badge-up {
        background: #DCFCE7;
        color: #15803D;
        padding: 2px 7px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 11px;
    }

    .badge-neutral {
        background: #F1F5F9;
        color: #475569;
        padding: 2px 7px;
        border-radius: 6px;
        font-weight: 600;
        font-size: 11px;
    }

    .top-bar-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 7px 14px;
        font-size: 13px;
        color: #475569;
        margin-bottom: 16px;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 18px 20px;
        border-radius: 14px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }

    [data-testid="stMetricLabel"] {
        color: #475569 !important;
        font-size: 13px;
        font-weight: 500;
    }

    [data-testid="stMetricValue"] {
        color: #0F172A !important;
        font-size: 22px;
        font-weight: 700;
    }

    div.stButton > button {
        border-radius: 10px;
        border: 1px solid #E2E8F0;
        background: #FFFFFF;
        color: #0F172A;
        font-weight: 500;
        font-size: 13px;
    }

    div.stButton > button:hover {
        border-color: #CBD5E1;
        background: #F8FAFC;
    }

    div[data-baseweb="select"] > div {
        background: #FFFFFF;
        border-color: #E2E8F0;
        border-radius: 10px;
    }

    hr {
        border-color: #F1F5F9;
        margin: 1.2rem 0;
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
    "⊞  Overview",
    "☰  Produk",
    "◷  Waktu & Distribusi",
    "⌖  Cikarang vs Cimahi",
    "▤  Kamus & Rekonsiliasi",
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
    if v >= 1_000_000:
        return f"{v/1_000_000:.0f}Jt"
    if v >= 1_000:
        return f"{v/1_000:.0f}K"
    return rb(v)


def rupiah_formatter():
    return FuncFormatter(rbfmt)


def judul(ax, t, subtitle=None):
    ax.set_title(
        t,
        loc="left",
        fontsize=14,
        fontweight="bold",
        color=TEXT_MAIN,
        pad=24 if subtitle else 12
    )

    if subtitle:
        ax.text(
            0,
            1.035,
            subtitle,
            transform=ax.transAxes,
            fontsize=9.5,
            color=TEXT_MUTED
        )


def tampil(fig):
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def tidak_ada_data(ax, pesan=None):
    ax.clear()
    ax.set_facecolor(CARD_BG)
    ax.axis("off")

    ax.text(
        0.5,
        0.5,
        pesan or "Tidak ada data untuk kombinasi ini.",
        ha="center",
        va="center",
        fontsize=11,
        color=TEXT_MUTED,
        transform=ax.transAxes
    )


def baca_csv(isi):
    error = None
    for encoding in ["utf-8-sig", "utf-8", "latin-1"]:
        try:
            return pd.read_csv(io.BytesIO(isi), encoding=encoding)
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
        raise ValueError(f"Kolom wajib belum tersedia: {sorted(kurang)}")

    d = raw.copy()
    d["id_transaksi"] = d["id_transaksi"].astype("string").str.strip().replace("", pd.NA)
    d["tanggal"] = pd.to_datetime(d["tanggal"], errors="coerce")

    for c in ["jumlah_unit", "harga_satuan", "diskon_persen", "total_bayar"]:
        d[c] = pd.to_numeric(d[c], errors="coerce")

    for c in ["varian", "hari", "bulan", "gender", "metode_bayar"]:
        d[c] = d[c].astype("string").str.strip()

    d["jenis_pelanggan"] = d["jenis_pelanggan"].fillna("Tidak Diketahui").astype(str).str.strip()

    jam = d["jam"].astype("string").str.strip()
    cocok = jam.str.extract(r"^(\d{1,2}):(\d{2})(?::\d{2})?$")
    jam_num = pd.to_numeric(cocok[0], errors="coerce")
    menit_num = pd.to_numeric(cocok[1], errors="coerce")
    valid_jam = jam_num.between(0, 23) & menit_num.between(0, 59)
    d["jam_int"] = jam_num.where(valid_jam)

    d["bulan"] = pd.Categorical(
        d["tanggal"].dt.month.map(dict(enumerate(BULAN, start=1))),
        categories=BULAN,
        ordered=True
    )

    d["hari"] = pd.Categorical(
        d["tanggal"].dt.dayofweek.map(dict(enumerate(HARI))),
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
        raise ValueError(f"Kolom wajib Cimahi belum tersedia: {sorted(kurang)}")

    c["tanggal"] = pd.to_datetime(c["tanggal"], errors="coerce")
    c["total_harian"] = pd.to_numeric(c["total_harian"], errors="coerce")
    c["bulan"] = c["tanggal"].dt.month.map(BULAN_CMH)

    if "catatan_keraguan" not in c.columns:
        c["catatan_keraguan"] = np.nan

    return c


def baca_sumber(unggahan, default):
    if unggahan is not None:
        return unggahan.getvalue()

    daftar = [default] if isinstance(default, str) else default
    for p in daftar:
        if os.path.exists(p):
            with open(p, "rb") as f:
                return f.read()
    return None


# ============================================================
# 6. METRIK UTAMA
# ============================================================

def ukuran(d):
    pendapatan = d["total_bayar"].sum(min_count=1)
    if pd.isna(pendapatan):
        pendapatan = 0

    unit = d["jumlah_unit"].sum(min_count=1)
    if pd.isna(unit):
        unit = 0

    transaksi = d["id_transaksi"].nunique()
    rata = pendapatan / transaksi if transaksi > 0 else np.nan

    return {
        "Total Pendapatan": pendapatan,
        "Total Unit Terjual": unit,
        "Jumlah Transaksi": transaksi,
        "Rata-rata Nilai Transaksi": rata
    }


# ============================================================
# 7. FUNGSI GRAFIK (CLEAN SAAS STYLE)
# ============================================================

def g_tren_bar(d, ax):
    """Grafik batang bulanan dengan gaya kapsul mint seperti Finallio."""
    b = (
        d.groupby("bulan", observed=True)["total_bayar"]
        .sum()
        .reindex(BULAN)
        .dropna()
    )

    if b.empty:
        tidak_ada_data(ax)
        return b

    x = np.arange(len(b))
    bars = ax.bar(
        x,
        b.values,
        color=MINT,
        width=0.45,
        edgecolor="none",
        zorder=3
    )

    # Highlight bulan tertinggi dengan ungu/aksen
    idx_max = int(np.argmax(b.values))
    bars[idx_max].set_color(MINT_DARK)

    for i, (bar, v) in enumerate(zip(bars, b.values)):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + max(b.max() * 0.02, 1),
            rbfmt(v, None),
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="600",
            color=TEXT_MAIN if i == idx_max else TEXT_MUTED
        )

    ax.set_xticks(x)
    ax.set_xticklabels(b.index.astype(str), fontsize=9.5)
    ax.yaxis.set_major_formatter(rupiah_formatter())
    ax.set_ylim(bottom=0, top=max(b.max() * 1.22, 1))
    ax.spines["bottom"].set_color(BORDER)

    judul(
        ax,
        "Pendapatan Bulanan",
        "Performa penjualan Cikarang · Januari–Agustus 2026"
    )
    return b


def g_donut_varian(d, ax):
    """Grafik Donut breakdown produk ala Expense Breakdown di Finallio."""
    s = (
        d.groupby("varian", observed=True)["total_bayar"]
        .sum()
        .sort_values(ascending=False)
        .dropna()
    )

    if s.empty:
        tidak_ada_data(ax)
        return s

    warna = [PETA_WARNA.get(v, BLUE_SOFT) for v in s.index]
    total = s.sum()

    wedges, _ = ax.pie(
        s.values,
        colors=warna,
        startangle=90,
        counterclock=False,
        wedgeprops=dict(width=0.38, edgecolor=CARD_BG, linewidth=2.5)
    )

    ax.text(
        0, 0.06, "Total",
        ha="center", va="center",
        fontsize=9, color=TEXT_MUTED
    )
    ax.text(
        0, -0.12, rbfmt(total, None),
        ha="center", va="center",
        fontsize=12, fontweight="bold", color=TEXT_MAIN
    )

    legend_labels = [
        f"{idx}  ({val/total*100:.0f}%)"
        for idx, val in zip(s.index, s.values)
    ]
    ax.legend(
        wedges,
        legend_labels,
        loc="center left",
        bbox_to_anchor=(0.95, 0.5),
        frameon=False,
        fontsize=9.5,
        labelcolor=TEXT_MAIN
    )

    judul(ax, "Kontribusi Varian", "Proporsi pendapatan per produk")
    return s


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

    warna = [PETA_WARNA.get(v, BLUE_SOFT) for v in s.index]

    bars = ax.bar(
        s.index.astype(str),
        s.values,
        color=warna,
        width=0.45,
        edgecolor="none"
    )

    offset = max(s.max() * 0.018, 0.1)

    for bar, v in zip(bars, s.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            v + offset,
            rb(v),
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color=TEXT_MAIN
        )

    if metrik == "total_bayar":
        ax.yaxis.set_major_formatter(rupiah_formatter())
        ax.set_ylabel("Pendapatan (Rp)")
        nama = "pendapatan"
    else:
        ax.set_ylabel("Jumlah Unit")
        nama = "unit terjual"

    ax.spines["bottom"].set_color(BORDER)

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
        color=PURPLE,
        edgecolor=CARD_BG,
        alpha=0.9
    )

    ax.xaxis.set_major_formatter(rupiah_formatter())
    ax.set_xlabel("Total Bayar per Transaksi (Rp)")
    ax.set_ylabel("Jumlah Transaksi")
    ax.spines["bottom"].set_color(BORDER)

    judul(
        ax,
        "Distribusi Nilai Transaksi",
        "Nilai ekstrem dibatasi pada persentil ke-99"
    )


def g_heat(d, ax):
    data = d.dropna(subset=["hari", "jam_int", "id_transaksi"])
    if data.empty:
        tidak_ada_data(ax, "Tidak ada data jam dan hari yang valid.")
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
        .reindex(columns=range(24), fill_value=0)
    )

    im = ax.imshow(p.values, aspect="auto", cmap="Greens")

    ax.set_xticks(range(24), [f"{j:02d}" for j in range(24)])
    ax.set_yticks(range(len(p.index)), p.index)
    ax.set_xlabel("Jam Transaksi")
    ax.set_ylabel("Hari")

    cb = plt.colorbar(im, ax=ax, fraction=0.035, pad=0.03)
    cb.set_label("Jumlah Transaksi", color=TEXT_MUTED)
    cb.ax.yaxis.set_tick_params(color=TEXT_MUTED)
    plt.setp(cb.ax.get_yticklabels(), color=TEXT_MUTED)
    ax.grid(False)

    judul(
        ax,
        "Pola Transaksi per Hari & Jam",
        "Warna hijau lebih pekat menandakan transaksi lebih ramai"
    )


# ============================================================
# 8. KOMPONEN UI (FINALLIO STYLE)
# ============================================================

def header_halaman(hal, filter_varian, filter_bulan):
    nama_hal = hal.split("  ")[-1]
    col_left, col_right = st.columns([3, 1.3])

    with col_left:
        st.markdown(
            f"""
            <div class="greeting-title">{nama_hal}</div>
            <div class="greeting-sub">Ringkasan performa penjualan Sampono tahun 2026</div>
            """,
            unsafe_allow_html=True
        )

    with col_right:
        st.markdown(
            f"""
            <div style="text-align:right; padding-top:6px;">
                <span class="top-bar-pill">
                    📅 <b>{filter_bulan}</b> &nbsp;·&nbsp; 🏷️ <b>{filter_varian}</b>
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )


def kartu_kpi(m, df_filtered):
    # Hitung pertumbuhan bulan terakhir vs bulan sebelumnya jika tersedia
    bulanan = (
        df_filtered.groupby("bulan", observed=True)["total_bayar"]
        .sum()
        .dropna()
    )
    bulanan = bulanan[bulanan > 0]
    if len(bulanan) >= 2:
        pct = ((bulanan.iloc[-1] - bulanan.iloc[-2]) / bulanan.iloc[-2]) * 100
        badge_html = f'<span class="badge-up">{"↑" if pct >= 0 else "↓"} {abs(pct):.0f}%</span> vs bulan lalu'
    else:
        badge_html = '<span class="badge-neutral">Aktif</span> periode terpilih'

    cols = st.columns(4)
    cards = [
        ("Total Pendapatan", rp(m["Total Pendapatan"]), badge_html),
        ("Unit Terjual", f"{rb(m['Total Unit Terjual'])} unit", '<span class="badge-up">↑ Terjual</span> total kuantitas'),
        ("Jumlah Transaksi", f"{rb(m['Jumlah Transaksi'])}", '<span class="badge-neutral">Unik</span> ID transaksi'),
        ("Rata-rata / Transaksi", rp(m["Rata-rata Nilai Transaksi"]), '<span class="badge-neutral">AOV</span> nilai per struk'),
    ]

    for col, (title, val, footer) in zip(cols, cards):
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-header">
                        <span>{title}</span>
                        <span class="kpi-info-icon">?</span>
                    </div>
                    <div class="kpi-value">{val}</div>
                    <div class="kpi-footer">{footer}</div>
                </div>
                """,
                unsafe_allow_html=True
            )


# ============================================================
# 9. SIDEBAR DAN SUMBER DATA
# ============================================================

st.sidebar.markdown(
    """
    <div style="padding: 6px 4px 16px 4px; display:flex; align-items:center; gap:10px;">
        <div style="width:32px; height:32px; border-radius:9px; background:linear-gradient(135deg, #34D399, #059669); display:flex; align-items:center; justify-content:center; color:white; font-weight:800; font-size:17px;">
            S
        </div>
        <div>
            <div style="font-size:18px; font-weight:700; color:#0F172A; line-height:1.1;">Sampono</div>
            <div style="font-size:11px; color:#64748B;">Sales Analytics</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

with st.sidebar.expander("📁 Unggah Data CSV", expanded=False):
    up_cik = st.file_uploader("CSV Cikarang (Transaksi)", type=["csv"], key="up_cik")
    up_cmh = st.file_uploader("CSV Cimahi (Total Harian)", type=["csv"], key="up_cmh")

# Load Data Cikarang
b_cik = baca_sumber(up_cik, DEF_CIK)

if b_cik is None:
    st.error(
        f"File {DEF_CIK} tidak ditemukan. "
        "Simpan file di folder yang sama dengan app.py atau unggah melalui sidebar."
    )
    st.stop()

try:
    df = bersihkan_cikarang(b_cik)
except Exception as e:
    st.error(f"Data Cikarang tidak valid: {e}")
    st.stop()

if df.empty or df["tanggal"].isna().all() or df["id_transaksi"].notna().sum() == 0:
    st.error("Data Cikarang kosong atau format tanggal/ID tidak valid.")
    st.stop()

# Load Data Cimahi
b_cmh = baca_sumber(up_cmh, DEF_CMH)
cmh = None
if b_cmh is not None:
    try:
        cmh = bersihkan_cimahi(b_cmh)
    except Exception:
        cmh = None


# ============================================================
# 10. NAVIGASI DAN FILTER GLOBAL
# ============================================================

if "halaman" not in st.session_state:
    st.session_state["halaman"] = HAL[0]

st.sidebar.radio(
    "Menu",
    HAL,
    key="halaman",
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("<div style='font-size:12px; font-weight:600; color:#64748B; margin-bottom:8px;'>FILTER DATA</div>", unsafe_allow_html=True)

varian_tersedia = sorted(df["varian"].dropna().astype(str).unique())
st.sidebar.selectbox("Varian Produk", ["Semua"] + varian_tersedia, key="f_varian")
st.sidebar.selectbox("Bulan", ["Semua"] + BULAN, key="f_bulan")


def reset_filter():
    st.session_state["f_varian"] = "Semua"
    st.session_state["f_bulan"] = "Semua"


st.sidebar.button("↺ Reset Filter", use_container_width=True, on_click=reset_filter)

tanggal_akhir = df["tanggal"].max()
st.sidebar.markdown("---")
st.sidebar.caption(f"Update terakhir: {tanggal_akhir:%d %b %Y}")


# ============================================================
# 11. FILTER DATA
# ============================================================

d = df.copy()

if st.session_state["f_varian"] != "Semua":
    d = d[d["varian"] == st.session_state["f_varian"]]

if st.session_state["f_bulan"] != "Semua":
    d = d[d["bulan"] == st.session_state["f_bulan"]]

hal = st.session_state["halaman"]
header_halaman(hal, st.session_state["f_varian"], st.session_state["f_bulan"])
m = ukuran(d)

if hal != HAL[3] and d.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Silakan tekan Reset Filter.")
    st.stop()


# ============================================================
# 12. HALAMAN 1 - OVERVIEW
# ============================================================

if hal == HAL[0]:

    kartu_kpi(m, d)

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    col_main, col_side = st.columns([1.65, 1], gap="medium")

    with col_main:
        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(8.5, 4.3))
            g_tren_bar(d, ax)
            tampil(fig)

    with col_side:
        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(5.5, 4.3))
            g_donut_varian(d, ax)
            tampil(fig)


# ============================================================
# 13. HALAMAN 2 - PRODUK
# ============================================================

elif hal == HAL[1]:

    metrik = st.radio(
        "Ukuran analisis",
        ["Pendapatan", "Unit"],
        horizontal=True,
        key="metrik_bar"
    )

    kolom = "total_bayar" if metrik == "Pendapatan" else "jumlah_unit"

    with st.container(border=True):
        fig, ax = plt.subplots(figsize=(11, 4.8))
        s = g_batang(d, ax, kolom)
        tampil(fig)

    if not s.empty:
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Varian Terlaris", str(s.index[0]))
        with col2:
            st.metric(
                f"Total {metrik} Tertinggi",
                rp(s.iloc[0]) if metrik == "Pendapatan" else f"{rb(s.iloc[0])} unit"
            )


# ============================================================
# 14. HALAMAN 3 - WAKTU DAN DISTRIBUSI
# ============================================================

elif hal == HAL[2]:

    c1, c2 = st.columns(2, gap="medium")

    with c1:
        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(7, 4.8))
            g_hist(d, ax)
            tampil(fig)

    with c2:
        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(7, 4.8))
            g_heat(d, ax)
            tampil(fig)


# ============================================================
# 15. HALAMAN 4 - CIKARANG VS CIMAHI (BERSIH TANPA ALERT BERTUMPUK)
# ============================================================

elif hal == HAL[3]:

    harian_cik = (
        df.dropna(subset=["tanggal"])
        .groupby("tanggal", as_index=False)["total_bayar"]
        .sum()
        .rename(columns={"total_bayar": "total_harian"})
    )

    harian_cik["bulan"] = (
        harian_cik["tanggal"]
        .dt.month
        .map({
            1: "Jan", 2: "Feb", 3: "Mar",
            4: "Apr", 5: "Mei", 6: "Jun",
            7: "Jul", 8: "Agu"
        })
    )

    if cmh is None:
        st.info("File Cimahi belum tersedia. Unggah cimahi_harian.csv melalui sidebar.")
    else:
        cm = cmh.dropna(subset=["tanggal", "total_harian"]).copy()

        if len(cm) == 0:
            st.info("Belum ada nilai total_harian Cimahi yang valid.")
        else:
            gab = pd.concat(
                [
                    harian_cik.assign(lokasi="Cikarang"),
                    cm[["tanggal", "total_harian", "bulan"]].assign(lokasi="Cimahi")
                ],
                ignore_index=True
            )

            irisan = gab[gab["bulan"].isin(["Jul", "Agu"])].copy()
            rata = irisan.groupby("lokasi")["total_harian"].mean()

            # Kartu KPI Perbandingan Singkat
            k1, k2 = st.columns(2)
            with k1:
                st.metric("Rata-rata Harian Cikarang (Jul–Agu)", rp(rata.get("Cikarang", np.nan)))
            with k2:
                st.metric("Rata-rata Harian Cimahi (Jul–Agu)", rp(rata.get("Cimahi", np.nan)))

            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

            col1, col2 = st.columns([1, 1.5], gap="medium")

            KOORD = {
                "Cikarang": (-6.26, 107.15),
                "Cimahi": (-6.88, 107.54)
            }

            with col1:
                with st.container(border=True):
                    fig, ax = plt.subplots(figsize=(5.5, 4.8))

                    for lokasi, (lat, lon) in KOORD.items():
                        if lokasi in rata.index:
                            ukuran_bubble = max(rata[lokasi] / 4000, 80)
                            ax.scatter(
                                lon,
                                lat,
                                s=ukuran_bubble,
                                color=PURPLE if lokasi == "Cimahi" else MINT,
                                alpha=0.85,
                                edgecolor=TEXT_MAIN,
                                linewidth=1.2
                            )
                            ax.annotate(
                                f"{lokasi}\n{rp(rata[lokasi])}/hari",
                                (lon, lat),
                                xytext=(12, -4),
                                textcoords="offset points",
                                fontsize=9,
                                color=TEXT_MAIN,
                                fontweight="bold"
                            )

                    ax.set_xlim(106.9, 107.8)
                    ax.set_ylim(-7.1, -6.0)
                    ax.set_xlabel("Longitude")
                    ax.set_ylabel("Latitude")
                    ax.grid(True, axis="both", color=GRID)

                    judul(ax, "Sebaran Lokasi & Rata-rata", "Periode Jul–Agu 2026")
                    tampil(fig)

            with col2:
                with st.container(border=True):
                    fig, ax = plt.subplots(figsize=(8, 4.8))

                    bulanan = (
                        gab.groupby(["bulan", "lokasi"], as_index=False)["total_harian"]
                        .sum()
                    )

                    piv = (
                        bulanan.pivot(index="bulan", columns="lokasi", values="total_harian")
                        .reindex(URUT_BULAN)
                    )

                    x = np.arange(len(piv.index))
                    width = 0.36

                    if "Cikarang" in piv.columns:
                        ax.bar(
                            x - width / 2,
                            piv["Cikarang"].fillna(0),
                            width=width,
                            color=MINT,
                            label="Cikarang"
                        )

                    if "Cimahi" in piv.columns:
                        ax.bar(
                            x + width / 2,
                            piv["Cimahi"].fillna(0),
                            width=width,
                            color=PURPLE,
                            label="Cimahi"
                        )

                    ax.set_xticks(x)
                    ax.set_xticklabels(piv.index)
                    ax.yaxis.set_major_formatter(rupiah_formatter())
                    ax.set_ylabel("Pendapatan Bulanan (Rp)")
                    ax.spines["bottom"].set_color(BORDER)
                    ax.legend(frameon=False, labelcolor=TEXT_MAIN)

                    judul(ax, "Perbandingan Pendapatan Bulanan", "Cikarang vs Cimahi (2026)")
                    tampil(fig)


# ============================================================
# 16. HALAMAN 5 - KAMUS & REKONSILIASI
# ============================================================

elif hal == HAL[4]:

    with st.container(border=True):
        st.markdown("#### Kamus Metrik Bisnis")
        st.dataframe(KAMUS, use_container_width=True, hide_index=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.markdown("#### Uji Rekonsiliasi & Kelengkapan Data")

    harian_cik = (
        df.dropna(subset=["tanggal"])
        .groupby("tanggal", as_index=False)["total_bayar"]
        .sum()
    )

    selisih = abs(harian_cik["total_bayar"].sum() - df["total_bayar"].sum())

    c1, c2, c3 = st.columns(3)
    c1.metric("Selisih Agregasi Cikarang", rp(selisih))

    if cmh is not None:
        cm_valid = cmh.dropna(subset=["tanggal", "total_harian"])
        n_ragu = int(cmh["catatan_keraguan"].notna().sum())
        c2.metric("Baris Valid Cimahi", f"{len(cm_valid)} / {len(cmh)} hari")
        c3.metric("Catatan Keraguan Cimahi", f"{n_ragu} hari")
    else:
        c2.metric("Baris Valid Cimahi", "Belum diunggah")
        c3.metric("Catatan Keraguan Cimahi", "-")