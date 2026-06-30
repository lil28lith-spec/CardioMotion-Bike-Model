# --- IMPORT LIBRARY ---

import streamlit as st # Digunakan untuk membangun antarmuka web interaktif
import numpy as np # Digunakan untuk operasi matematika dan pembuatan array
import pandas as pd # Digunakan untuk mengelola data dalam bentuk tabel (DataFrame)
import plotly.graph_objects as go # Digunakan untuk membuat elemen grafik interaktif
from plotly.subplots import make_subplots # Digunakan untuk membuat kanvas dengan beberapa grafik sekaligus

# --- PENGATURAN HALAMAN & TAMPILAN AWAL ---

# Mengatur judul tab, layout lebar penuh, dan ikon halaman
st.set_page_config(page_title="CardioMotion Bike Model", layout="wide", page_icon="🚴‍♂️")

# URL gambar latar belakang dari Unsplash
url_gambar = "https://images.unsplash.com/photo-1597858274576-cc6e96ee971d?q=80&w=2070&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D"

# Menyusun kode CSS kustom untuk memberikan efek latar belakang (background) yang dinamis
kode_css = f"""
<style>
.stApp {{
    /* Membuat lapisan warna putih transparan di atas gambar agar teks mudah dibaca */
    background-image: linear-gradient(rgba(255, 255, 255, 0.7), rgba(255, 255, 255, 0.7)), url("{url_gambar}");
    background-size: cover; /* Membuat gambar menutupi seluruh layar */
    background-position: center; /* Memosisikan gambar di tengah */
    background-repeat: no-repeat; /* Mencegah gambar berulang seperti ubin */
    background-attachment: fixed; /* Membuat background diam saat halaman di-scroll */
}}
</style>
"""
# Menyuntikkan CSS ke dalam aplikasi web (unsafe_allow_html=True wajib digunakan untuk merender kode HTML/CSS)
st.markdown(kode_css, unsafe_allow_html=True)

# Menampilkan Judul Aplikasi menggunakan tag HTML agar bisa ditata posisinya ke tengah (center)
st.markdown("""
<h1 style='text-align: center; color: #2C3E50;'>CardioMotion Bike Model</h1>
<p style='text-align: center; margin-bottom: 30px; font-size: 1.1em;'>
<b>Simulasi Komputasional Dinamika Laju Pernapasan & Fisiologi Bersepeda</b><br>
Aplikasi ini memodelkan korelasi langsung antara kerja mekanik (kayuhan sepeda), beban detak jantung, dan dinamika laju pernapasan paru-paru.
</p>
""", unsafe_allow_html=True)

# --- BAGIAN INPUT PENGGUNA ---

st.header("Parameter Input")

st.subheader("Profil Pengguna")
# Membagi layar menjadi 2 kolom untuk input profil
col_berat, col_usia = st.columns(2)

with col_berat:
    # Meminta input berat badan
    berat_badan = st.number_input("Berat Badan (kg)", min_value=20, max_value=120, value=20, step=1)

with col_usia:
    # Meminta input usia pengguna
    usia = st.number_input("Usia (tahun)", min_value=7, max_value=80, value=7, step=1)

st.subheader("Intensitas Aktivitas")
# Membagi layar menjadi 3 kolom untuk parameter aktivitas
col_speed, col_elev, col_dur = st.columns(3)

with col_speed:
    kelajuan_kmh = st.number_input(" Kelajuan Bersepeda (km/jam)", min_value=10.0, max_value=50.0, value=10.0, step=1.0)

with col_elev:
    elevasi = st.number_input("Elevasi / Kemiringan Jalan (%)", min_value=0.0, max_value=15.0, value=0.00, step=0.5)

with col_dur:
    durasi_aktif = st.number_input("Durasi Bersepeda (Menit)", min_value=5, max_value=60, value=10, step=5)

st.divider() # Garis pemisah visual

# --- FUNGSI PERHITUNGAN FISIKA (MEKANIKA) ---

def kalkulasi_mekanik(v_kmh, m, gradien):
    """Menghitung Daya Mekanik (Power) dalam Watt berdasarkan resistensi fisik yang harus dilawan"""
    # 1. Konversi kecepatan dari km/jam menjadi meter/detik
    v_ms = v_kmh / 3.6 
    g = 9.81 # Percepatan gravitasi (m/s^2)
    
    # 2. Perhitungan Hambatan Gesek Roda (Rolling Resistance)
    C_rr = 0.005 # Koefisien gesekan ban
    P_rr = m * g * C_rr * v_ms
    
    # 3. Perhitungan Hambatan Udara (Aerodynamic Drag)
    rho = 1.225 # Kepadatan udara (kg/m^3)
    CdA = 0.32 # Area drag aerodinamis pesepeda
    P_air = 0.5 * rho * CdA * (v_ms ** 3)
    
    # 4. Perhitungan Hambatan Gravitasi karena tanjakan (Gradient)
    P_g = m * g * np.sin(np.arctan(gradien / 100)) * v_ms
    
    # 5. Total Daya (Watt). Fungsi max(0, ..) memastikan daya tidak pernah bernilai negatif (misal saat turunan tajam)
    Total_Power = P_rr + P_air + P_g
    return max(0, Total_Power)

# --- FUNGSI PERHITUNGAN BIOLOGI (FISIOLOGI) ---

def kalkulasi_fisiologi(power, berat, usia):
    """Menghitung target respons paru-paru dan jantung berdasarkan Daya Mekanik (Watt)"""
    
    # Kebutuhan oksigen saat tubuh diam (basal) dan saat bergerak (aktif)
    VO2_basal = (3.5 * berat) / 1000 # Dibagi 1000 untuk konversi Mililiter ke Liter
    VO2_aktif = VO2_basal + (power * 0.012)
    
    # Perhitungan Ventilasi Paru (VE) - Volume total udara per menit
    ambang_aerobik = 200 # Asumsi Watt batas memproduksi laktat berlebih
    if power > ambang_aerobik:
        # Jika melewati 200 Watt, terjadi hiperventilasi untuk buang CO2
        VE = 25 * VO2_aktif + ((power - ambang_aerobik) * 0.3)
    else:
        # Kondisi pernapasan normal berbanding lurus dengan serapan Oksigen
        VE = 25 * VO2_aktif

    # Perhitungan Volume Tidal (VT) - Volume udara per satu tarikan napas
    VT_max = 2.5 # Kapasitas tarikan napas maksimal adalah 2.5 Liter
    VT = min(0.5 + (power * 0.008), VT_max) # min() digunakan agar hasil tak melebihi VT_max
    
    # Frekuensi Napas (f) = Total volume udara per menit dibagi volume satu tarikan napas
    f = VE / VT 
    
    # Perhitungan Detak Jantung (Heart Rate)
    hr_max = 220 - usia # Detak jantung maksimal berdasarkan usia
    hr_rest = 60 # Detak jantung istirahat (default)
    # min() memastikan denyut jantung tak melampaui batas maksimal tubuh
    hr_target = min(hr_max, hr_rest + (power * 0.45))
    
    return VO2_aktif, VE, VT, f, hr_target

# --- FUNGSI SIMULASI WAKTU (TIME-SERIES) ---

def simulasikan_sesi(durasi_aktif, kecepatan, berat, elevasi, usia):
    """Membuat data deret waktu dari menit pertama hingga akhir sesi bersepeda"""
    durasi_rest = 5 # Menit pemanasan
    durasi_recovery = 10 # Menit pendinginan
    total_waktu = durasi_rest + durasi_aktif + durasi_recovery
    
    # Membuat array dari 0 sampai total menit (Contoh: [0, 1, 2, ..., 35])
    t_array = np.arange(0, total_waktu + 1)
    
    # Array kosong (angka nol) untuk disiapkan sebagai wadah data per menit
    power_target = np.zeros(len(t_array))
    
    # Menentukan indeks kapan pesepeda mulai bergerak dan berhenti
    idx_start = durasi_rest
    idx_end = durasi_rest + durasi_aktif
    
    # Mengisi daya pada fase aktif dengan hasil kalkulasi mekanik
    power_aktif = kalkulasi_mekanik(kecepatan, berat, elevasi)
    power_target[idx_start:idx_end] = power_aktif
    
    # Menyiapkan array target fisiologis
    vt_target = np.zeros(len(t_array))
    f_target = np.zeros(len(t_array))
    hr_target = np.zeros(len(t_array))
    ve_target = np.zeros(len(t_array))
    
    # Menghitung respons fisiologis pada SETIAP MENIT dari simulasi
    for i in range(len(t_array)):
        vo2, ve, vt, f, hr = kalkulasi_fisiologi(power_target[i], berat, usia)
        vt_target[i] = vt
        f_target[i] = f
        hr_target[i] = hr
        ve_target[i] = ve

    # Sub-fungsi untuk meratakan nilai (agar jantung/paru-paru tidak berubah secara instan)
    def bio_smoothing(target, respons_rate):
        smoothed = [target[0]]
        for i in range(1, len(target)):
            # Rumus adaptasi (Exponential Moving Average)
            val = smoothed[-1] + respons_rate * (target[i] - smoothed[-1])
            smoothed.append(val)
        return np.array(smoothed)

    # Menerapkan penghalusan (smoothing) pada setiap metrik dengan kecepatan respons berbeda
    hr_real = bio_smoothing(hr_target, 0.3)
    ve_real = bio_smoothing(ve_target, 0.15)
    f_real = bio_smoothing(f_target, 0.2)
    vt_real = bio_smoothing(vt_target, 0.15)
    
    # Memberi label fase (Istirahat, Aktif, Pemulihan) untuk setiap baris data waktu
    fase = ['Istirahat']*durasi_rest + ['Aktif']*durasi_aktif + ['Pemulihan']*(durasi_recovery + 1)
    
    # Menyatukan seluruh array menjadi satu tabel Data Frame Pandas yang rapi
    df = pd.DataFrame({
        'Waktu (Menit)': t_array,
        'Daya (Watt)': power_target,
        'Heart Rate (BPM)': hr_real,
        'Ventilasi (L/m)': ve_real,
        'Frekuensi Napas (napas/m)': f_real,
        'Volume Tidal (L)': vt_real,
        'Fase': fase
    })
    return df, power_aktif

# --- MENJALANKAN SIMULASI & MENAMPILKAN HASIL ---

# Menjalankan fungsi utama menggunakan data dari input pengguna
df_sim, daya_mekanik = simulasikan_sesi(durasi_aktif, kelajuan_kmh, berat_badan, elevasi, usia)
# Mengambil nilai kondisi stabil (steady state) saat fase aktif untuk ditampilkan di dashboard
vo2_aktif, ve_aktif, vt_aktif, f_aktif, hr_aktif = kalkulasi_fisiologi(daya_mekanik, berat_badan, usia)

st.markdown("### Kondisi Fisik Saat Fase Aktif (Steady-State)")

# Menampilkan 5 metrik utama sejajar menggunakan kolom
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("⚡ Daya Mekanik", f"{daya_mekanik:.2f} Watt", "Kerja Otot")
col2.metric("🫁 Frekuensi Napas ($f$)", f"{f_aktif:.2f}x /menit", "Laju Pernapasan")
col3.metric("💨 Volume Tidal ($V_T$)", f"{vt_aktif:.2f} Liter", "Udara per Napas")
col4.metric("🩸 Kebutuhan Oksigen ($VO_2$)", f"{vo2_aktif:.2f} L/min", "Oksigen Diserap")
col5.metric("❤️ Denyut Jantung", f"{hr_aktif:.2f} BPM", "Zona Kardio")

# Logika sistem peringatan jika daya melebihi ambang batas ngos-ngosan (200 Watt)
if daya_mekanik > 200:
    st.warning("⚠️ **Kondisi Hiperventilasi Terdeteksi!** Daya mekanik melewati ambang batas aerobik. Volume Tidal telah mencapai kapasitas maksimal, sehingga Frekuensi Pernapasan dinaikkan secara drastis untuk membuang karbon dioksida dan asam laktat (Ngos-ngosan).")

# --- VISUALISASI GRAFIK (PLOTLY) ---

st.markdown("### Grafik Dinamika Respons Fisiologis terhadap Waktu")

# Menyiapkan kanvas dengan 2 grafik yang ditumpuk secara vertikal
fig = make_subplots(rows=2, cols=1, 
                    shared_xaxes=False,  
                    vertical_spacing=0.2,
                    subplot_titles=("Dinamika Paru-Paru: Volume Tidal vs Frekuensi Napas", 
                                    "Korelasi Daya Mekanik dan Detak Jantung"))

# Kamus warna untuk setiap fase (biru=istirahat, merah muda=aktif, hijau=pemulihan)
color_map = {'Istirahat': 'lightblue', 'Aktif': 'salmon', 'Pemulihan': 'lightgreen'}

# Menggambar garis Frekuensi Napas (Grafik Atas)
fig.add_trace(go.Scatter(x=df_sim['Waktu (Menit)'], y=df_sim['Frekuensi Napas (napas/m)'],
                         mode='lines', name='Frekuensi (f)', line=dict(color='#2E86C1', width=3)), row=1, col=1)
# Menggambar garis Volume Tidal dikali 10 agar terlihat sejajar dengan grafik frekuensi (Grafik Atas)
fig.add_trace(go.Scatter(x=df_sim['Waktu (Menit)'], y=df_sim['Volume Tidal (L)'] * 10, 
                         mode='lines', name='Volume Tidal (L) x10', line=dict(color='#17A589', width=3, dash='dash')), row=1, col=1)

# Menggambar Area Daya Mekanik (Watt) dengan isi warna hingga titik nol / tozeroy (Grafik Bawah)
fig.add_trace(go.Scatter(x=df_sim['Waktu (Menit)'], y=df_sim['Daya (Watt)'],
                         mode='lines', fill='tozeroy', name='Daya (Watt)', line=dict(color='#F39C12', width=2)), row=2, col=1)
# Menggambar garis Detak Jantung (Grafik Bawah)
fig.add_trace(go.Scatter(x=df_sim['Waktu (Menit)'], y=df_sim['Heart Rate (BPM)'],
                         mode='lines', name='Heart Rate (BPM)', line=dict(color='#E74C3C', width=3)), row=2, col=1)

# Looping untuk memberikan blok warna latar belakang grafik berdasarkan fase waktu
for idx, row in df_sim.iterrows():
    if idx < len(df_sim) - 1:
        # Menggambar kotak vertikal transparan (opacity=0.15)
        fig.add_vrect(x0=row['Waktu (Menit)'], x1=df_sim.iloc[idx+1]['Waktu (Menit)'], 
                      fillcolor=color_map[row['Fase']], opacity=0.15, layer="below", line_width=0,
                      row="all", col=1)

# Update tampilan layout grafik: mengatur ukuran, batas margin, dan gaya interaktif hover
fig.update_layout(height=650, showlegend=True, hovermode="x unified",
                  legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                  margin=dict(l=40, r=40, t=60, b=40))

# Memberi nama dan mengatur kosmetik label Sumbu X (horizontal) dan Y (vertikal)
fig.update_xaxes(title_text="Waktu (Menit)", showline=True, linewidth=2, linecolor='lightgray', row=1, col=1)
fig.update_xaxes(title_text="Waktu (Menit)", row=2, col=1)
fig.update_yaxes(title_text="Nilai", row=1, col=1)
fig.update_yaxes(title_text="Watt / BPM", row=2, col=1)

# Meneruskan hasil render grafik final ke halaman Streamlit
st.plotly_chart(fig, use_container_width=True)