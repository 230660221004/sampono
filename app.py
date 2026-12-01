import io, os
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter
import streamlit as st

st.set_page_config(page_title='Dashboard Penjualan Sampono', layout='wide')

# ---------- gaya visual (style guide laporan UTS) ----------
BIRU, JINGGA, NAVY, GRID, ABU = '#557A95', '#D97706', '#23395B', '#D9E0E7', '#586575'
_ada = {f.name for f in fm.fontManager.ttflist}
FONT = next((f for f in ['Arial', 'Liberation Sans', 'DejaVu Sans'] if f in _ada), 'sans-serif')
plt.rcParams.update({'font.family': FONT, 'axes.edgecolor': GRID, 'axes.labelcolor': ABU, 'xtick.color': ABU,
                     'ytick.color': ABU, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                     'axes.axisbelow': True, 'grid.color': GRID, 'grid.linewidth': .6})
rb = lambda v: f'{v:,.0f}'.replace(',', '.')
rp = lambda v: 'Rp' + rb(v)
rbfmt = FuncFormatter(lambda v, _: rb(v))

HARI = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
BULAN = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu']
BULAN_CMH = {7: 'Jul', 8: 'Agu', 9: 'Sep', 10: 'Okt'}
PETA_WARNA = {'Baccarat': JINGGA, 'Dior Sauvage': BIRU, 'Afnan 9pm Rebel': '#7FA3BD', 'Desire Blue': '#A9C3D6'}  # kasus tepi 5
WAJIB = {'id_transaksi', 'tanggal', 'hari', 'jam', 'bulan', 'varian', 'jumlah_unit', 'harga_satuan',
         'diskon_persen', 'total_bayar', 'jenis_pelanggan', 'gender', 'metode_bayar'}
DEF_CIK, DEF_CMH = 'transaksi_sampono_jan_agu_2026.csv', ['cimahi_harian.csv', 'cimahi_harian_template.csv']


def judul(ax, t, s=None):
    ax.set_title(t, loc='left', fontsize=13, fontweight='bold', color=NAVY, pad=22 if s else 8)
    if s:
        ax.text(0, 1.03, s, transform=ax.transAxes, fontsize=9, color=ABU)


# ---------- pemuatan data (satu pintu masuk) ----------
@st.cache_data
def bersihkan_cikarang(isi: bytes):
    raw = pd.read_csv(io.BytesIO(isi), dtype={'id_transaksi': str})
    kurang = WAJIB - set(raw)
    if kurang:
        raise ValueError(f'Kolom wajib belum ada: {sorted(kurang)}')
    d = raw.copy()
    d['tanggal'] = pd.to_datetime(d['tanggal'], errors='coerce')
    for c in ['jumlah_unit', 'harga_satuan', 'diskon_persen', 'total_bayar']:
        d[c] = pd.to_numeric(d[c], errors='coerce')
    d['jenis_pelanggan'] = d['jenis_pelanggan'].fillna('Tidak Diketahui')
    d['jam_int'] = d['jam'].astype(str).str[:2].astype(int)
    d['bulan'] = pd.Categorical(d['bulan'], BULAN, ordered=True)
    d['hari'] = pd.Categorical(d['hari'], HARI, ordered=True)
    return d


@st.cache_data
def bersihkan_cimahi(isi: bytes):
    c = pd.read_csv(io.BytesIO(isi), parse_dates=['tanggal'])
    c['total_harian'] = pd.to_numeric(c['total_harian'], errors='coerce')
    c['bulan'] = c['tanggal'].dt.month.map(BULAN_CMH)
    if 'catatan_keraguan' not in c:
        c['catatan_keraguan'] = np.nan
    return c


def baca_sumber(unggahan, default):
    if unggahan is not None:
        return unggahan.getvalue()
    for p in ([default] if isinstance(default, str) else default):
        if os.path.exists(p):
            return open(p, 'rb').read()
    return None


# ---------- SATU SUMBER KEBENARAN untuk metrik ----------
def ukuran(d):
    n = d['id_transaksi'].nunique()
    pend = d['total_bayar'].sum()
    return {'Total Pendapatan': pend,
            'Total Unit Terjual': d['jumlah_unit'].sum(),
            'Jumlah Transaksi': n,
            'Rata-rata Nilai Transaksi': pend / n if n else np.nan}      # pembagian nol aman (kasus tepi 2)


KAMUS = pd.DataFrame([
    ['Total Pendapatan', 'Nilai penjualan setelah diskon', 'SUM(total_bayar)', 'total_bayar', 'Rupiah', 'Baris tanpa total dikeluarkan', 'Anggota 1'],
    ['Total Unit Terjual', 'Jumlah produk terjual', 'SUM(jumlah_unit)', 'jumlah_unit', 'Unit', '—', 'Anggota 2'],
    ['Jumlah Transaksi', 'Transaksi unik', 'COUNT DISTINCT(id_transaksi)', 'id_transaksi', 'Transaksi', '—', 'Anggota 3'],
    ['Rata-rata Nilai Transaksi', 'Pendapatan per transaksi', 'Total Pendapatan / Jumlah Transaksi (per kelompok)', 'total_bayar, id_transaksi', 'Rp/transaksi', 'Transaksi = 0 -> kosong, bukan 0', 'Anggota 4'],
    ['Total Harian (Cimahi)', 'Pendapatan harian dari buku catatan', 'SUM per tanggal (tulisan tangan)', 'total_harian', 'Rupiah', 'Hari kosong TIDAK dihitung nol', 'Anggota 5'],
], columns=['Metrik', 'Definisi bisnis', 'Rumus', 'Sumber kolom', 'Satuan', 'Perlakuan nilai hilang', 'Pemilik'])


# ---------- fungsi grafik ----------
def tidak_ada_data(ax):
    ax.axis('off')
    ax.text(.5, .5, 'Tidak ada data untuk kombinasi ini.\nLonggarkan filter varian atau bulan.',
            ha='center', va='center', fontsize=11, color=ABU, transform=ax.transAxes)


def g_tren(d, ax):
    b = d.groupby('bulan', observed=True)['total_bayar'].sum().reindex(BULAN).dropna()
    ax.plot(b.index.astype(str), b.values, color=BIRU, lw=2.4, marker='o')
    tmax, tmin = b.idxmax(), b.idxmin()
    ax.scatter([str(tmax)], [b[tmax]], color=JINGGA, zorder=5, s=60)
    ax.annotate(f'Tertinggi: {tmax}\n{rp(b[tmax])}', (str(tmax), b[tmax]), xytext=(8, 10), textcoords='offset points', fontsize=9, color=NAVY, fontweight='bold')
    ax.annotate(f'Terendah: {tmin}', (str(tmin), b[tmin]), xytext=(-20, -22), textcoords='offset points', fontsize=9, color=ABU)
    ax.yaxis.set_major_formatter(rbfmt); ax.set_ylabel('Pendapatan (Rp)'); ax.set_ylim(0, b.max() * 1.28)
    judul(ax, 'Tren pendapatan bulanan', 'Cikarang · Januari–Agustus 2026')
    return b


def g_batang(d, ax, metrik='total_bayar'):
    s = d.groupby('varian')[metrik].sum().sort_values(ascending=False)
    warna = [PETA_WARNA.get(v, ABU) for v in s.index]
    br = ax.bar(s.index, s.values, color=warna, width=.6)
    for r, v in zip(br, s.values):
        ax.text(r.get_x() + r.get_width() / 2, v, rb(v), ha='center', va='bottom', fontsize=9, fontweight='bold', color=NAVY)
    ax.yaxis.set_major_formatter(rbfmt); ax.grid(axis='x', visible=False)
    ax.set_ylabel('Pendapatan (Rp)' if metrik == 'total_bayar' else 'Unit')
    judul(ax, f'{s.index[0]} terbesar menurut {"pendapatan" if metrik == "total_bayar" else "unit"}', 'Per varian produk')
    return s


def g_hist(d, ax):
    p99 = d['total_bayar'].quantile(.99)
    ax.hist(d['total_bayar'].clip(upper=p99), bins=20, color=BIRU, edgecolor='white')
    n = int((d['total_bayar'] > p99).sum())
    if n:
        ax.text(.98, .92, f'{n} transaksi > {rp(p99)}\ndigabung di batang terakhir', transform=ax.transAxes, ha='right', fontsize=9, color=JINGGA)  # kasus tepi 3
    ax.xaxis.set_major_formatter(rbfmt); ax.set_xlabel('Total bayar per transaksi (Rp)'); ax.set_ylabel('Jumlah transaksi')
    judul(ax, 'Distribusi nilai transaksi', 'Nilai ekstrem dipotong di persentil 99 dan diberi anotasi')


def g_heat(d, ax):
    p = d.pivot_table(index='hari', columns='jam_int', values='id_transaksi', aggfunc='nunique', observed=False).reindex(HARI).fillna(0)
    im = ax.imshow(p.values, aspect='auto', cmap='Blues'); ax.grid(False)
    ax.set_xticks(range(len(p.columns)), [f'{j:02d}' for j in p.columns]); ax.set_yticks(range(len(p.index)), p.index)
    ax.set_xlabel('Jam transaksi'); plt.colorbar(im, ax=ax, label='Jumlah transaksi', fraction=.03)
    judul(ax, 'Pola transaksi per hari dan jam', 'Warna lebih pekat = transaksi lebih banyak')


def tampil(fig):
    fig.tight_layout(); st.pyplot(fig); plt.close(fig)


# ---------- sidebar: data, filter global, navigasi ----------
st.sidebar.title('Sampono')
with st.sidebar.expander('Sumber data', expanded=False):
    up_cik = st.file_uploader('CSV Cikarang (transaksi)', type='csv', key='up_cik')
    up_cmh = st.file_uploader('CSV Cimahi (total harian)', type='csv', key='up_cmh')

b_cik = baca_sumber(up_cik, DEF_CIK)
if b_cik is None:
    st.error(f'Berkas {DEF_CIK} tidak ditemukan. Taruh di folder yang sama dengan app.py atau unggah lewat sidebar > Sumber data.')
    st.stop()
try:
    df = bersihkan_cikarang(b_cik)
except Exception as e:
    st.error(f'Data Cikarang tidak valid: {e}')
    st.stop()
b_cmh = baca_sumber(up_cmh, DEF_CMH)
cmh = bersihkan_cimahi(b_cmh) if b_cmh is not None else None

HAL = ['1. Ringkasan', '2. Produk', '3. Waktu & Distribusi', '4. Lokasi (Cikarang vs Cimahi)', '5. Kamus & Uji Rekonsiliasi']
st.sidebar.radio('Navigasi halaman', HAL, key='halaman')       # halaman aktif ditandai
st.sidebar.markdown('**Filter global** (dipertahankan antar halaman)')
st.sidebar.selectbox('Varian', ['Semua'] + sorted(df['varian'].unique()), key='f_varian')
st.sidebar.selectbox('Bulan', ['Semua'] + BULAN, key='f_bulan')


def reset_filter():
    st.session_state['f_varian'] = 'Semua'
    st.session_state['f_bulan'] = 'Semua'


st.sidebar.button('Reset filter', on_click=reset_filter)
st.sidebar.caption(f'Data transaksi s.d. {df["tanggal"].max().date()} · dibuka {datetime.now():%Y-%m-%d %H:%M}. '
                   'Angka dapat direvisi bila ada transaksi terlambat dicatat.')   # kasus tepi 6

d = df
if st.session_state['f_varian'] != 'Semua':
    d = d[d['varian'] == st.session_state['f_varian']]
if st.session_state['f_bulan'] != 'Semua':
    d = d[d['bulan'] == st.session_state['f_bulan']]

hal = st.session_state['halaman']
st.title('Dashboard Penjualan Sampono')
st.markdown(f"**Anda di:** <u>{hal}</u> &nbsp;·&nbsp; filter: {st.session_state['f_varian']} / {st.session_state['f_bulan']}",
            unsafe_allow_html=True)

m = ukuran(d)
if hal != HAL[3] and d.empty:                                   # kasus tepi 1
    st.warning('Tidak ada data untuk kombinasi filter ini. Longgarkan filter varian atau bulan, atau klik Reset filter.')
    st.stop()

# ---------- halaman ----------
if hal == HAL[0]:
    k = st.columns(4)
    k[0].metric('Total Pendapatan', rp(m['Total Pendapatan']))
    k[1].metric('Unit Terjual', rb(m['Total Unit Terjual']))
    k[2].metric('Jumlah Transaksi', rb(m['Jumlah Transaksi']))
    k[3].metric('Rata-rata / Transaksi', rp(m['Rata-rata Nilai Transaksi']))
    fig, ax = plt.subplots(figsize=(10, 4.2)); g_tren(d, ax); tampil(fig)
    akhir = df['tanggal'].max()
    if akhir < akhir + pd.offsets.MonthEnd(0):                  # kasus tepi 4
        st.info(f'Bulan terakhir baru berjalan sampai tanggal {akhir.day}; jangan dibaca sebagai penurunan.')

elif hal == HAL[1]:
    metrik = st.radio('Ukuran', ['Pendapatan', 'Unit'], horizontal=True, key='metrik_bar')
    fig, ax = plt.subplots(figsize=(9, 4.4)); g_batang(d, ax, 'total_bayar' if metrik == 'Pendapatan' else 'jumlah_unit'); tampil(fig)
    st.caption('Warna dikunci per varian (Baccarat = aksen jingga) agar tidak berubah antar pembaruan.')

elif hal == HAL[2]:
    c1, c2 = st.columns(2)
    with c1:
        fig, ax = plt.subplots(figsize=(7, 4.4)); g_hist(d, ax); tampil(fig)
    with c2:
        fig, ax = plt.subplots(figsize=(7, 4.4)); g_heat(d, ax); tampil(fig)

elif hal == HAL[3]:
    st.subheader('Dua lokasi, dua granularitas')
    st.info('Cikarang berasal dari transaksi (diagregasi ke harian); Cimahi hanya total harian dari buku catatan (Juli–Oktober). '
            'Filter varian/bulan tidak berlaku di halaman ini karena Cimahi tidak memiliki varian. Perbandingan dibatasi ke Juli–Agustus.')
    harian_cik = df.groupby('tanggal', as_index=False)['total_bayar'].sum().rename(columns={'total_bayar': 'total_harian'})
    harian_cik['bulan'] = harian_cik['tanggal'].dt.month.map({1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'Mei', 6: 'Jun', 7: 'Jul', 8: 'Agu'})
    assert abs(harian_cik['total_harian'].sum() - df['total_bayar'].sum()) < 1, 'Agregasi harian Cikarang tidak sama dengan total transaksi'
    if cmh is None:
        st.warning('Berkas cimahi_harian.csv belum ada. Unggah lewat sidebar > Sumber data setelah kolom total_harian diisi.')
    else:
        cm = cmh.dropna(subset=['total_harian'])
        terisi, total_hari = len(cm), len(cmh)
        if terisi == 0:
            st.warning('Kolom total_harian Cimahi masih kosong semua. Isi dulu dari buku catatan, lalu unggah ulang.')
        else:
            if terisi < total_hari:
                st.warning(f'Baru {terisi} dari {total_hari} hari Cimahi terisi. Hari kosong tidak dihitung nol; bandingkan rata-rata per hari, bukan jumlah.')
            n_ragu = int(cmh['catatan_keraguan'].notna().sum())
            if n_ragu:
                st.caption(f'{n_ragu} hari Cimahi bercatatan keraguan (kolom catatan_keraguan); angka tulisan tangan perlu diverifikasi.')
            akhir_c = cm['tanggal'].max()
            parsial = akhir_c < akhir_c + pd.offsets.MonthEnd(0)
            if parsial:
                st.info(f'Bulan terakhir Cimahi baru sampai tanggal {akhir_c.day}; titik putus-putus di grafik jangan dibaca sebagai bulan penuh.')
            gab = pd.concat([harian_cik.assign(lokasi='Cikarang'), cm[['tanggal', 'total_harian', 'bulan']].assign(lokasi='Cimahi')], ignore_index=True)
            irisan = gab[gab['bulan'].isin(['Jul', 'Agu'])]
            rata = irisan.groupby('lokasi')['total_harian'].mean()
            urut = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt']
            tr = gab.groupby(['lokasi', 'bulan'])['total_harian'].mean().unstack(0).reindex(urut)
            KOORD = {'Cikarang': (-6.26, 107.15), 'Cimahi': (-6.88, 107.54)}       # koordinat perkiraan kota
            c1, c2 = st.columns([1, 1.4])
            with c1:
                fig, ax = plt.subplots(figsize=(5.5, 4.6))
                for l, (la, lo) in KOORD.items():
                    if l in rata.index:
                        ax.scatter(lo, la, s=rata[l] / 4000, color=JINGGA if l == 'Cimahi' else BIRU, alpha=.75, edgecolor='white')
                        ax.annotate(f'{l}\n{rp(rata[l])}/hari', (lo, la), xytext=(12, -4), textcoords='offset points', fontsize=9, color=NAVY, fontweight='bold')
                ax.set_xlim(106.9, 107.9); ax.set_ylim(-7.05, -6.1); ax.set_aspect('equal'); ax.set_xlabel('Bujur'); ax.set_ylabel('Lintang')
                judul(ax, 'Lokasi dan rata-rata harian', 'Ukuran lingkaran = rata-rata/hari (Jul–Agu)'); tampil(fig)
            with c2:
                fig, ax = plt.subplots(figsize=(8, 4.6))
                ax.plot(list(tr.index), tr['Cikarang'], color=BIRU, lw=2.4, marker='o', label='Cikarang')
                if 'Cimahi' in tr:
                    pts = tr['Cimahi'].dropna()
                    if parsial and len(pts) > 1:                       # kasus tepi 4
                        ax.plot(pts.index[:-1], pts.values[:-1], color=JINGGA, lw=2.4, marker='o', label='Cimahi (hari terisi saja)')
                        ax.plot(pts.index[-2:], pts.values[-2:], color=JINGGA, lw=2.4, ls='--', alpha=.55, marker='o')
                    else:
                        ax.plot(pts.index, pts.values, color=JINGGA, lw=2.4, marker='o', label='Cimahi (hari terisi saja)')
                ax.axvspan(5.5, 7.5, color=GRID, alpha=.4)
                ax.yaxis.set_major_formatter(rbfmt); ax.set_ylabel('Rata-rata per hari (Rp)'); ax.legend(frameon=False)
                judul(ax, 'Tren bulanan per lokasi', 'Area abu-abu = Jul–Agu (hanya ini yang sebanding)'); tampil(fig)
            ring = irisan.groupby(['lokasi', 'bulan'])['total_harian'].agg(hari_terisi='count', rata_per_hari='mean', total='sum').round(0).reset_index()
            st.dataframe(ring, use_container_width=True)

else:
    st.subheader('Uji rekonsiliasi (satu metrik, tiga visual)')
    v_kpi = m['Total Pendapatan']
    v_tren = d.groupby('bulan', observed=True)['total_bayar'].sum().sum()
    v_bar = d.groupby('varian')['total_bayar'].sum().sum()
    hasil = pd.DataFrame({'Visual': ['Kartu KPI', 'Grafik tren (jumlah titik)', 'Bar chart varian (jumlah batang)'],
                          'Total Pendapatan (Rp)': [v_kpi, v_tren, v_bar]})
    hasil['Sama dengan KPI?'] = np.where(np.isclose(hasil['Total Pendapatan (Rp)'], v_kpi), 'YA', 'TIDAK')
    st.dataframe(hasil, use_container_width=True)
    if (hasil['Sama dengan KPI?'] == 'YA').all():
        st.success('Rekonsiliasi lolos: nilai identik pada ketiga visual untuk filter ini.')
    else:
        st.error('Rekonsiliasi GAGAL: telusuri penyebabnya, jangan diabaikan.')
    if st.session_state['f_varian'] == 'Semua' and st.session_state['f_bulan'] == 'Semua':
        st.caption(f'Pembanding laporan UTS: Rp361.669.500 -> {"cocok" if int(v_kpi) == 361669500 else "TIDAK cocok"}')

    st.subheader('Kamus metrik')
    st.dataframe(KAMUS, use_container_width=True)
    st.download_button('Unduh kamus metrik (CSV)', KAMUS.to_csv(index=False).encode('utf-8'), 'kamus_metrik.csv', 'text/csv')

    st.subheader('Enam kasus tepi')
    baru = sorted(set(df['varian']) - set(PETA_WARNA))
    st.dataframe(pd.DataFrame({
        'Kasus': ['1. Filter tanpa hasil', '2. Pembagian nol', '3. Nilai ekstrem', '4. Periode belum lengkap', '5. Kategori baru', '6. Data terlambat'],
        'Penanganan di dashboard': ['Pesan peringatan + tombol Reset filter', 'Rata-rata = kosong (NaN) bila transaksi 0', 'Histogram dipotong persentil 99 + anotasi',
                                    'Catatan bila bulan terakhir belum lengkap', 'Warna dikunci per varian (PETA_WARNA)', 'Waktu pembaruan + kebijakan revisi di sidebar'],
        'Status saat ini': ['Aktif', 'Aktif', f'{int((df["total_bayar"] > df["total_bayar"].quantile(.99)).sum())} transaksi dipotong',
                            'Tidak ada (data lengkap s.d. 31 Agustus)' if df['tanggal'].max() >= df['tanggal'].max() + pd.offsets.MonthEnd(0) else 'Ada: bulan terakhir belum lengkap',
                            'Varian baru: ' + (', '.join(baru) if baru else 'tidak ada'), 'Aktif']}), use_container_width=True)
