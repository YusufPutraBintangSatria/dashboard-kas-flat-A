import json
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import streamlit as st

# -- PENGATURAN HALAMAN WEB --
st.set_page_config(page_title="Kas Flat A", page_icon="📊")
st.title("📊 Dashboard Kas Flat A")
st.markdown("Sistem rekapitulasi otomatis. Data ditarik langsung dari Google Sheets.")
st.divider()

# -- KONEKSI KE GOOGLE SHEETS VIA SECRETS --
with st.spinner("Sedang merekap data keuangan..."):
    scope = ['https://spreadsheets.google.com/feeds','https://www.googleapis.com/auth/drive']
    
    # Buka Kunci dari Brankas Rahasia Streamlit
    kredensial_dict = json.loads(st.secrets["kredensial_gcp"])
    # --- BARIS SAKTI: Paksa benerin format private_key ---
    kredensial_dict["private_key"] = kredensial_dict["private_key"].replace('\\n', '\n')
    # ---------------------------------------------------
    creds = ServiceAccountCredentials.from_json_keyfile_dict(kredensial_dict, scope)
    client = gspread.authorize(creds)

    # Akses Tab
    sheet_transaksi = client.open("Database_Kas_Flat_A").worksheet("Log_Transaksi")
    data_transaksi = sheet_transaksi.get_all_records()
    
    sheet_pengeluaran = client.open("Database_Kas_Flat_A").worksheet("Log_Pengeluaran")
    data_pengeluaran = sheet_pengeluaran.get_all_records()

# -- LOGIKA PERHITUNGAN PEMASUKAN --
saldo_awal = 0
uang_masuk_mamah = 0

for baris in data_transaksi:
    if baris['Nominal'] != '':
        nominal = int(baris['Nominal'])
        if baris['Penerima'] == 'Bu Tukiran':
            saldo_awal += nominal
        elif baris['Penerima'] == 'Bu Bambang':
            uang_masuk_mamah += nominal

total_pemasukan = saldo_awal + uang_masuk_mamah

# -- LOGIKA PERHITUNGAN PENGELUARAN --
total_pengeluaran = 0

for baris in data_pengeluaran:
    if baris['Nominal'] != '':
        total_pengeluaran += int(baris['Nominal'])

# -- LOGIKA SISA KAS BERSIH --
sisa_kas_bersih = total_pemasukan - total_pengeluaran

# -- TAMPILAN DASHBOARD (UI) --
st.subheader("📥 Rincian Pemasukan")
kolom1, kolom2 = st.columns(2)
with kolom1:
    st.metric(label="Saldo Awal (Bu Tukiran)", value=f"Rp {saldo_awal:,}")
with kolom2:
    st.metric(label="Uang Baru (Bu Bambang)", value=f"Rp {uang_masuk_mamah:,}")

st.divider()

st.subheader("📊 Laporan Keseluruhan")
kolom3, kolom4 = st.columns(2)
with kolom3:
    st.metric(label="Total Terkumpul", value=f"Rp {total_pemasukan:,}")
with kolom4:
    st.metric(label="Total Pengeluaran", value=f"Rp {total_pengeluaran:,}")

st.divider()
st.metric(label="💰 SISA KAS BERSIH (DI DOMPET SEKARANG)", value=f"Rp {sisa_kas_bersih:,}")